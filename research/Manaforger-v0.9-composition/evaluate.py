"""Stage 2: LOO-select theta, build all systems (v0.9 + baselines), compute every metric, write CSV/JSON + SVGs.
Usage: python evaluate.py            (development: 98 non-sealed recipes)
       python evaluate.py --final    (adds the 6 sealed recipes; run once, at the end)"""
import sys, json, csv, pickle, random, time, warnings; warnings.filterwarnings("ignore")
from multiprocessing import Pool
import numpy as np
from mf.common import *
from mf import compose as C, metrics as MT, grammar as G
from mf.fit import fit_theta
from mf.graphs import glyph
from mf.strokegraph import arclen

FINAL = "--final" in sys.argv
ALL = sorted(NAME.values())
RECS = [r for r in recipes() if FINAL or r["split"] != "sealed"]

def pen_copy(name):
    return C.to_svg([G.part(name, "copy")], name + " (pen copy)")

def ink_len(name):
    s, _ = glyph(name, drop_specks=True); return sum(arclen(x) for x in s)

def random_parents(rec):
    rng = random.Random(f"v0.9-random-control-{rec['name']}")
    pool = [n for n in ALL if n not in (rec["a"], rec["b"], rec["name"], "Magic")]
    return rng.sample(pool, 2)

def random_control(rec, theta):
    x, y = random_parents(rec); p = C.plan(rec)
    if p["family"] in C.FIT_GROUP or p["family"] == "SELF":
        la, lb = ink_len(x), ink_len(y); s, m = (x, y) if la >= lb else (y, x); ratio = min(la, lb) / max(la, lb)
        fam = "IA" if ratio < 0.45 else "JS" if (ratio < 0.8 or not C.PREREG_SUP) else "SUP"
        q = dict(p, scaffold=s, modifier=m, family=fam, ratio=ratio, operator_parents=[], extra={})
        th = theta if C.FIT_GROUP.get(fam) == C.FIT_GROUP.get(p["family"]) else dict(C.DEFAULTS)
    else:
        q = dict(p, scaffold=x, modifier=(y if p["modifier"] else None), operator_parents=[]); th = theta
    cands = []
    for parts, info in C.candidates(q, th):
        svg = C.to_svg(parts, "random control"); t = C.selection_terms(prep(svg), q)
        cands.append((C.selection_value(t, C.n_constants(q, th)), svg))
    return max(cands)[1] if cands else pen_copy(x), (x, y)

def null_names(rec):
    rng = random.Random(f"v0.9-recoverability-null-{rec['name']}")
    return rng.sample([n for n in ALL if n not in (rec["a"], rec["b"], rec["name"])], 10)

def metrics_for(args):
    rec, system, svg, oper = args
    P = prep(svg); O = prep_original(rec["rid"])
    s, ink, sp = score(P, O)
    tg, to = MT.topology(P), MT.topology(O); te = MT.topo_error(tg, to)
    parents = [x for x in dict.fromkeys([rec["a"], rec["b"]])]
    rv = MT.recoverability(P, parents, operator_parents=oper, all_names=ALL, rng_names=null_names(rec))
    origs = {n: prep_original(ID[n]) for n in ALL}
    row = dict(name=rec["name"], rid=rec["rid"], split=rec["split"], system=system, score=round(s, 2), ink=round(100 * ink, 2),
               space=round(100 * sp, 2), cldice=round(MT.cldice(P, O), 4), profile_w1=round(MT.profile_w1(P, O), 5),
               child_rank=MT.child_rank(P, rec["name"], origs), **{k: v for k, v in te.items()},
               topo_err_sum=sum(te.values()), **{f"gen_{k}": v for k, v in tg.items()}, **{f"orig_{k}": v for k, v in to.items()})
    ranks = [v["rank"] for v in rv.values()]
    row.update(n_visible_parents=len(rv),
               rec_min_containment=round(min([v["containment"] for v in rv.values()] or [np.nan]), 4),
               rec_mean_frac=round(float(np.mean([v["frac_recovered"] for v in rv.values()])) if rv else np.nan, 4),
               rec_worst_rank=max(ranks) if ranks else None,
               rec_min_margin=round(min([v["margin"] for v in rv.values()] or [np.nan]), 4),
               rec_all_recovered=bool(rv) and all(v["rank"] <= 10 and v["margin"] > 0 for v in rv.values()),
               rec_detail=json.dumps({k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in rv.items()}))
    return row

