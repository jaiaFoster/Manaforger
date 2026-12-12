"""Score the blinded agent review against the answer key. Inputs: outputs/blind_review/judge_*.json."""
import json, itertools
import numpy as np
from scipy.stats import binomtest, spearmanr
from mf.common import OUT
K = json.load(open(OUT / "blind_review_key.json")); J = {p.stem: json.load(open(p)) for p in sorted((OUT / "blind_review").glob("judge_*.json"))}
res = {"judges": {}, "agreement": {}}
t1 = {}
for j, a in J.items():
    pairs = sorted(K["task1"]); correct = [a["task1"][p][0].upper() == K["task1"][p]["hand_drawn"] for p in pairs]; t1[j] = correct
    n = sum(correct); p = binomtest(n, len(pairs), 0.5, alternative="greater").pvalue
    both = one = 0; hits = 0
    for g, k in K["task2"].items():
        guess = {x.strip().lower() for x in a["task2"][g]}; true = {x.lower() for x in k["true_parents"]}
        h = len(guess & true); hits += h; both += h >= min(2, len(true)); one += h >= 1
    r = {s: [] for s in ("original", "v0.8", "v0.9")}
    for g, k in K["task3"].items(): r[k["system"]].append(float(a["task3"][g]))
    res["judges"][j] = dict(task1_correct=n, task1_n=len(pairs), task1_p_one_sided=round(float(p), 4),
                            task1_note="correct = picked the hand-drawn glyph; 50% = the generated glyph is indistinguishable",
                            task2_both_parents=both, task2_at_least_one=one, task2_parent_hits=hits, task2_chance_hits=round(20 * 2 * 2 / 6, 1),
                            task3_mean={s: round(float(np.mean(v)), 2) for s, v in r.items()}, notes=a.get("notes", ""))
for a, b in itertools.combinations(J, 2):
    agree = float(np.mean([x == y for x, y in zip(t1[a], t1[b])]))
    ga = [J[a]["task3"][g] for g in sorted(K["task3"])]; gb = [J[b]["task3"][g] for g in sorted(K["task3"])]
    res["agreement"][f"{a} vs {b}"] = dict(task1_same_choice=round(agree, 2), task3_spearman=round(float(spearmanr(ga, gb)[0]), 2))
# per recipe: how many judges were fooled by v0.9
res["per_recipe_task1_fooled"] = {K["task1"][p]["recipe"]: sum(not t1[j][i] for j in t1) for i, p in enumerate(sorted(K["task1"]))}
(OUT / "blind_review" / "summary.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
