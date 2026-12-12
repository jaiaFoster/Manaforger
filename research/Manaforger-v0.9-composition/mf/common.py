"""Shared data access, splits and the single v0.8 pen renderer. Read-only on all canon/inputs."""
from pathlib import Path
import json, csv, sys
import numpy as np

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parent.parent
E8 = ROOT / "research" / "Manaforger-v0.8-engine"
SC8 = ROOT / "research" / "Manaforger-v0.8-glyph-scores"
RI9 = ROOT / "research" / "Manaforger-v0.9-role-inference"
OUT = HERE / "outputs"
VERSION = "v0.9-composition-A"

sys.path.insert(0, str(SC8))
import score_glyph as SG  # approved metric, imported unchanged

REG = {r["rune_id"]: r for r in json.load(open(E8 / "inputs" / "registry_snapshot.json"))["runes"]}
NAME = {i: r["canonical_name"] for i, r in REG.items()}
ID = {n: i for i, n in NAME.items()}

def original_svg(rid):
    return (E8 / "inputs" / "svg" / f"{rid}.svg").read_text()

SEALED = [l.strip() for l in open(RI9 / "sealed_test_set.txt") if l.strip() and not l.startswith("#")]
REVIEWED = [c["name"] for c in json.load(open(E8 / "inputs" / "inheritance_rules.json"))["cases"]]

def recipes():
    """The same 104 recipes v0.8 benchmarked (benchmark.csv order)."""
    rows = []
    for r in csv.DictReader(open(E8 / "benchmark.csv")):
        rows.append(dict(rid=r["rune_id"], name=r["name"], a=r["parent_a"], b=r["parent_b"],
                         split=("sealed" if r["name"] in SEALED else "reviewed_dev" if r["name"] in REVIEWED else "unreviewed")))
    return rows

def ruling_table():
    return {r["name"]: r for r in csv.DictReader(open(RI9 / "inferred_roles.csv"))}

def depth(name):
    v = REG[ID[name]].get("maximum_derivation_depth")
    try: return int(v)
    except (TypeError, ValueError): return 0

# ---------------- the one pen (decision 6): width 2.8 / 100 units, round caps+joins, black on white
PEN_W = 2.8
def path_d(q, closed=False):
    q = np.asarray(q, float)
    if len(q) < 2: return ""
    d = f"M {q[0,0]:.2f} {q[0,1]:.2f}"
    if len(q) == 2: return d + f" L {q[1,0]:.2f} {q[1,1]:.2f}"
    # Catmull-Rom -> cubic Bezier through the (already smoothed) samples
    P = np.vstack([q[-2:-1] if closed else q[:1], q, q[1:2] if closed else q[-1:]])
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        c1 = p1 + (p2 - p0) / 6; c2 = p2 - (p3 - p1) / 6
        d += f" C {c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}"
    return d + (" Z" if closed else "")

def render_svg(strokes, dots, title="experimental glyph", meta=None):
    """strokes: list of (N,2) arrays (closed if first==last); dots: list of (center(2,), radius)."""
    from html import escape
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">', f"<title>{escape(title)}</title>"]
    if meta is not None:
        out.append("<metadata>" + escape(json.dumps(meta, default=str)) + "</metadata>")
    out.append(f'<g fill="none" stroke="black" stroke-width="{PEN_W}" stroke-linecap="round" stroke-linejoin="round">')
    for q in strokes:
        q = np.asarray(q, float)
        if len(q) < 2: continue
        closed = len(q) > 3 and np.linalg.norm(q[0] - q[-1]) < 1e-6
        out.append(f'<path d="{path_d(q[:-1] if closed else q, closed)}"/>')
    for c, r in dots:
        out.append(f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{max(1.6, min(r, 6.0)):.2f}" fill="black" stroke="none"/>')
    return "".join(out) + "</g></svg>"

_cache = {}
def prep(svg_text, key=None):
    if key is not None and key in _cache: return _cache[key]
    v = SG.prepare(svg_text)
    if key is not None: _cache[key] = v
    return v

def prep_original(rid):
    return prep(original_svg(rid), key=("orig", rid))

def score(svg_a_prepared, svg_b_prepared):
    s, ink, sp = SG.score(svg_a_prepared, svg_b_prepared)
    return float(s), float(ink), float(sp)
