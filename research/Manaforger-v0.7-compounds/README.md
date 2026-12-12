# Manaforger v0.7 — Compound motif recognition

## Research policy
The creator requires whole-glyph analysis to cross-check local/compound motif matches. No motif match alone establishes graphical inheritance. A disagreement is retained for inspection; even agreement is corroboration, not proof, because all metrics share source geometry. Original glyphs, definitions and recipes are unchanged. Entropy retains the creator's corrected fragmented, irregular curved geometry rule. One font remains the goal.

## Results
111 runes; 723 overlapping candidate observations in 101 runes; 2,144 type-matched relational pair templates across 109 runes. Observations include 8 enclosed focal points, 63 focal surrounds, 423 mirrored curve pairs, 156 fragmented curve pairs, 25 radial arrangements, 37 spiral candidates and 11 triangular enclosures. These counts are detections, not unique motifs or validated semantic assignments. Pair templates are separate descriptors, not additional confirmed motifs.

All 203 active unique parent-child edges have whole-glyph scores; 9 lack a compound comparison. 191 edges have all three comparisons, with top-ten hits of 24 local (12.57%), 30 whole (15.71%), 41 compound (21.47%), and 43 equal-rank fusion (22.51%). Uniform ranking expectation is 17.36 (9.09%). Six of these 191 edges are top-ten in both compound and whole scores; 65 in either. Across all 203 edges, seven are top-ten in both (the additional edge, Earth→Mud, lacks a local score). This is descriptive on the existing corpus, not independent validation, a significance test, or a learned generalization result. The fusion ranks are exploratory; they are not confidence scores. The cross-check labels preserve the separate channels, and missing compound evidence is not represented as a verified negative.

## Method
Reuse v0.6 native SVG crops and approximate base skeleton segments, compact marks and enclosed regions; discard overlapping windows for the relational analysis. Detect dot-plus-boundary, surrounding sectors, approximate reflected curve pairs, nearby curved fragments belonging to different ink components, outward radial alignments, winding with changing radius, and closed three-vertex enclosure candidates. Fragmented-curve pairs are screened within the comparable-length/distance curve-pair gate. Motifs can overlap. Thresholds are exploratory; the spiral detector can miss actual spirals and the closed-triangle detector does not recognize open Manifest triangles. A focal surround is proximity/angular coverage, not a measured gravitational force. The underlying geometric grammar is not altered by failures of detectors.

Independently construct pair descriptors from nearby non-window elements, including their type, separation, centroid displacement, relative scale, relative orientation, chord ratio and turn. Compare type-matched pair descriptors using symmetric mean nearest-neighbor distance with an unmatched-type penalty; no one-to-one matching or claimed semantic provenance. Rank each glyph against the other 110. Whole scores are the orientation-preserving normalized symmetric nearest-centerline distances from v0.5. Local scores come from v0.6. Equal-rank fusion uses compound and whole rankings; when the query has no compound templates, whole-only ranking is used. Unavailable compound distances to other candidates are ranked last. Both-top-ten is a review heuristic, not a canonical verification threshold.

## Files
- compound_explorer.html: standalone comparison and overlay tool for 111 glyphs; parent rows show local, compound, whole and fused ranks, with nearest relational pair highlighted on selection.
- compound_motifs.json: candidate observations, members, coordinates and all relational templates.
- compound_parent_examples.json: one nearest type-matched pair per supported active parent edge (not proof of inheritance).
- compound_features.csv, compound_distances.csv, inheritance_crosscheck.csv, summary.json: numerical results.
- analyze_compounds.py, build_explorer.py: reproducible analysis (numpy, scipy, scikit-image, pillow, cairosvg).
- research_policy.json: creator-confirmed cross-check policy, separate from candidate thresholds.
- previous/: v0.6 inputs and unchanged baseline library.

Run `python analyze_compounds.py` then `python build_explorer.py` from this directory. Scripts use adjacent v0.6 directory if present, otherwise bundled previous/. HTML JS syntax checked, not full browser tested. No individual glyph review required per creator instruction.

## Next step
Semantic motif attribution: build a small explicit reference set of foundation-linked and derived compound motifs using confirmed grammar, separate generic resemblance from lineage, allow multiple plausible origins, and validate on held-out rune families. Only then estimate concentration-dependent weighting. No new glyphs, recipes, or numerical inheritance laws have been adopted.
