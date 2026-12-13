"""Stage 3: metric table, paired tests vs every baseline, cluster bootstrap CIs, stratification. Writes results_*.md/json."""
import sys, csv, json, random
import numpy as np
from scipy.stats import wilcoxon
from mf.common import OUT, depth, REG, ID

FINAL = "--final" in sys.argv
rows = list(csv.DictReader(open(OUT / ("metrics_final.csv" if FINAL else "metrics_dev.csv"))))
for r in rows:
    for k in ("score", "ink", "space", "cldice", "profile_w1", "child_rank", "topo_err_sum", "rec_mean_frac", "rec_min_margin", "rec_worst_rank"):
        try: r[k] = float(r[k])
        except (ValueError, TypeError): r[k] = np.nan
    r["rec_all_recovered"] = r["rec_all_recovered"] == "True"
SYS = ["v0.9", "v0.8", "scaffold_copy_pen", "scaffold_copy_native", "table_scaffold_copy_native", "random_control",
       "hindsight_best_parent_pen", "hindsight_best_parent_native", "original"]
D = {}
for r in rows: D.setdefault(r["system"], {})[r["name"]] = r
names_all = sorted(D["v0.9"])
split = {n: D["v0.9"][n]["split"] for n in names_all}
parents = {n: (D["parentA_native"][n]["name"],) for n in names_all}
import csv as _c
from mf.common import recipes
RP = {r["name"]: (r["a"], r["b"]) for r in recipes()}

def summary(names, s):
    X = [D[s][n] for n in names]
    f = lambda k: float(np.nanmean([x[k] for x in X]))
    return dict(n=len(X), score=f("score"), ink=f("ink"), space=f("space"), topo_err=f("topo_err_sum"), cldice=f("cldice"),
                w1=1000 * f("profile_w1"), child_rank_median=float(np.median([x["child_rank"] for x in X])),
                child_top10=sum(x["child_rank"] <= 10 for x in X),
                both_recovered=sum(x["rec_all_recovered"] for x in X), rec_frac=f("rec_mean_frac"), rec_margin=f("rec_min_margin"),
                rec_worst_rank_median=float(np.nanmedian([x["rec_worst_rank"] for x in X])))

def cluster_boot(names, diff, B=2000, seed=1):
    """Resample parents (clusters) with replacement; a recipe enters once per sampled parent it contains."""
    rng = random.Random(seed); par = sorted({p for n in names for p in RP[n]})
    by = {p: [n for n in names if p in RP[n]] for p in par}; out = []
    for _ in range(B):
        sample = [n for p in (rng.choice(par) for _ in par) for n in by[p]]
        if sample: out.append(np.mean([diff[n] for n in sample]))
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))

def compare(names, base, key="score", better="higher"):
    d = {n: D["v0.9"][n][key] - D[base][n][key] for n in names}
    v = np.array(list(d.values()))
    try: p = float(wilcoxon(v, alternative="greater" if better == "higher" else "less").pvalue)
    except ValueError: p = float("nan")
    wins = int((v > 0).sum() if better == "higher" else (v < 0).sum())
    return dict(mean_diff=float(v.mean()), ci95=cluster_boot(names, d), wilcoxon_p=p, wins=wins, n=len(v))

splits = {"all_dev": [n for n in names_all if split[n] != "sealed"], "reviewed_dev (design set, optimistic)": [n for n in names_all if split[n] == "reviewed_dev"],
          "unreviewed (held-out by LOO)": [n for n in names_all if split[n] == "unreviewed"]}
if FINAL:
    splits = {"all_104": names_all, **splits, "SEALED (final test)": [n for n in names_all if split[n] == "sealed"]}
res = {"summary": {}, "paired_vs_v0.9": {}, "strata": {}}
for sp, names in splits.items():
    if not names: continue
    res["summary"][sp] = {s: summary(names, s) for s in SYS}
    res["paired_vs_v0.9"][sp] = {b: dict(score=compare(names, b), topo_err=compare(names, b, "topo_err_sum", "lower"))
                                 for b in SYS if b not in ("v0.9", "original")}
main = names_all if FINAL else splits["all_dev"]
dep = {n: depth(n) for n in main}; cx = {n: D["original"][n]["orig_endpoints"] for n in main}
q = np.percentile([float(v) for v in cx.values()], [33, 67])
for lab, sel in [("depth 1-2", lambda n: dep[n] <= 2), ("depth 3-5", lambda n: 3 <= dep[n] <= 5), ("depth 6+", lambda n: dep[n] >= 6),
                 ("complexity low", lambda n: float(cx[n]) <= q[0]), ("complexity mid", lambda n: q[0] < float(cx[n]) <= q[1]), ("complexity high", lambda n: float(cx[n]) > q[1])]:
    ns = [n for n in main if sel(n)]
    if ns: res["strata"][lab] = {s: dict(n=len(ns), score=float(np.mean([D[s][n]["score"] for n in ns]))) for s in ("v0.9", "v0.8", "scaffold_copy_pen", "hindsight_best_parent_native")}
json.dump(res, open(OUT / ("results_final.json" if FINAL else "results_dev.json"), "w"), indent=1)

L = []
for sp, tab in res["summary"].items():
    L += [f"\n### {sp}\n", "| system | n | Score | Ink % | Space % | topo err | clDice | W1 ×1000 | child rank (median) | child top-10 | both parents recovered | parent frac. recovered | min margin |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for s, v in tab.items():
        L.append(f"| {s} | {v['n']} | {v['score']:.1f} | {v['ink']:.1f} | {v['space']:.1f} | {v['topo_err']:.1f} | {v['cldice']:.3f} | {v['w1']:.1f} | {v['child_rank_median']:.0f} | {v['child_top10']} | {v['both_recovered']} | {v['rec_frac']:.2f} | {v['rec_margin']:+.3f} |")
    L += ["", "| v0.9 vs baseline | Δ Score (mean) | 95% CI (parent-cluster bootstrap) | Wilcoxon p (one-sided) | v0.9 wins | Δ topo err | p (topo, v0.9 lower) |", "|---|---:|---|---:|---:|---:|---:|"]
    for b, c in res["paired_vs_v0.9"][sp].items():
        s_, t_ = c["score"], c["topo_err"]
        L.append(f"| {b} | {s_['mean_diff']:+.1f} | [{s_['ci95'][0]:+.1f}, {s_['ci95'][1]:+.1f}] | {s_['wilcoxon_p']:.2g} | {s_['wins']}/{s_['n']} | {t_['mean_diff']:+.1f} | {t_['wilcoxon_p']:.2g} |")
L += ["\n### Strata (mean Score)\n", "| stratum | n | v0.9 | v0.8 | scaffold copy (pen) | hindsight best parent (native) |", "|---|---:|---:|---:|---:|---:|"]
for lab, v in res["strata"].items():
    L.append(f"| {lab} | {v['v0.9']['n']} | {v['v0.9']['score']:.1f} | {v['v0.8']['score']:.1f} | {v['scaffold_copy_pen']['score']:.1f} | {v['hindsight_best_parent_native']['score']:.1f} |")
(OUT / ("results_final.md" if FINAL else "results_dev.md")).write_text("\n".join(L) + "\n")
print("\n".join(L))
