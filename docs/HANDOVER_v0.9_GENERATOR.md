# Handover: build the v0.9 rune generator

For the coding agent taking over glyph generation. Written 2026-12-12 at the creator's request. Read this whole file first, then `AGENTS.md`.

## 1. Goal

Build a generator that draws a child rune from its two parent runes so that it is **comprehensive and rune-like**: it reads as a deliberate glyph in one consistent hand, and its ancestry is visible. It should come much closer to the creator's hand-drawn child than v0.8. The creator (Jaia) judges the result personally; no single number decides go/no-go.

## 2. Where things stand

- **Library:** 111 runes, 104 active binary recipes for generation (Move deferred, People variable, Magic and the 4 foundations have no recipe). Registry: `library/Manaforger-v0.4-reviewed/runes.json`, recipes: `compositions.json`.
- **Original glyphs:** `research/Manaforger-v0.8-engine/inputs/svg/R*.svg` (immutable; never overwrite). Centerline polylines: `inputs/geometry.json` (`approximate_centerline_polylines`, `isolated_centerline_points`). Motifs (enclosures, compact marks, fragments): `inputs/motifs.json`.
- **v0.8 generator:** `research/Manaforger-v0.8-engine/engine.py`. It overlays and rescales parent polylines with hand-coded operators. Visual quality is poor.
- **Approved fidelity score:** `research/Manaforger-v0.8-glyph-scores/score_glyph.py`. Score = 100 × √(Ink × Space). Ink is the overlap of normalised single-pen stroke maps; Space is the mean of exp(−|DA − DB| ÷ 5 px) over distance-to-stroke maps. v0.8 averages **13.1 / 100** (best 31.7 Sun, none ≥ 50) and beats the hindsight best-parent copy in only **31 / 104**. Per-rune results: `glyph_scores_v0.8.csv`; visual: `glyph_scores_sheet.png`.
- **Creator reviews:** 20 high-impact inheritance cases with verbatim notes in `reviews/manaforger_priority_geometry_review.json`, structured in `research/Manaforger-v0.7-inheritance-reviewed/inheritance_cases.csv`.
- **Prior-art research:** `docs/PRIOR_ART_REPORT.md`. Read sections "Overlay is fusion", "Ten techniques" and "Three generator architectures".
- **Inferred roles:** `research/Manaforger-v0.9-role-inference/` (see section 5).
- **Source PDFs:** `sources/`; run `python scripts/restore_sources.py` to rebuild the two split PDFs. Class.pdf pp. 1–5 hold the hand-drawn alphabet with recipes.

## 3. Hard rules (from `AGENTS.md`, non-negotiable)

- Work on a branch `research/v0.9-composition`, in a new folder `research/Manaforger-v0.9-composition/`. Never change canon, recipes, R IDs or original SVGs.
- **Never use the target glyph during generation.** Shared parameters may be fitted on other runes' hand-drawn children only when the rune being generated is held out (grouped leave-one-out, section 7).
- No new runes or recipes. Do not invent an entropy formula. Foundation percentages are not ink proportions.
- Roles are recipe-local, not per rune.
- One font/style. Curved fragmented shapes express Entropy. Repetition is aesthetic, not a semantic rule.
- Every candidate records input IDs, roles, mode, operations, parameters, seed, version, scores and status `experimental`.
- Report failures plainly. Do not claim success from a metric that improves while the glyphs still look poor.
- Update `docs/RESEARCH_LOG.md` (date, commit, inputs, method, outputs, failures, next action). Open a PR that lists changed assumptions, splits, baselines, failure examples and any creator decisions needed. Jaia is merge authority.

## 4. Creator decisions (2026-12-12)

