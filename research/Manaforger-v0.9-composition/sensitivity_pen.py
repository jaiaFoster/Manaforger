"""Sensitivity only (not a headline result): re-score pen-rendered systems with the pen weight matched to the
corpus median relative stroke weight (0.057 x 80-unit extent = 4.56) instead of 2.8. Tests how much of every
system's score is lost to the thin pen under the ink-bbox normalisation of the approved score."""
import json, numpy as np, warnings; warnings.filterwarnings("ignore")
from multiprocessing import Pool
from mf.common import recipes, OUT, E8, prep, prep_original, score
from mf import compose as C, grammar as G
W = "4.56"
def heavy(svg): return svg.replace('stroke-width="2.8"', f'stroke-width="{W}"')
def job(r):
    p = C.plan(r); O = prep_original(r["rid"])
    sv = {"v0.9": (OUT / "generated" / f"{r['rid']}.svg").read_text(), "v0.8": (E8 / "generated" / f"{r['rid']}.svg").read_text(),
          "scaffold_copy_pen": C.to_svg([G.part(p["scaffold"], "c")], "c"),
          "random_control": (OUT / "random_control" / f"{r['rid']}.svg").read_text()}
    return r["name"], {k: (score(prep(v), O)[0], score(prep(heavy(v)), O)[0]) for k, v in sv.items()}
if __name__ == "__main__":
    with Pool(4) as pool: res = dict(pool.map(job, recipes()))
    out = {k: dict(pen_2_8=float(np.mean([v[k][0] for v in res.values()])), pen_4_56=float(np.mean([v[k][1] for v in res.values()]))) for k in next(iter(res.values()))}
    (OUT / "sensitivity_pen.json").write_text(json.dumps(dict(note=__doc__, mean_score_all_104=out), indent=1)); print(json.dumps(out, indent=1))
