# v0.8 glyph scores — ink + white space

Experimental evaluation only. Nothing in the library, the original SVGs or the v0.8 outputs was changed.

Every v0.8 generated glyph (104) is compared with the original SVG of the same rune in `../Manaforger-v0.8-engine/inputs/svg`. The creator approved this metric on 2026-12-12 after reviewing the Life example (`life_score_breakdown.png`).

## Formula

**Score = 100 × √(Ink × Space)**, from 0 to 100. An original scored against itself gets 100.

1. **Normalise.** Each glyph is rendered, cropped to its ink, kept at its aspect ratio and centred in a 256 px frame with an 8% margin. Position and overall size are not scored; shape is.
2. **One pen.** Strokes are thinned to centrelines and redrawn with a 3 px pen radius, so line thickness does not count.
3. **Ink.** The overlap of the two stroke maps (shared pixels ÷ pixels in either).
4. **Space.** For each pixel inside the frame, take its distance to the nearest stroke in each glyph (DA, DB). Space is the mean of exp(−|DA − DB| ÷ 5 px). A pixel counts fully only if it sits the same distance from ink in both glyphs, so empty pockets, gaps and enclosed areas must be in the same places. The 5 px tolerance is about 2% of the glyph's width.
5. **Combine.** The square root of the product, so a glyph that fails on either ink or space scores low.

A looser white-space measure (weighted overlap of the distance maps) was tried first and rejected: an unrelated rune (Ocean vs Life) still got 48% space.

Calibration against the original Life: itself 100, v0.8 Life 19.1, parent copies Order 14.6 and Entropy 14.5, unrelated Ocean 7.8.

## Results

| | n | mean score | beats best-parent copy |
|---|---:|---:|---:|
| All | 104 | 13.1 | 31 |
| Reviewed (development) | 20 | 16.7 | 10 |
| Unreviewed | 84 | 12.2 | 21 |

The highest score is 31.7 (Sun), then 30.9 (Cube). No glyph reaches 50. The lowest are Change (4.0), Square (5.1) and Line (6.4). The v0.8 scores are spread much like simply copying the better parent's original glyph, which confirms the creator's visual review: no generated rune is close to its original.

"Best-parent copy" uses the target to choose the better parent, so it is a hindsight oracle, not a fair generator baseline.

## Files

- `score_glyph.py`: the metric.
- `run_scores.py`: scores all 104 and rebuilds the CSV and figures. Run from this folder after `pip install -r requirements.txt` (CairoSVG needs system Cairo).
- `glyph_scores_v0.8.csv`: per-rune score, ink %, space %, best parent and its score, sorted best to worst.
- `glyph_scores_sheet.png`: every original next to its generated glyph, with scores.
- `glyph_scores_distribution.png`: score histogram, v0.8 vs best-parent copy.
- `life_score_breakdown.png`: the worked example (ink overlay and white-space maps).

## Caveats

- The metric scores shape fidelity to the original only. It says nothing about semantic inheritance, and a new glyph that is beautiful and correctly derived but drawn differently would score low.
- Originals are compared from the native-vector SVG baseline, not the scanned pages.
- The 5 px tolerance and 3 px pen were chosen on the Life example and approved by the creator; they were not tuned on the full set.
