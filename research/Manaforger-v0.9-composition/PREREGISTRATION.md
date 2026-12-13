# v0.9-composition: pre-registered evaluation plan

Written and committed **before** any v0.9 result was scored (2026-12-12). Changes after this commit are listed at the bottom with reasons.

## Systems
- **v0.9 (Architecture A)**: typed composition grammar on derived stroke graphs, single v0.8 pen, target-free candidate selection, per-family θ chosen by grouped leave-one-out.
- **v0.8**: committed outputs in `research/Manaforger-v0.8-engine/generated/` (reproduced byte-identically).
- **Non-hindsight scaffold copy**: the parent v0.9 treats as scaffold, copied (a) through the same pen (`scaffold_copy_pen`, the fair comparison) and (b) as its native SVG (`scaffold_copy_native`). Also the provisional table's scaffold as native SVG (`table_scaffold_copy_native`).
- **Random-parent control**: the v0.9 generator fed two seeded random non-parents (same mode family and θ where applicable), scored against the true child.
- **Hindsight best-parent copy** (reference only; it uses the target to choose): native SVG and pen versions.

## Splits
- `unreviewed` (84): the honest test. Mode/roles come from a target-free ink-share ruling; θ from grouped LOO.
- `reviewed_dev` (14): creator notes were used to design their operators and plans, so their numbers are optimistic (design set). Reported separately.
- `sealed` (6: Cube, Darkness, Energy, Mold, Power, Sun): not generated, scored, viewed as generated output, or used for fitting until the final run. Their plans/operators are written only from the creator's verbal notes.
- Grouped LOO: for test recipe r, θ is fitted on recipes of the same family group that share no parent with r, do not use r's child as a parent, and are not sealed.

## Metrics (all reported, none decisive)
- Approved Score = 100·√(Ink·Space) with Ink and Space shown separately (imported unchanged from `Manaforger-v0.8-glyph-scores/score_glyph.py`).
- Topology: junction clusters, endpoints, loops (enclosed background regions ≥ 30 px), components, from the score's own normalised skeleton; absolute count errors vs the original, summed. clDice.
- Parent recoverability (non-operator parents): parts = strokes of the parent's stroke graph (≥ 10 units at extent 80); each part searched over 3 scales (1, 0.72, 0.5) × 4 rotations × mirror × all translations for its best directed match (mean exp(−d/τ), τ equal to the score's 5 px); containment = length-weighted mean; a parent is **recovered** if its containment ranks in the top 10 of all 111 runes **and** exceeds the mean of 10 seeded random non-parents. "Both recovered" = every non-operator parent recovered.
- Profile W1 (horizontal + vertical ink profiles), rank of the true child among 111 by Score (evaluation only).

## Tests
- Wilcoxon signed-rank (one-sided) on per-recipe paired differences of Score and of summed topology error, v0.9 vs each baseline.
- 95% CI of the mean difference by parent-cluster bootstrap (2000 resamples).
- Strata: derivation depth (1–2, 3–5, 6+) and complexity (original endpoint-count tertiles).

## Success bar (from the handover, §8)
1. v0.9 beats `scaffold_copy_pen` and v0.8 on Score with p < 0.05 (unreviewed split and all), without a worse topology error (topology difference not significantly positive).
2. "Both recovered" more often than v0.8.
3. Glyphs Jaia judges rune-like (not decidable here). Stretch: beat hindsight best-parent in a clear majority.

## Target-free selection rule (fixed, not fitted)
`sel = min containment + 0.5·mean containment − 1.0·ink-centroid offset − 0.5·max(0, Score(candidate, parent) − 35)/65 − 0.005·#free constants`.
Uses only the parents' glyphs and the candidate. Note: containment is both selected for and measured, so recoverability gains are partly by construction; Score and topology are not.

## Blinded review
≥ 3 independent agents with no access to code, logs or scores, on images with neutral file names only:
(1) 20 randomised pairs original vs v0.9, pick the hand-drawn one (15/20 beats chance, p ≈ 0.02);
(2) name both parents of 20 v0.9 glyphs from a 6-option lineup (2 true + 4 seeded distractors);
(3) rate 60 shuffled glyphs (20 originals, 20 v0.8, 20 v0.9) 1–5 for "looks like the Manaforger hand".
The 20 recipes are drawn with `random.Random(20261213)` from all 104 after the final run.

## Changes after pre-registration
1. **rev1 (after viewing the development contact sheet and `outputs/prereg/results_dev.md`)**: for *unreviewed* recipes the heuristic "superimpose / balanced blend" mode (29 recipes) is replaced by juxtapose/stack. Reason: those glyphs were visibly the fusion clutter the prior-art report predicts; Bliss rules and VisiBlends prefer sequencing. Creator-specified superimpositions (Life, Mind, Love, Energy) are unchanged. The random-parent control uses the same rule. The pre-registered run is kept in `outputs/prereg/` and both are reported. Because this change was chosen after looking at development results, the unreviewed split is no longer a clean held-out test for mode choice (θ is still LOO). The sealed six all have creator-specified plans, so rev1 does not affect them.
2. Blinded review: originals are shown re-rendered through the same pen from their stroke graphs (BPL-style), so judges compare form rather than ink texture. Decided before any judge saw anything.
