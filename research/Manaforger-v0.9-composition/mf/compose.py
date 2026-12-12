"""Recipe -> plan (roles, mode family, operators) -> candidates -> target-free selection -> SVG.

Roles/modes for the 20 creator-reviewed recipes are written from the creator's verbatim notes
(reviews/manaforger_priority_geometry_review.json via inheritance_rules.json). For all other recipes the
ruling % is TARGET-FREE: parent ink share only (the provisional table's 87 heuristic rows also mix in
shape_z, which is measured on the hand-drawn child, so it is not used for generation).
"""
import math, itertools
import numpy as np
from .common import ruling_table, render_svg, prep, prep_original, score, ID, VERSION
from . import grammar as G
from . import metrics as MT

RT = ruling_table()

# name: (family, scaffold, modifier, operator_parents, extra)   -- from creator notes, see docs table in README
REVIEWED = {
 "Life":      ("SUP", "Entropy", "Order", (), {}),
 "Revoke":    ("OP", "Entropy", None, ("Entropy#2",), {"op": "cancel"}),
 "Control":   ("OP", "Order", None, ("Order#2",), {"op": "focus_ring"}),
 "Mold":      ("OP", "Manifest", None, ("Manifest#2",), {"op": "mold"}),
 "Stagnancy": ("OP", "Time", None, ("Time#2",), {"op": "restrict"}),
 "Power":     ("STACK", "Order", "Time", (), {}),
 "Reverse":   ("STACK", "Revoke", "Time", (), {"pre_rotate": 90}),
 "Death":     ("INSET", "Life", "Revoke", (), {}),
 "Sun":       ("OP", "Order", None, ("Manifest",), {"op": "radiate"}),
 "Energy":    ("SUP", "Sun", "Power", (), {}),
 "Heat":      ("AROUND", "Manifest", "Energy", (), {}),
 "Darkness":  ("INSET", "Light", "Revoke", (), {}),
 "Grow":      ("ATTACH_PAIR", "Life", "Change", (), {}),
 "Mind":      ("SUP", "Person", "Order", (), {"mod_filter": "curved"}),
 "Ego":       ("AROUND", "Mind", "Entropy", (), {}),
 "This":      ("ENCLOSE", "Self", "Manifest", (), {}),
 "Fire":      ("REPLACE", "Heat", "Manifest", (), {}),
 "Love":      ("SUP", "Family", "Dissect", (), {}),
 "Cube":      ("OP", "Square", None, ("Change",), {"op": "extrude"}),
 "Direction": ("ATTACH", "Speed", "Control", (), {}),
}

PREREG_SUP = False  # True reproduces the pre-registered run (outputs/prereg/)

def target_free_ruling(name):
    r = RT[name]; a, b = r["parent_a"], r["parent_b"]
    if a == b: return a, b, 1.0
    wa = float(r["ink_share_a"])  # parent skeleton-length share: parents only
    return (a, b, wa) if wa >= 0.5 else (b, a, 1 - wa)

def plan(rec):
    name, a, b = rec["name"], rec["a"], rec["b"]
    if name in REVIEWED:
        fam, s, m, ops, extra = REVIEWED[name]
        return dict(name=name, family=fam, scaffold=s, modifier=m, operator_parents=list(ops), extra=extra,
                    ruling_source="creator notes (reviewed case)", ratio=None)
    if a == b:
        return dict(name=name, family="SELF", scaffold=a, modifier=a, operator_parents=[], extra={},
                    ruling_source="same parent twice (unreviewed: generic self-juxtaposition)", ratio=1.0)
    s, m, w = target_free_ruling(name); ratio = (1 - w) / w
    # rev1 (post-hoc, logged): heuristic 'superimpose / balanced blend' -> juxtapose/stack. Fusion is the weakest
    # blending operation (PRIOR_ART_REPORT); creator-specified superimpositions (reviewed cases) are kept.
    fam = "IA" if ratio < 0.45 else "JS" if (ratio < 0.8 or not PREREG_SUP) else "SUP"
    return dict(name=name, family=fam, scaffold=s, modifier=m, operator_parents=[], extra={},
                ruling_source=f"target-free ink share {round(100*w)}/{round(100*(1-w))}", ratio=ratio)

