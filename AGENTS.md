# Agent operating instructions

Read `docs/KNOWLEDGE_BASE.md`, `docs/RESEARCH_HANDOFF.md`, and `docs/ASSET_MANIFEST.md` first. The repository is the shared base of operations for Manaforger. The creator is the authority on canon. Original alphabet + explicit creator corrections take precedence over legacy diagrams and model guesses. Do not treat all 111 entries as individually certified.

## Workstreams
- Library agent: source fidelity, identity, definitions, recipes, glyph assets and provenance.
- Parallel algorithm agent: independently critique the geometry representation, experimental generation, metrics and aesthetic design; work on a separate branch (`research/<short-topic>`). Do not change canon in algorithm commits.
- Ideation/creator: approve philosophical, semantic and graphical rules, and any new or revised rune.

## Rules
- Preserve stable R IDs and original source evidence. R0112 is a retired alias of Family (R0083). Never reuse an ID or overwrite source SVGs with generated candidates.
- Keep canonical, provisional, inferred, conflicting, unresolved and experimental data distinct. Use source document/page and review IDs. Original raw review text is authoritative over a summary.
- Conceptual binary recipes are distinct from same-zone unordered combinations and recursive forging operations. Global recipe commutativity and associativity are not established.
- Do not invent an entropy formula or treat foundation percentages as ink proportions. Modifier roles can outweigh raw concentration; roles are recipe-local, not universal rune classes.
- Do not optimize against a target glyph during generation. Use explicit splits and report baselines, failures, missing data, uncertainty, and both whole-glyph and compound metrics. Semantics and aesthetics need separate evaluation. No image or drawing may be silently substituted for original glyphs.
- Existing geometric recipe redesign and the combination atlas are deferred; branch portraits skipped. Focus on improving graphical generation of known runes before new ones.
- Use one intended font/style; original handwriting remains immutable evidence. Curved fragmented shapes express Entropy. Repetition is aesthetic, not a universal semantic rule.

## Parallel workflow
1. Reproduce v0.8 unchanged; record environment and metrics in a new research note.
2. Diagnose the representation and operator assumptions, not just parameter values. Propose alternative model families and a pre-registered evaluation plan.
3. Implement isolated experiments in a new version/branch; store candidates and benchmarks separately. PRs must list changed assumptions, corpus splits, baselines, failure examples, and any creator decisions needed.
4. Update `docs/RESEARCH_LOG.md` with date, commit, inputs, method, outputs, failures, and next action. No merging experimental glyphs into canon without explicit creator approval.