if __name__ == "__main__":
    t0 = time.time()
    grid = pickle.load(open(OUT / "grid_dev.pkl", "rb"))
    if FINAL: grid.update(pickle.load(open(OUT / "grid_sealed.pkl", "rb")))
    dev = [r for r in recipes() if r["split"] != "sealed"]
    gdir = OUT / "generated"; gdir.mkdir(exist_ok=True); registry = []; jobs = []
    for r in RECS:
        p = C.plan(r)
        k, th, ntr, train = fit_theta(r, dev, grid)
        e = grid[r["name"]][k]
        meta = dict(version=VERSION, status="experimental", rune=r["name"], rune_id=r["rid"], inputs=[r["a"], r["b"]],
                    input_ids=[ID[r["a"]], ID[r["b"]]], scaffold=p["scaffold"], modifier=p["modifier"],
                    operator_parents=p["operator_parents"], mode_family=p["family"], ruling_source=p["ruling_source"],
                    operations=e["info"], theta=th, theta_fit=f"grouped LOO on {ntr} training recipes" if ntr else "default (family not fitted)",
                    selection_terms={kk: round(v, 4) for kk, v in e["terms"].items()}, selection_value=round(e["sel"], 4),
                    seed=None, split=r["split"])
        svg = C.to_svg_from_svg(e["svg"], meta) if hasattr(C, "to_svg_from_svg") else e["svg"].replace("</title>", "</title><metadata>" + json.dumps(meta).replace("&", "&amp;").replace("<", "&lt;") + "</metadata>", 1)
        (gdir / f"{r['rid']}.svg").write_text(svg); registry.append(meta)
        oper = [x for x in p["operator_parents"] if "#" not in x]
        if r["a"] == r["b"]: oper = []  # same-parent: the one parent must stay visible (its 2nd copy is the operator)
        rc_svg, rc_par = random_control(r, th)
        (OUT / "random_control").mkdir(exist_ok=True); (OUT / "random_control" / f"{r['rid']}.svg").write_text(rc_svg)
        rt = ruling_table()[r["name"]]
        systems = {
            "original": original_svg(r["rid"]),
            "v0.9": svg,
            "v0.8": (E8 / "generated" / f"{r['rid']}.svg").read_text(),
            "scaffold_copy_pen": pen_copy(p["scaffold"]),
            "scaffold_copy_native": original_svg(ID[p["scaffold"]]),
            "table_scaffold_copy_native": original_svg(ID[rt["proposed_scaffold"]]),
            "parentA_native": original_svg(ID[r["a"]]), "parentB_native": original_svg(ID[r["b"]]),
            "parentA_pen": pen_copy(r["a"]), "parentB_pen": pen_copy(r["b"]),
            "random_control": rc_svg,
        }
        for sysname, s in systems.items(): jobs.append((r, sysname, s, oper))
    (OUT / ("registry_final.json" if FINAL else "registry_dev.json")).write_text(json.dumps(registry, indent=1, default=str))
    rows = []
    with Pool(4) as pool:
        for row in pool.imap_unordered(metrics_for, jobs, chunksize=4): rows.append(row)
    # hindsight best-parent copies (choose the better parent using the target: reference only)
    by = {}
    for row in rows: by.setdefault(row["name"], {})[row["system"]] = row
    for n, d in by.items():
        for kind in ("native", "pen"):
            a, b = d[f"parentA_{kind}"], d[f"parentB_{kind}"]; best = dict(a if a["score"] >= b["score"] else b)
            best["system"] = f"hindsight_best_parent_{kind}"; rows.append(best)
    rows.sort(key=lambda x: (x["name"], x["system"]))
    out = OUT / ("metrics_final.csv" if FINAL else "metrics_dev.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(len(rows), "rows ->", out, "%.0fs" % (time.time() - t0))