# ------------------------------------------------------------------ theta grids per family (fitted LOO, never per target)
GRIDS = {
 "JS":    dict(ratio_m=[0.75, 1.0, 1.25], gap=[-1.5, 2.0, 5.0], level=[0, 1]),
 "STACK": dict(ratio_m=[0.75, 1.0, 1.25], gap=[-1.5, 2.0, 5.0], level=[0, 1]),
 "IA":    dict(inset=[0.7, 0.95, 1.2], att=[0.3, 0.45], gap=[-1.5, 2.0], level=[0, 1]),
 "INSET": dict(inset=[0.7, 0.95, 1.2], level=[0, 1]),
 "SUP":   dict(sup=[0.55, 0.75, 0.95], level=[0, 1]),
 "SELF":  dict(ratio_m=[1.0], gap=[-1.5, 2.0, 5.0], level=[0, 1]),
}
DEFAULTS = dict(ratio_m=1.0, gap=2.0, inset=0.95, att=0.35, sup=0.75, level=1)
FIT_GROUP = {"JS": "JS", "STACK": "JS", "SELF": "JS", "IA": "IA", "INSET": "IA", "SUP": "SUP"}  # families sharing theta

def grid(family):
    g = GRIDS.get(family)
    if g is None: return [dict(DEFAULTS)]
    keys = list(g); out = []
    for vals in itertools.product(*[g[k] for k in keys]):
        th = dict(DEFAULTS); th.update(zip(keys, vals)); out.append(th)
    return out

def tung_ratio(p):
    """Modifier share of the span: ~1/3 when a simple part sits next to a complex one, 1/2 when similar (Tung 1993)."""
    r = p["ratio"] if p["ratio"] is not None else 0.6
    return 1 / 3 if r < 0.7 else 1 / 2

def candidates(p, th):
    S0 = G.part(p["scaffold"], "scaffold")
    M0 = G.part(p["modifier"], "modifier") if p["modifier"] else None
    ex = p["extra"]; lvl = th["level"]
    S = G.restyle(S0, lvl)
    if ex.get("pre_rotate"): S = G.affine(S, G.ROT(math.radians(ex["pre_rotate"])))
    M = G.restyle(M0, lvl) if M0 else None
    if M is not None and ex.get("mod_filter") == "curved": M = G.curved_only(M)
    fam = p["family"]; out = []
    def add(res, variant, mod_scale_key="scale_modifier"):
        if res is None: return
        parts, info = res
        # Tung: a modifier shrunk >15% is redrawn in its simplified form
        if M0 is not None and info.get(mod_scale_key, 1) < 0.85 * (80 / max(G.extent([M0]), 1e-6)):
            parts = [q if q["role"] != "modifier" else _resimplify(q) for q in parts]
        out.append((parts, dict(variant=variant, **{k: round(float(v), 3) for k, v in info.items()})))
    th2 = dict(th); th2["ratio"] = float(np.clip(th["ratio_m"] * tung_ratio(p), 0.2, 0.6))
    if fam in ("JS", "SELF"):
        Mx = M if fam != "SELF" else G.affine(M, G.MIRROR_X)
        for axis, side, mir in itertools.product((0, 1), (-1, 1), (0, 1)):
            add(G.juxtapose(S, Mx, th2, side, mir, axis), f"{'juxtapose' if axis == 0 else 'stack'} side={side} mirror={mir}")
    elif fam == "STACK":
        for side, mir in itertools.product((-1, 1), (0, 1)):
            add(G.juxtapose(S, M, th2, side, mir, 1), f"stack side={side} mirror={mir}")
    elif fam in ("IA", "INSET"):
        for which, rot in itertools.product((0, 1), (0, 1)):
            add(G.inset(S, M, th, which, rot), f"inset disk={which} rot180={rot}")
        if fam == "IA":
            for anc in ("top", "bottom", "left", "right"):
                add(G.attach(S, M, th, anc), f"attach {anc}")
            add(G.attach(S, M, th, "left", pair=True), "attach pair left-right")
    elif fam == "SUP":
        for rot, mir in itertools.product((0, 1), (0, 1)):
            add(G.superimpose(S, M, th, rot, mir), f"superimpose rot180={rot} mirror={mir}")
    elif fam == "ATTACH":
        for anc in ("top", "bottom", "left", "right"):
            add(G.attach(S, M, th, anc), f"attach {anc}")
    elif fam == "ATTACH_PAIR":
        add(G.attach(S, M, th, "left", pair=True), "attach pair left-right")
        add(G.attach(S, M, th, "top", pair=True), "attach pair top-bottom")
    elif fam == "AROUND":
        add(G.around(S, M0 and G.restyle(M0, 0), th), "emission marks around scaffold")
    elif fam == "ENCLOSE":
        add(G.enclose(S, M, th, "hull"), "enclose in modifier hull")
        add(G.enclose(S, M, th, "own"), "enclose in modifier strokes")
    elif fam == "REPLACE":
        add(G.replace_part(S, M, th, "dot"), "replace focal dot")
        add(G.replace_part(S, M, th, "stroke"), "replace smallest stroke")
    elif fam == "OP":
        parts = G.OPS[ex["op"]](S, th)
        out.append((parts, dict(variant=f"operator {ex['op']}")))
    return out

