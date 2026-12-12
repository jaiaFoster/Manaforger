# Manaforger v0.8 — role-aware transformation prototype

Experimental research overlay, not a canonical library replacement. The previous library is the source of truth. All included original SVGs, registry data and creator notes are unchanged snapshots. All 104 generated SVGs are experimental.

## Usage

Python 3.10+; install `pip install -r requirements.txt`. CairoSVG also needs a system Cairo installation.

```
python engine.py Life Revoke --output candidate.svg
python engine.py Square Change --fixture Cube --output cube.svg
python engine.py --benchmark
python build_gallery.py
```

Open `benchmark_gallery.html` in a browser; it is self-contained. Filter by development/test cases or improvement, sort by distances and download individual candidate SVGs. No network access is needed. `benchmark.csv` and `generated_registry.json` give recipe IDs, roles, transformation, weights and scores. The source order of constituents is preserved in benchmark records; the engine's role inference does not establish canonical commutativity.

## Design

20 creator-reviewed recipes are explicit development fixtures. Operations such as focal constriction, fragmentation, suppression, reflection, enclosure, extrusion and radiation are hand-implemented hypotheses inspired by the review, not recovered creator equations. Generic inference for other pairs uses parent identities and depth, not child glyphs or child labels. Some roles and transformations are necessarily coarse. Analytic circles, boundaries, directional marks and pictographic additions are explicit procedural geometry, not claimed to be inherited strokes. The cancellation rule is selective stroke retention, not a validated physical interference model. A single constant-width rendering style is used for candidates, not yet an approved font. The candidate geometry is approximated from source centerlines, not original pen trajectories.

The optional weighting heuristic uses the donor's most concentrated foundation: weight = clip(1 + .45*(donor concentration - scaffold concentration), .8, 1.25). Unknown vectors are neutral; only certain donor-based operations use the weight. This is a testable hypothesis, not a canon law or ink proportion. Ties choose the first foundation in registry order.

## Evaluation

One output per known binary derived identity; Family's reversed alternative is retained in the input registry but excluded from duplicate counting. Four foundations and Magic do not have binary recipes; deferred Move and variable-multiplicity People are excluded. Total 104: 20 reviewed development, 84 unreviewed test. Unreviewed is not a fully blind holdout: all original glyphs were available in prior research, and some are parents of other cases. Generator consumes only parent geometry plus its rule configuration; target glyph is read for evaluation. The fixture option uses creator guidance specific to a known child. No target-derived optimization or candidate selection was performed during this benchmark.

Two independent measures (lower is better): whole = symmetric mean nearest skeleton distance in normalized 100-unit coordinates; relational = 0.65 times total variation of spatial pair distance/orientation histogram plus 0.35 times connected-component descriptor distance. This coarse relational proxy is not numerically identical to the v0.7 compound-template metric; both channels are reported independently. Ink IoU is also reported, with caveats about stroke width. Copy baselines: scaffold copy uses the same centerline renderer/normalization; best-parent oracle is the lower whole distance of either parent copy, chosen with target access for evaluation only. Native parent oracle compares original SVG parent geometry. No score measures true semantic or aesthetic validity. Semantic role traces are recorded, not independently validated.

Results: development whole 5.20125 vs scaffold copy 5.51345; relational .28506 vs .26778 (worse). Unreviewed whole 5.91312 vs 6.29950; relational .28562 vs .30718. Both metrics improve in 47/84 unreviewed cases; 4/20 reviewed. Best-parent rendered oracle 5.66674 and native oracle 5.32226 on unreviewed cases, both better than the prototype. Weighting on/off effect on average unreviewed whole is only .00810, relational .00086. Do not infer a reliable concentration law. Average ink IoU .11175 on unreviewed cases. These results show a limited improvement over a fixed scaffold, not a successful reconstruction system.

## Next

Improve actual motif selection and anchors (particularly Revoke, Change, Heat and Power), implement genuine compound transformations instead of entire mini-glyph overlays, and test a frozen role selection model on a pre-registered set of untouched or newly authored glyphs. Use both whole and compound evidence; never discard semantic evidence solely due to shape scores. Preserve all existing art. No new conceptual recipes, no entropy formula and no geometric rune recipe redesign.

Validation: all 104 candidate SVGs parse and rendered for metrics; CLI smoke test passed; gallery JS syntax checked and preview inspected. Full browser interactions were not tested. No production font or independent semantic/aesthetic validation yet.