| # | Question | Decision |
|---|---|---|
| 1 | Role + layout labels for all 104 recipes | **Infer them** and give each parent a **ruling percentage**; the higher-weighted parent rules the layout. Jaia reviews the list. Done provisionally (section 5). |
| 2 | Per-stroke provenance (which child stroke came from which parent stroke) | **Does not exist.** No stroke-level review has been done. Do not assume it. |
| 3 | Fit shared operator parameters on other runes' hand-drawn children | **Allowed**, only with the tested rune held out. |
| 4 | Use of the 20 reviewed cases | **Use them to design operators, report them separately, and seal 5–8 as a final test.** Sealed (seed 20261212): **Cube, Darkness, Energy, Mold, Power, Sun.** Do not look at their scores, fit on them, or pick candidates with them until the final run. |
| 5 | Must both parents be visible? | **Operator parents are exempt.** For them, check that the expected transform was applied (e.g. Change → extrusion in Cube) instead of looking for their strokes. |
| 6 | Pen style | **Keep v0.8's pen:** constant stroke width 2.8 in a 100-unit viewBox, round caps and joins, black on white. |
| 7 | Go/no-go | **Jaia reviews personally.** The goal is runes that are comprehensive and rune-like. Report every metric, but none of them alone decides. |
| 8 | Blinded "which is hand-drawn?" test | **Multiple independent agents judge first, then present results to Jaia.** |

## 5. Inferred roles (provisional)

`research/Manaforger-v0.9-role-inference/inferred_roles.csv` gives, for every recipe, a ruling % per parent, the proposed scaffold, a proposed layout mode and a confidence. Read that folder's README. In short:

- **11 rows** use the creator's named roles; **6** are same-parent recipes (100%, transform); **87** use 0.7 × ink share + 0.3 × shape evidence.
- Confidence is mostly low (7 high, 30 medium, 61 low). Treat it as a starting prior, not truth. Jaia still has to review it.
- **Key finding:** under uniform scale, mirror and translation, the hand-drawn children barely contain their parents (median z 0.12; shape evidence matched the creator's named scaffold in only 4 of 8 cases; "more ink = scaffold" matched 5 of 8). **The creator redraws parents in the child's own composition rather than copying them.** Rigid stroke reuse cannot reach the targets. Inheritance has to work through transformed, restyled motifs.
- The ruling % reads the hand-drawn child. Use it only for runes that are held out of the test being run.

## 6. What to build (in order)

### Step 1: reproduce and set baselines

Rerun v0.8 (`engine.py --benchmark`) and the approved score (`research/Manaforger-v0.8-glyph-scores/run_scores.py`). Confirm mean 13.1. Add these baselines, scored on every split:

- **hindsight best-parent copy** (reference only; it uses the target to choose);
- **non-hindsight scaffold copy** (copy the proposed scaffold from the ruling table, no target);
- **v0.8**;
- **random-parent control** (your generator fed two random non-parents; tests whether the recipe helps at all).

### Step 2: add the two diagnostic metrics (report beside the score, do not fold them in)

- **Topology:** junction, endpoint and loop counts from the skeleton graph (`skan`; check that it handles isolated loops) plus clDice. Report the count errors versus the original.
- **Parent recoverability:** for each non-operator parent, split it into parts (skeleton branches or the motifs in `motifs.json`) and search allowed transforms for each part's best directed match into the child. Report the fraction recovered, the rank of the true parents among all 111 runes, and the margin over random non-parents. Operator parents: check the transform instead (decision 5). A plain parent copy should fail this, because only one parent is recoverable.
- Optional: 1D Wasserstein distance between horizontal and vertical ink profiles. Avoid LPIPS, FID, KID and SSIM.

### Step 3: Architecture A, a typed composition grammar (main deliverable)

`child = Compose(roles, mode, θ)`, using the ruling table for roles and mode.

- **Modes (closed set):** juxtapose, stack, inset, enclose, superimpose, attach, replace-part, transform. These come from Blissymbolics, sitelen pona, CJK description languages (CDL/IDS) and the reviewed cases.
- **Layout parameters θ** (split ratio, inset scale, offset) start from Tung 1993 defaults: a simple component next to a complex one takes about 1/3 of the space, similar components split it evenly; an inset parent shrunk by more than about 15% is swapped for a simplified form rather than squashed. Fit θ **per mode** across training-fold recipes, never per target.
- **Operators as shared parametric transforms**, written from the reviewed notes: extrude (Cube), subtractive cancellation with hollow core (Revoke), focus and constricting ring (Control), reorient + curve + drop focal dot (Mold), close openness + angularity + condensed focus (Stagnancy), reflect on temporal axis (Reverse), radiate (Sun), emission marks (Heat), enclose with pointed boundary (This). Apply them to a **stroke graph**, not to an overlay.
- **Representation:** parse each original into a stroke graph: strokes as smooth splines, focal dots as marks, and BPL-style relations (independent / starts at / ends at / along another stroke). Place parts by attaching them to each other, not at absolute coordinates, so connectivity survives rescaling.
- **Restyle, don't copy:** because the children redraw their parents (section 5), inherited motifs should be simplified and redrawn (fewer, fairer strokes; Spiro- or clothoid-style curve refit) rather than pasted as raw centerlines.
- **Render** every candidate from the skeleton with the single v0.8 pen.
- **Choosing among candidates** without the target: both non-operator parents recoverable, shortest program (fewest free constants), balanced ink, distinct from both parents.

### Step 4 (if A works): Architecture B, parent-seeded stroke programs

A BPL-style model (Lake, Salakhutdinov & Tenenbaum, Science 2015; pyBPL is MIT): a stroke-primitive library of about 20–50 entries clustered from the 111 runes, priors on stroke count and relations, and a child sampled as a program whose stroke pool mixes parent A, parent B and the library, weighted by the ruling %. Rank samples by prior likelihood, parent recoverability and a penalty for near-copies. A becomes B's deterministic core.

### Not recommended

Neural font models, latent interpolation (SketchRNN, DeepSVG) and large SVG models need hundreds of fonts or millions of SVGs. A diffvg polish step with target-free losses is optional and comes last; it cannot fix a wrong layout.

## 7. Evaluation protocol

- **Splits:** leave-one-recipe-out, grouped by parent family, so a parent never calibrates and tests the same operator. Report the 20 reviewed cases separately. **Never use the 6 sealed cases until the final run.**
- **Metrics:** approved Score (with Ink and Space shown separately), topology diagnostics, parent recoverability, rank of the true child among 111 given the generated glyph (evaluation only).
- **Statistics:** Wilcoxon signed-rank on paired per-recipe differences against each baseline; bootstrap confidence intervals that resample parent groups; results stratified by tree depth and complexity.
- **Blinded agent review (decision 8):** at least 3 independent agents, each with no access to your code, logs or scores. Each sees randomised pairs (hand-drawn vs generated) and picks the hand-drawn one; separately names both parents from the generated glyph (semantics); separately rates "looks like the Manaforger hand" 1–5 (aesthetics). Report per-agent accuracy (with 20 pairs, 15/20 correct beats chance at p ≈ 0.02) and agreement between agents. Then present to Jaia.
- **What to hand Jaia:** a contact sheet (original | v0.8 | v0.9 per rune, sorted by score), the metric table, the agent review summary, the worst 10 failures with a diagnosis each, and a list of decisions needed.

## 8. Success bar for v0.9

- Beats the non-hindsight scaffold copy and v0.8 on the approved score with a paired test, without worse topology error.
- Both non-operator parents recoverable more often than in v0.8.
- Glyphs that Jaia judges rune-like. Beating the hindsight best-parent copy in a clear majority of recipes is a stretch goal.

## 9. Known gaps

- No stroke-level provenance exists (decision 2).
- The ruling table is provisional and mostly low-confidence; the 20 reviewed cases are the only creator ground truth.
- v0.7 motif matches (`research/Manaforger-v0.7-compounds/compound_parent_examples.json`) are labelled "not proof of inheritance".
- 16 calligraphic variants are indexed but not vectorised. Centerlines are approximate.
- Move (deferred recipe) and People (variable multiplicity) are not generated themselves, as in v0.8. Recipes that use them as a parent are included and use their original glyphs.
