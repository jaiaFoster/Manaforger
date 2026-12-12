"""Turn measurements into the provisional ruling-percentage table (inferred_roles.csv). Fast; rerun after editing rules.

Ruling %(A), the share of the child "ruled" by parent A (the higher one is the proposed scaffold):
  reviewed with explicit roles (scaffold/modifier/...)  -> creator role weights only (authoritative)
  same parent twice                                      -> 100% that parent, mode = transform (self)
  otherwise  0.7 * ink share  +  0.3 * logistic(0.5 * (zA - zB))
    ink share = skeleton length of A / (A + B)         (bigger, more complex parent = scaffold; agreed with creator 5/8)
    z = parent's containment in the hand-drawn child, standardised against that parent's fit into 15 random runes
        (weak: agreed with creator 4/8, median z 0.12, so it only nudges)
Mode: creator-derived for the 20 reviewed cases; otherwise a Tung-style heuristic from the ink ratio (not measured).
Confidence from the margin |A - B|: high >= 40 pts, medium >= 15, else low.  Everything is PROVISIONAL until Jaia reviews it.
"""
import csv, json, math
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
M = json.load(open(HERE/"measurements.json")); PN = json.load(open(HERE/"parent_nulls.json"))
ROLE_W = {"scaffold": .8, "trajectory": .65, "source_motif": .5, "inherited_geometry": .5, "boundary_modifier": .25,
          "modifier": .2, "modifier_only": .1, "temporal_axis": .3, "unspecified": .35}
EXPLICIT = {"scaffold", "modifier", "modifier_only", "boundary_modifier", "trajectory", "temporal_axis", "unspecified"}
REVIEWED_MODE = {  # from creator notes in reviews/manaforger_priority_geometry_review.json
 "Life": "superimpose + symbolic addition (hand, gift dot)", "Revoke": "transform (self: subtractive cancellation, hollow core)",
 "Control": "transform (self: focus, constricting ring)", "Mold": "transform (self: reorient, curve, drop focal dot)",
 "Stagnancy": "transform (self: close openness, angular, condense)", "Power": "stack (inherited waves)",
 "Reverse": "transform (reflect/rotate scaffold on temporal axis)", "Death": "transform (modifier weakens scaffold)",
 "Sun": "transform (draw out circle, radiate fragments)", "Energy": "superimpose (rays + waves)",
 "Heat": "attach (emission marks around scaffold)", "Darkness": "transform (modifier suppresses scaffold)",
 "Grow": "transform (multiply curves along scaffold trajectory)", "Mind": "superimpose (curves organised)",
 "Ego": "attach (fragments on scaffold)", "This": "enclose (pointed boundary around scaffold)",
 "Fire": "replace-part (symbolic flame)", "Love": "superimpose (stronger entropic elements)",
 "Cube": "transform (operator: extrude)", "Direction": "attach (directional modifier on scaffold)"}
reviewed = {r["name"]: json.loads(r["roles"]) for r in csv.DictReader(open(HERE.parents[0]/"Manaforger-v0.7-inheritance-reviewed"/"inheritance_cases.csv"))}
def z(c, n):
    n = np.array(n); return (c - np.median(n)) / (np.median(np.abs(n - np.median(n)))*1.4826 + 1e-3)
rows = []
for rid, m in M.items():
    A, B, nm = m["A"], m["B"], m["name"]; rv = reviewed.get(nm, {})
    za, zb = z(m["ca"], PN[m["a"]]), z(m["cb"], PN[m["b"]])
    ink = m["ink_a"]/(m["ink_a"]+m["ink_b"])
    if m["a"] == m["b"]:
        wa, basis = 1.0, "same parent twice"
    elif A in rv and B in rv and ({rv[A], rv[B]} & EXPLICIT):
        wa, basis = ROLE_W[rv[A]]/(ROLE_W[rv[A]]+ROLE_W[rv[B]]), "creator roles"
    else:
        wa = .7*ink + .3/(1+math.exp(-.5*(za-zb))); basis = "ink share + shape evidence" + (" (creator: both inherited)" if rv else "")
    same = m["a"] == m["b"]; wb = 0 if same else 1-wa
    scaf, mod = (A, B) if wa >= .5 else (B, A); lo = min(wa, wb)
    if nm in REVIEWED_MODE: mode = REVIEWED_MODE[nm]
    elif same: mode = "transform (self)"
    else:
        r = lo/max(wa, wb)
        mode = "inset or attach (small modifier)" if r < .45 else "juxtapose or stack" if r < .8 else "superimpose / balanced blend"
        mode += " [heuristic]"
    margin = abs(wa-wb)
    rows.append(dict(rune_id=rid, name=nm, parent_a=A, parent_b=B, ruling_a_pct=round(100*wa), ruling_b_pct="" if same else round(100*wb),
        proposed_scaffold=scaf, proposed_modifier="" if same else mod, proposed_mode=mode,
        confidence="n/a" if same else ("high" if margin >= .4 else "medium" if margin >= .15 else "low"),
        basis=basis, creator_reviewed=nm in reviewed, ink_share_a=round(ink, 3), shape_z_a=round(float(za), 2), shape_z_b=round(float(zb), 2),
        status="PROVISIONAL - awaiting creator review"))
rows.sort(key=lambda r: r["rune_id"])
with open(HERE/"inferred_roles.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r["confidence"] for r in rows), Counter(r["basis"].split(" (")[0] for r in rows))
