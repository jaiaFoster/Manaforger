# Independent algorithm review — v0.8 baseline

## Assignment
The creator considers the first generated glyph results very subpar, as expected for round one. Independently audit the approach, reproduce it, then propose and implement a superior representation and generator. Do not merely tune the current transform parameters. Target is a beautiful coherent runic script that reflects semantic ancestry naturally, not an arbitrary mashup of glyphs. A parallel agent should be able to challenge the current approach freely while preserving all original data.

## Previous work and evidence
v0.1 source reconstruction; v0.2 creator recipe review; v0.3 semantic review; v0.4 operational review; v0.5 native SVG extraction + 16 design decisions; v0.6 primitive extraction; v0.7 compound recognition + 20 high-impact inheritance reviews; v0.8 first role-aware Python generator.

v0.5: 111 original SVGs, approximate centerlines, 6,105 pairwise comparisons. Whole-glyph top-ten direct-parent rate ~15.8%, simple baseline 9.1%. v0.6: 3,679 overlapping candidate elements (684 base segments, 2,823 local fragments, 100 compact marks, 72 enclosed regions), 82 fixed vectors. Simple foundational correlations weak. v0.7: 723 overlapping compound detections, 2,144 relational templates; matched 191 edges: local 12.57%, whole 15.71%, compound 21.47%, equal-rank fusion 22.51%. Only six edges top-ten in both among 191; seven across all 203. Detector misses open Manifest triangles, spirals imperfect; thresholds exploratory. These statistics are descriptive not generalization evidence.

## Reproduce v0.8
From `research/Manaforger-v0.8-engine/` (if using the archive, extract as instructed in the asset manifest):
```
python -m venv .venv
# activate the virtual environment
pip install -r requirements.txt
python engine.py Life Revoke --output candidate.svg
python engine.py Square Change --fixture Cube --output cube.svg
python engine.py --benchmark
python build_gallery.py
```
Python 3.10+; CairoSVG requires system Cairo. v0.8 uses parent approximate centerline polylines and focal marks, recipe-local fixture policies for 20 reviewed examples, simple heuristic inference for the remaining cases. The target glyph is used only for evaluation, not generation. No target-name-specific fixture for unreviewed cases. 104 generated glyphs (20 development, 84 unreviewed), excludes Magic, 4 foundations, deferred Move, variable People; Family alternate not double-counted. Unreviewed is not truly blind because earlier geometry research used the entire corpus and test glyphs may be parents in other cases.

### Numerical results (lower distance is better)
| Split | Whole candidate | Whole scaffold | Compound candidate | Compound scaffold | Both improve |
|---|---:|---:|---:|---:|---:|
| Reviewed 20 | 5.20125 | 5.51345 | .28506 | .26778 | 4/20 |
| Unreviewed 84 | 5.91312 | 6.29950 | .28562 | .30718 | 47/84 |
Unreviewed best-parent rendered oracle 5.66674; native-parent oracle 5.32226, both beat generator. These are retrospective oracles, not available at generation time. Unweighted whole 5.92122, compound .28648 vs weighted 5.91312/.28562. Average ink IoU .11175. Weight model practically ineffective. Averages not aesthetic scores, not semantic proof. Whole metric = normalized symmetric nearest skeleton distance; relational = histogram + connected-component descriptor proxy (not same as v0.7 compound matching). All generated SVGs parsed/rendered in original work; gallery JS syntax checked, not fully browser-tested. No production font.

## Critique and next experiment proposal
1. Establish a stronger geometry representation: native Bezier paths, stroke/compound graphs, explicit topology (open/closed, intersections, relative arrangement), focal anchors, axes and symmetry. Avoid relying on noisy raster skeleton fragments as final drawing geometry. Determine which primitives and compound motifs are meaningful, not simply visually similar. Compare exact original vs normalized path fidelity.
2. Treat semantic operators as transformations on scaffold/anchor graph, not overlay of miniature parents. Modifiers can change geometry without inheriting their strokes. Investigate true selective cancellation (Revoke), focal constraint (Control), horizontal inversion (Reverse), open-flow restriction (Stagnancy), dimensional projection (Cube), compatible curve selection (Mind), emission integration (Heat), and role-aware candidate inference.
3. Separate construction, typography, and evaluation. Candidate SVG path geometry should be smooth and intentional with consistent stroke widths, roundness, balance, negative space and distinctiveness; one font. Avoid artificial symmetry when it conflicts with Entropy. Explore constraint-based procedural synthesis, graph rewriting, or hybrid generative optimization; no automatic adoption.
4. Benchmark frozen model on pre-registered rune-family splits or creator-authored truly unseen examples. Compare simple deterministic parent choice, whole-parent copy oracle, native-parent oracle, current v0.8, and candidate variants. Distinguish target-assisted retrieval vs genuine generation, control data leakage, report metric disagreements and failure cases. Require both whole and compound checks, semantic trace audit, aesthetic/legibility rating by creator; consider blinded side-by-side ranking. Do not claim exact reconstruction is the only valid outcome, but do not confuse attractive new symbols with accurate inheritance.
5. Deliver independent audit with prioritized failure diagnosis, alternative architecture, minimal implemented experiment, benchmark/visual comparison, and what decisions require the creator. Use a separate branch, do not modify reviewed library. No new conceptual combinations until this is mature.

## Reproducibility and artifact contract
Every candidate records input IDs/roles, selected motifs and geometric transformations, parameters, random seed if used, version, evaluation scores and status experimental. Source evidence and original glyphs immutable. When a metric improves but visual quality is poor, report that plainly. Do not claim success from scaffold-only improvement. Use `docs/RESEARCH_LOG.md` for follow-ups.
