# Manaforger v0.9-composition: Architecture A (typed composition grammar)

**Status: experimental. Nothing here is canon.** No library entry, recipe, R ID or original SVG was changed. Every generated glyph carries `status: experimental` and its full provenance in `<metadata>`. Jaia (the creator) decides go/no-go.

## Bottom line

- **The approved Score did not move.** v0.9 averages **12.7** over all 104 recipes, against 13.1 for v0.8 (Δ −0.3, 95% CI [−0.7, +0.1], n.s.). It beats the same-pen non-hindsight scaffold copy (+0.7, p = 0.010, 67/104 wins). It beats the hindsight best-parent copy in only 42/104 recipes.
- **Sealed final test** (Cube, Darkness, Energy, Mold, Power, Sun, unsealed once at the end): v0.9 **16.1** vs v0.8 17.9 (3/6 wins, n.s.); beats the scaffold copy 6/6 (p = 0.016). v0.8 is **not blind** on these six, because its hand-written fixtures were developed on them. v0.9 is blind on them.
- **Topology:** v0.9's summed count error is 17.7 vs v0.8's 18.8 (n.s.). It is worse than the plain scaffold copy (15.5), because composing adds parts.
- **Parents are readable.** Three blinded judges named **both** parents for 18/20 v0.9 glyphs each (chance ≈ 1/15). The automatic recoverability test finds both parents in 14/104 recipes vs 2/104 for v0.8. That second number is partly by construction, because selection optimises it.
- **The glyphs do not pass as hand-drawn.** Judges found the hand-drawn glyph in 16, 18 and 19 of 20 pairs (p ≤ 0.006 each). The "Manaforger hand" rating is 2.58 for v0.9 vs 2.50 for v0.8 and 3.53 for originals.
- **Against the handover's §8 bar:** (1) not met, since v0.9 does not beat v0.8 on Score; (2) met, but partly circular; (3) for Jaia. Stretch goal not met.

## What the evidence says (the useful part)

1. **The Score cannot see ancestry at this level.** The random-parent control (the same generator fed two random non-parents) scores 13.0, the same as v0.9 (12.7) and v0.8 (13.1). No generated glyph lets the Score pick out its own child (median rank of the true child ≈ 51 of 111, chance ≈ 56). Differences of ±1 point are within what random parents achieve. Score is a fidelity measure for near-correct glyphs, not a guide below about 20.
2. **The children are simpler than their parents combined.** In 102/104 recipes the hand-drawn child has less scale-normalised ink than its two parents together; the median is **half**. Any grammar that keeps both parents whole produces glyphs about twice as busy as the creator's. The judges named this cue ("two motifs pasted side by side", "stray fragments", versus "one unified gesture"). This is the main lesson for the next architecture: **select and merge parts, don't place whole parents.**
3. **The representation caps every copy-based method.** Rendering a rune's own derived centerlines with the v0.8 pen scores only about 55/100 against itself (v0.8's centerlines: 54.1; Magic 7.6). A heavier pen matched to the corpus weight raises that ceiling to about 63, but changes generated-glyph scores by under 0.3 (`outputs/sensitivity_pen.json`), so pen weight is not the bottleneck.
4. **Fusion is worst, as the prior-art report predicted.** The provisional table's "superimpose / balanced blend" heuristic made the most cluttered glyphs; switching those 29 unreviewed recipes to juxtapose/stack (rev1) cut topology error from 20.6 to 18.0 without changing Score.
5. **Operators written from the creator's notes partly work.** Change→extrude produces a clean cube (Cube 26.2; every copy baseline ≤ 22.5; v0.8, tuned on Cube, 30.9). Radiate (Sun) and focus+ring (Control) read correctly. Cancel (Revoke) is the worst glyph of the run (2.1): it doubles and mirrors where the original condenses.

## What was built