def _resimplify(q):
    q = dict(q); q["restyle"] = 2
    return G.restyle(q, 2)

def n_constants(p, th):
    return len([k for k in GRIDS.get(p["family"], {})]) + (1 if p["family"] in ("JS", "SELF", "STACK", "IA", "SUP") else 0)

def to_svg(parts, title, meta=None, E=80.0):
    lo, hi = G.bbox(parts); k = E / max((hi - lo).max(), 1e-6); c = (lo + hi) / 2
    strokes = [(s - c) * k + 50 for q in parts for s in q["strokes"] if len(s) >= 2]
    dots = [((np.asarray(cc) - c) * k + 50, r * k) for q in parts for cc, r in q["dots"]]
    return render_svg(strokes, dots, title, meta)

# ------------------------------------------------------------------ target-free selection (pre-registered weights)
SEL_W = dict(min_rec=1.0, mean_rec=0.5, imbalance=1.0, copy=0.5, copy_free=35.0, constants=0.005)

def visible_parents(p):
    ps = [p["scaffold"]] + ([p["modifier"]] if p["modifier"] and p["modifier"] != p["scaffold"] else [])
    return [x for x in ps if x not in p["operator_parents"]]

def selection_terms(prepared, p):
    F = MT.field_fft(prepared)
    rec = [MT.containment(n, F)[0] for n in visible_parents(p)]
    strokes = prepared[0]; yy, xx = np.nonzero(strokes); S = strokes.shape[0]
    imb = float(np.hypot(xx.mean() - S / 2, yy.mean() - S / 2) / S) if len(xx) else 1.0
    copy = max(score(prepared, prep_original(ID[n]))[0] for n in visible_parents(p)) if visible_parents(p) else 0.0
    return dict(min_rec=min(rec) if rec else 0.0, mean_rec=float(np.mean(rec)) if rec else 0.0, imbalance=imb, copy=copy)

def selection_value(t, nconst):
    w = SEL_W
    return (w["min_rec"] * t["min_rec"] + w["mean_rec"] * t["mean_rec"] - w["imbalance"] * t["imbalance"]
            - w["copy"] * max(0.0, t["copy"] - w["copy_free"]) / (100 - w["copy_free"]) - w["constants"] * nconst)

def generate(rec, th):
    """All candidates for one recipe at one theta, with selection terms; returns the selected one + all."""
    p = plan(rec); cands = []
    for i, (parts, info) in enumerate(candidates(p, th)):
        svg = to_svg(parts, rec["name"])
        P = prep(svg); t = selection_terms(P, p); v = selection_value(t, n_constants(p, th))
        cands.append(dict(i=i, svg=svg, parts=parts, info=info, terms=t, sel=v))
    best = max(cands, key=lambda c: c["sel"]) if cands else None
    return p, best, cands
