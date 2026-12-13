"""Contact sheet (original | v0.8 | v0.9, sorted by v0.9 score) and the 10 worst failures."""
import sys, csv
from mf.common import OUT, E8, original_svg, recipes
from mf.sheet import sheet
FINAL = "--final" in sys.argv
rows = list(csv.DictReader(open(OUT / ("metrics_final.csv" if FINAL else "metrics_dev.csv"))))
D = {}
for r in rows: D.setdefault(r["system"], {})[r["name"]] = r
RP = {r["name"]: r for r in recipes()}
names = sorted(D["v0.9"], key=lambda n: -float(D["v0.9"][n]["score"]))
items = []
for n in names:
    r = RP[n]; v9, v8 = D["v0.9"][n], D["v0.8"][n]
    flag = " [SEALED]" if r["split"] == "sealed" else " [reviewed]" if r["split"] == "reviewed_dev" else ""
    items.append((f"{n} = {r['a']} + {r['b']}{flag}",
                  [original_svg(r["rid"]), (E8 / "generated" / f"{r['rid']}.svg").read_text(), (OUT / "generated" / f"{r['rid']}.svg").read_text()],
                  ["original", f"v0.8 {float(v8['score']):.1f}", f"v0.9 {float(v9['score']):.1f}"]))
suffix = "final" if FINAL else "dev"
sheet(items, OUT / f"contact_sheet_{suffix}.png", T=130, cols_per_row=4,
      header=f"Manaforger v0.9-composition (experimental) - original | v0.8 | v0.9, sorted by v0.9 approved score ({len(items)} recipes)")
worst = names[-10:][::-1]
sheet([it for it in items if it[0].split(" =")[0] in worst][::-1], OUT / f"worst10_{suffix}.png", T=170, cols_per_row=2,
      header="10 lowest v0.9 scores: original | v0.8 | v0.9")
print("worst:", worst)
