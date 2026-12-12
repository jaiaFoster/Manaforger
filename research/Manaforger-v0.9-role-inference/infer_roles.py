"""Provisional role / ruling-percentage inference for every binary recipe (creator decision 2026-12-12).

For each recipe child = A + B, measure how much of each parent can be found in the creator's hand-drawn child:
  containment(P in C) = max over transforms T of mean_{p in skeleton(P)} exp(-dist_C(T p) / TAU)
  T = uniform scale s in SCALES, optional horizontal mirror, translation on a grid; dist_C = distance to child skeleton.
Evidence(P) = containment(P) minus the median containment of NULL_N random non-parent runes (same search),
so a parent only counts if it is found better than an unrelated rune would be.
Ruling %(A) = evidence(A) / (evidence(A) + evidence(B)); the higher parent is proposed as scaffold.
For the 20 creator-reviewed cases the creator's roles act as a prior (blended 50/50 with the measurement).
Layout mode is proposed from the best transform of the lower-ruling parent relative to the scaffold.

IMPORTANT: this reads the hand-drawn child, so its output is ANNOTATION for creator review, not a generator input.
Under the approved protocol it may only be used for fitting when that rune is held out.
"""
import csv, json, sys, random
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
from skimage.morphology import skeletonize
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/"research"/"Manaforger-v0.8-glyph-scores"))
from score_glyph import raster, normalise, S
E8 = ROOT/"research"/"Manaforger-v0.8-engine"
TAU = 5.0; SCALES = [0.35, 0.45, 0.55, 0.7, 0.85, 1.0, 1.1]; STEP = 8; NULL_N = 15; SEED = 7
reg = {r["rune_id"]: r for r in json.load(open(E8/"inputs"/"registry_snapshot.json"))["runes"]}
name2id = {r["canonical_name"]: i for i, r in reg.items()}
cache = {}
def glyph(rid):
    if rid not in cache:
        ink = normalise(raster((E8/"inputs"/"svg"/f"{rid}.svg").read_text()))
        sk = skeletonize(ink); pts = np.argwhere(sk)[:, ::-1].astype(float)  # x,y
        cache[rid] = (pts, distance_transform_edt(~sk), np.argwhere(ink)[:, ::-1].mean(0))
    return cache[rid]

def contain(parent, child):
    P, _, _ = glyph(parent); _, D, _ = glyph(child)
    if len(P) > 600: P = P[np.linspace(0, len(P)-1, 600).astype(int)]
    c = P.mean(0); Q0 = P - c; best = (-1, None)
    grid = np.arange(16, S-15, STEP)
    for mir in (1, -1):
        Q1 = Q0*[mir, 1]
        for s in SCALES:
            Q = Q1*s
            for tx in grid:
                for ty in grid:
                    X = np.round(Q + [tx, ty]).astype(int)
                    ok = (X[:, 0] >= 0) & (X[:, 0] < S) & (X[:, 1] >= 0) & (X[:, 1] < S)
                    d = np.full(len(X), 60.0); d[ok] = D[X[ok, 1], X[ok, 0]]
                    v = np.exp(-d/TAU).mean()
                    if v > best[0]: best = (v, dict(scale=s, mirror=mir == -1, cx=float(tx), cy=float(ty)))
    return best


def measure():
    """Raw measurements (slow, ~7 min): containment of each parent and of NULL_N random non-parents."""
    rng = random.Random(SEED); out = {}
    for r in csv.DictReader(open(E8/"benchmark.csv")):
        child = r["rune_id"]; a, b = name2id[r["parent_a"]], name2id[r["parent_b"]]
        pool = [i for i in reg if i not in (child, a, b) and (E8/"inputs"/"svg"/f"{i}.svg").exists()]
        nulls = [contain(x, child)[0] for x in rng.sample(pool, NULL_N)]
        ca, ta = contain(a, child); cb, tb = (ca, ta) if a == b else contain(b, child)
        out[child] = dict(name=r["name"], A=r["parent_a"], B=r["parent_b"], a=a, b=b, ca=ca, cb=cb, ta=ta, tb=tb, nulls=nulls,
                          ink_a=len(glyph(a)[0]), ink_b=len(glyph(b)[0]))
        print(child, r["name"], flush=True)
    json.dump(out, open(HERE/"measurements.json", "w"), indent=1)


def measure_parent_nulls():
    """Per-parent null: how well each parent fits NULL_N random runes that are not its children.
    Controls for simple parents fitting anywhere (found when the child-based null picked the simpler parent in 7/8 reviewed cases)."""
    rng = random.Random(SEED + 1); M = json.load(open(HERE/"measurements.json")); out = {}
    children = {}
    for m in M.values():
        for p in (m["a"], m["b"]): children.setdefault(p, set()).add(next(k for k, v in M.items() if v is m))
    for p in sorted({x for m in M.values() for x in (m["a"], m["b"])}):
        pool = [i for i in reg if i != p and i not in children[p] and (E8/"inputs"/"svg"/f"{i}.svg").exists()]
        out[p] = [contain(p, x)[0] for x in rng.sample(pool, NULL_N)]
        print(p, flush=True)
    json.dump(out, open(HERE/"parent_nulls.json", "w"), indent=1)

if __name__ == "__main__":
    import sys as _s
    (measure_parent_nulls if "--parent-nulls" in _s.argv else measure)()