| Layer | File | Notes |
|---|---|---|
| Stroke graph | `mf/strokegraph.py`, `outputs/stroke_graphs.json` | Raster 400 px → pinhole fill → compact-mark (dot) detection, specks flagged → skan skeleton graph → spur pruning, junction contraction → good-continuation chaining (≤ 62°) → smoothing. BPL relations (independent/start/end/along) per stroke end. Derived layer; originals untouched. |
| Grammar | `mf/grammar.py` | Parts, **restyle** (3 levels; Tung rule: a part shrunk > 15% is redrawn in its simpler form), attachment by sliding to a gap (not absolute coordinates), modes: juxtapose, stack, inset (largest empty disk), enclose (modifier hull), superimpose, attach (BPL start relation at extremities; mirrored pairs), replace-part, around (donor's own fragments as emission marks), and operators: extrude, cancel, focus+ring, mold, restrict, radiate. |
| Planner + selection | `mf/compose.py` | Reviewed recipes: plan written from the creator's verbatim notes (table in the file). Others: **target-free** ruling = parent ink share only (the provisional table's 87 heuristic rows also use `shape_z`, which is measured on the hand-drawn child, so it is not used for generation). Mode from the ruling ratio. Candidates are chosen by a fixed, pre-registered target-free rule (parent containment, ink balance, near-copy penalty, program length). |
| θ fitting | `mf/fit.py`, `run_grid.py` | Per-family θ (split ratio × Tung default, gap, inset/attach/superimpose scale, restyle level) by **grouped leave-one-out**: training excludes the test recipe, every recipe sharing a parent with it, recipes using its child as a parent, and all sealed recipes. |
| Metrics | `mf/metrics.py` | Topology (junctions, endpoints, loops, components from the score's own skeleton), clDice, profile W1, child rank among 111, parent recoverability (parts × 3 scales × 4 rotations × mirror × all translations via FFT; rank among 111 + margin over 10 seeded random non-parents). |
| Evaluation | `evaluate.py`, `stats.py`, `make_sheets.py`, `sensitivity_pen.py` | Wilcoxon (one-sided, paired), parent-cluster bootstrap CIs, depth/complexity strata. |
| Blinded review | `blind_package.py`, `score_review.py`, `outputs/blind_review/` | Package, answer key, 3 judges' raw answers, summary. |

## Results

Full tables: `outputs/results_final.md` (all 104, development, reviewed, unreviewed, sealed, strata). Per-recipe, per-system metrics: `outputs/metrics_final.csv`. Pre-registered run before rev1: `outputs/prereg/`.

All 104 recipes (mean):

| system | Score | Ink % | Space % | topo err | clDice | child rank (median) | both parents recovered |
|---|---:|---:|---:|---:|---:|---:|---:|
| **v0.9** | 12.7 | 7.5 | 21.9 | 17.7 | 0.141 | 51 | 14 |
| v0.8 | 13.1 | 7.8 | 22.5 | 18.8 | 0.144 | 54 | 2 |
| scaffold copy, same pen (non-hindsight) | 12.0 | 6.7 | 22.0 | 15.5 | 0.126 | 46 | 7 |
| scaffold copy, native SVG | 12.8 | 7.4 | 22.6 | 21.3 | 0.139 | 56 | 5 |
| random-parent control | 13.0 | 7.8 | 21.9 | 16.0 | 0.144 | 47 | 3 |
| hindsight best parent, same pen | 13.5 | 8.0 | 23.3 | 15.3 | 0.150 | 31 | 9 |
| hindsight best parent, native SVG | 14.5 | 8.9 | 24.2 | 18.4 | 0.166 | 29 | 5 |
| original (reference) | 100 | 100 | 100 | 0 | 1 | 1 | 3 |

Splits (v0.9 / v0.8 / same-pen scaffold copy): unreviewed 84: 12.3 / 12.2 / 11.5; reviewed design set 14 (optimistic): 14.0 / 16.2 / 14.9; **sealed 6: 16.1 / 17.9 / 12.4**. Even the original hand-drawn children have "both parents recovered" in only 3/104 recipes, which confirms the role-inference finding that the creator redraws rather than copies.

## Blinded agent review (decision 8)

3 independent agents saw only a neutral image package (no code, logs or scores). Originals were re-rendered through the same pen, so judges compared form, not ink texture. Recipes: 20 drawn with seed 20261213 from all 104.

| judge | picked hand-drawn (of 20) | p (one-sided) | both parents named (of 20) | rating original / v0.8 / v0.9 |
|---|---:|---:|---:|---|
| 1 | 16 | 0.006 | 18 | 3.65 / 2.40 / 2.65 |
| 2 | 18 | 0.0002 | 18 | 3.45 / 2.55 / 2.25 |
| 3 | 19 | < 0.0001 | 18 | 3.50 / 2.55 / 2.85 |

Agreement: same task-1 choice 80–95%; rating Spearman 0.81–0.85. Only **This** fooled all three judges; Circle, Plant, Energy and Revival each fooled one.
Limitations: (a) judge 2 noticed that the task-2 glyphs repeat task-1 images, which could reveal answers; all three report answering task 1 first, but this is a protocol flaw to fix next time. (b) Parent naming was not run for v0.8, so it has no baseline. (c) The lineup shows the parents' own glyphs, which favours copy-like composition.

## 10 worst v0.9 glyphs (`outputs/worst10_final.png`)

| rune | v0.9 | diagnosis |
|---|---:|---|
| Revoke (reviewed) | 2.1 | Cancel operator mirrors and keeps too much; the original condenses into one small vertical form with a hollow core. Operator design is wrong. |
| Free | 4.8 | Target-free ink share made Control the scaffold; the original keeps Revoke's curved flanks around a central mass (enclose-like). Wrong role and mode. |
| Vessel | 6.5 | Two parents stacked; the original is a single drop outline (an abstraction of Store's contour). Needs reduction, not composition. |
| Succeed | 6.5 | Destination's pinwheel copied almost whole, Intent tiny; the original is one spiral + stroke. Near-copy of the scaffold. |
| Earth (Nature+Nature, unreviewed) | 6.6 | Generic self-juxtaposition of a fragmented parent; the original is one condensed curl. Same-parent recipes need their own operator. |
| Ocean | 6.7 | Water's dense textured form dominates; the original is minimal (wave, corner, dot). Child much simpler than parents. |
| Increase | 7.3 | Light juxtaposed with a tiny Change; the original looks like Change's curves multiplied (cf. the creator's Grow note). The Change role did not transfer. |
| Cone | 7.4 | Triangle beside Sphere; the original is a solid (triangle on an elliptical base). Needs a "solid/3-D" operator like extrude (Square→Cube). |
| Durability | 7.6 | Power stacked over Control; the original is Control's pointed silhouette as a triangle with flanking strokes. Silhouette abstraction missing. |
| Line | 7.7 | Mold + Direction juxtaposed; the original is a single arrow gesture. Reduction to one gesture missing. |

The common thread is that the creator reduces two parents to one gesture or silhouette. Placing parts cannot express that.

## Changed assumptions (vs v0.8 and the handover)

- Parents are parsed into a **new derived stroke graph** instead of v0.8's centerlines (dots and specks are separated; Magic's ring is kept as a ring).
- **Target-free ruling** for unreviewed recipes (ink share only), because the provisional table's `shape_z` reads the child. The table's own scaffold is reported only as a baseline.
- **rev1** (post-hoc, logged in `PREREGISTRATION.md`): no heuristic superimpose for unreviewed recipes.
- The creator's "temporal axis" (Reverse) and modifier (Death, Darkness) roles are treated as visible parents (stack/inset). Operator parents exempt from recoverability: Change in Cube, Manifest in Sun, and the second copy in same-parent recipes.

