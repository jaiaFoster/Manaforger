"""Score every v0.8 generated glyph against its original SVG. Run from this folder: python run_scores.py"""
import csv, json, sys
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from score_glyph import prepare, score, S
E8 = HERE.parent / "Manaforger-v0.8-engine"
reg = {r["rune_id"]: r["canonical_name"] for r in json.load(open(E8/"inputs"/"registry_snapshot.json"))["runes"]}
id_of = {v: k for k, v in reg.items()}
cache = {}
def O(rid):
    if rid not in cache: cache[rid] = prepare((E8/"inputs"/"svg"/f"{rid}.svg").read_text())
    return cache[rid]
rows = []
for r in csv.DictReader(open(E8/"benchmark.csv")):
    rid = r["rune_id"]; T = O(rid); G = prepare((E8/"generated"/f"{rid}.svg").read_text())
    s, ink, sp = score(T, G)
    pa, pb = score(T, O(id_of[r["parent_a"]]))[0], score(T, O(id_of[r["parent_b"]]))[0]
    rows.append(dict(rune_id=rid, name=r["name"], parents=f'{r["parent_a"]} + {r["parent_b"]}', split=r["split"],
        score=round(float(s), 1), ink_pct=round(float(ink)*100, 1), space_pct=round(float(sp)*100, 1),
        best_parent=r["parent_a"] if pa >= pb else r["parent_b"], best_parent_score=round(float(max(pa, pb)), 1),
        beats_best_parent=bool(s > max(pa, pb))))
rows.sort(key=lambda x: -x["score"])
with open(HERE/"glyph_scores_v0.8.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
C = 6; R = int(np.ceil(len(rows)/C)); fig = plt.figure(figsize=(C*3.4, R*2.05+1.4))
fig.suptitle("v0.8 generated glyphs vs your originals — score = 100 × √(Ink × Space), sorted best to worst\n(left: original · right: generated · green border = beats best-parent copy)", fontsize=15, weight="bold", y=0.997)
for i, r in enumerate(rows):
    a = O(r["rune_id"])[0]; b = prepare((E8/"generated"/f'{r["rune_id"]}.svg').read_text())[0]
    tile = np.ones((S, 2*S+12)); tile[:, :S][a] = 0; tile[:, S+12:][b] = 0; tile[:, S:S+12] = 0.85
    ax = fig.add_subplot(R, C, i+1); ax.imshow(tile, cmap="gray", vmin=0, vmax=1); ax.set_xticks([]); ax.set_yticks([])
    for sp_ in ax.spines.values(): sp_.set_edgecolor("#1a9a4a" if r["beats_best_parent"] else "#bbb"); sp_.set_linewidth(2.5 if r["beats_best_parent"] else 1)
    ax.set_title(f'{r["name"]}  {r["score"]:.1f}\nink {r["ink_pct"]:.0f}% · space {r["space_pct"]:.0f}%', fontsize=10)
plt.tight_layout(rect=(0, 0, 1, 0.985)); plt.savefig(HERE/"glyph_scores_sheet.png", dpi=80)
s = np.array([r["score"] for r in rows]); p = np.array([r["best_parent_score"] for r in rows])
fig, ax = plt.subplots(figsize=(8, 3.6)); bins = np.arange(0, 105, 2.5)
ax.hist(s, bins=bins, color="#d33", alpha=.85, label="v0.8 generated"); ax.hist(p, bins=bins, color="#888", alpha=.55, label="best parent copy")
ax.axvline(100, color="#2a7", lw=2); ax.set_xlim(0, 104); ax.set_xlabel("score"); ax.set_ylabel("runes"); ax.legend(frameon=False)
ax.set_title(f'All {len(rows)}: mean {s.mean():.1f}, best {s.max():.1f}; beats best parent in {sum(r["beats_best_parent"] for r in rows)}/{len(rows)}')
ax.spines[["top", "right"]].set_visible(False); plt.tight_layout(); plt.savefig(HERE/"glyph_scores_distribution.png", dpi=110)
print(f"{len(rows)} scored; mean {s.mean():.1f}; best {s.max():.1f}")
