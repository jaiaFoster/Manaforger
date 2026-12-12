# Manaforger

A recursive symbolic language and fantasy spellcasting system, evolving from a custom D&D class into an algorithmic system for representing, interpreting and generating concepts and their glyphs.

**Research baseline: v0.8 transformation prototype (2026-12-11).** The conceptual/operational library is substantially reconstructed. The first procedural glyph generator is experimental and its visual quality is subpar. This repository is the shared base of operations for parallel agents.

## Start here

- [AGENTS.md](AGENTS.md) — working rules and parallel-agent onboarding.
- [Knowledge base](docs/KNOWLEDGE_BASE.md) — creator decisions, semantic/operational/geometric grammar, source authority, open questions.
- [Research handoff](docs/RESEARCH_HANDOFF.md) — independent review assignment, failed baselines, proposed architectural alternatives.
- [Research log](docs/RESEARCH_LOG.md) — milestones and experimental history.
- [Import status](docs/IMPORT_STATUS.md) and [asset manifest](docs/ASSET_MANIFEST.md) — what is in GitHub vs the full archive.
- [Reviewed registry](library/Manaforger-v0.4-reviewed/runes.json) and [recipes](library/Manaforger-v0.4-reviewed/compositions.json).
- [Original vector glyphs](research/Manaforger-v0.8-engine/inputs/svg), [experimental outputs](research/Manaforger-v0.8-engine/generated), [benchmarks](research/Manaforger-v0.8-engine/benchmark_summary.json).
- [Creator reviews](reviews).

## Reproduce the baseline

Clone this repository and run:
```bash
python scripts/restore_sources.py
cd research/Manaforger-v0.8-engine
python -m venv .venv
# activate virtual environment
pip install -r requirements.txt
python engine.py Life Revoke --output candidate.svg
python engine.py --benchmark
python build_gallery.py
```

Python 3.10+, system Cairo for CairoSVG. The source restoration step is not required for the v0.8 generator itself. It reconstructs two large split PDFs and verifies all five originals. Generated output is experimental; never overwrite source SVGs. The original review data, stable rune identities and recipe history are the source of truth.

Reconstruct first. Formalize second. Expand third.