## Disclosures

- During orientation I viewed an all-111 contact sheet of the originals, which includes the six sealed glyphs. Their plans and operators were written only from the creator's verbal notes (which the handover assigns to them). Default parameters were used, never fitted, and the generated sealed glyphs were not viewed or scored before the final run.
- The 14 reviewed development cases informed operator design, so their numbers are optimistic. The unreviewed mode rule (rev1) was changed after viewing development results; θ is still LOO.

## Reproduce

```
pip install numpy scipy scikit-image Pillow CairoSVG matplotlib skan   # CairoSVG needs system Cairo
cd research/Manaforger-v0.9-composition
python -c "from mf.graphs import build; build()"     # stroke graphs (6 s)
python run_grid.py                                   # development θ grid (≈ 4 min, 4 CPUs)
python evaluate.py && python stats.py                # development metrics (≈ 20 min)
python run_grid.py --final && python evaluate.py --final && python stats.py --final && python make_sheets.py --final
python sensitivity_pen.py
python blind_package.py <dir>  # then collect judges' JSON into outputs/blind_review/ and run score_review.py
```
Environment: Python 3.13.18, numpy 2.5.3, scipy 1.18.1, scikit-image 0.26.0, CairoSVG 2.9.1, Pillow 13.0.0, skan 0.13.1, Linux x86-64. v0.8 reproduced byte-identically (all 104 SVGs) and the approved score reproduced exactly (mean 13.1, best 31.7) from main @ b174958.
