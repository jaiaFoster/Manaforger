"""Build the blinded review package (neutral file names) + a separate answer key. Run after the final run.
Usage: python blind_package.py <package_dir>"""
import sys, json, random, csv
from pathlib import Path
from PIL import Image, ImageDraw
from mf.common import OUT, E8, original_svg, recipes, ID, NAME
from mf.sheet import tile
from mf import compose as C, grammar as G
# originals are re-rendered through the same pen (from their stroke graphs) so judges compare form, not ink texture
pen_orig = lambda r: C.to_svg([G.part(r['name'], 'original')], 'glyph')
pkg = Path(sys.argv[1]); [ (pkg / d).mkdir(parents=True, exist_ok=True) for d in ("task1_pairs", "task2_parents", "task3_ratings")]
R = recipes(); rng = random.Random(20261213); pick = rng.sample(R, 20)
key = dict(seed=20261213, recipes=[r["name"] for r in pick], task1={}, task2={}, task3={})
gen = lambda r: (OUT / "generated" / f"{r['rid']}.svg").read_text()
v08 = lambda r: (E8 / "generated" / f"{r['rid']}.svg").read_text()
T = 300
for i, r in enumerate(pick, 1):
    left_is_orig = rng.random() < 0.5
    a, b = (pen_orig(r), gen(r)) if left_is_orig else (gen(r), pen_orig(r))
    im = Image.new("RGB", (2 * T + 40, T + 40), "white"); d = ImageDraw.Draw(im)
    im.paste(tile(a, T), (10, 30)); im.paste(tile(b, T), (T + 30, 30)); d.text((T // 2, 8), "LEFT", fill=0); d.text((T + 20 + T // 2, 8), "RIGHT", fill=0)
    im.save(pkg / "task1_pairs" / f"pair_{i:02d}.png"); key["task1"][f"pair_{i:02d}"] = dict(recipe=r["name"], hand_drawn="LEFT" if left_is_orig else "RIGHT")
# task 2: generated glyph + 6 named options (2 true parents + 4 random distractors)
pool = sorted(NAME.values())
for i, r in enumerate(pick, 1):
    true = list(dict.fromkeys([r["a"], r["b"]]))
    opts = true + rng.sample([n for n in pool if n not in true and n != r["name"]], 6 - len(true)); rng.shuffle(opts)
    S = 170; im = Image.new("RGB", (S * 3 + 20, T + 2 * (S + 24) + 40), "white"); d = ImageDraw.Draw(im)
    d.text((10, 6), "GLYPH (which two of the six options below are its parents?)", fill=0)
    im.paste(tile(gen(r), T), ((S * 3 + 20 - T) // 2, 22))
    for j, n in enumerate(opts):
        x, y = 10 + (j % 3) * S, T + 34 + (j // 3) * (S + 24)
        d.text((x + 4, y), f"{j+1}. {n}", fill=(0, 0, 160)); im.paste(tile(original_svg(ID[n]), S - 10), (x, y + 14))
    im.save(pkg / "task2_parents" / f"glyph_{i:02d}.png")
    key["task2"][f"glyph_{i:02d}"] = dict(recipe=r["name"], options=opts, true_parents=true)
# task 3: 60 shuffled singles
items = [(r, "original", pen_orig(r)) for r in pick] + [(r, "v0.8", v08(r)) for r in pick] + [(r, "v0.9", gen(r)) for r in pick]
rng.shuffle(items)
for i, (r, s, svg) in enumerate(items, 1):
    tile(svg, T).save(pkg / "task3_ratings" / f"glyph_{i:02d}.png"); key["task3"][f"glyph_{i:02d}"] = dict(recipe=r["name"], system=s)
(OUT / "blind_review_key.json").write_text(json.dumps(key, indent=1))
print("package ->", pkg, "; key ->", OUT / "blind_review_key.json")

# combined pages (fewer images for judges): task1 4 pairs/page, task3 12 glyphs/page; task2 stays one per page
def pages(folder, per, cols, prefix):
    fs = sorted((pkg / folder).glob("*.png"))
    for p0 in range(0, len(fs), per):
        ims = [Image.open(f) for f in fs[p0:p0 + per]]; w, h = ims[0].size
        rows = (len(ims) + cols - 1) // cols; page = Image.new("RGB", (cols * w, rows * (h + 26)), "white"); d = ImageDraw.Draw(page)
        for j, (f, im) in enumerate(zip(fs[p0:p0 + per], ims)):
            x, y = (j % cols) * w, (j // cols) * (h + 26); d.text((x + 8, y + 6), f.stem, fill=(200, 0, 0)); page.paste(im, (x, y + 22))
        page.save(pkg / f"{prefix}_page{p0 // per + 1}.png")
pages("task1_pairs", 4, 2, "TASK1"); pages("task3_ratings", 12, 4, "TASK3")
