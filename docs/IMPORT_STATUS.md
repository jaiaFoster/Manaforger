# GitHub import status

The GitHub repository directly contains the complete v0.8 generator inputs (JSON-equivalent compact serialization), reviewed rune registry and recipes, 111 original native SVGs, 104 experimental SVGs, generator and gallery-builder Python code, numerical benchmarks, creator reviews, project instructions and research notes. All 283 staged core files were verified against expected Git blob hashes; two additional files are the initial README and canonical registry alias.

All five original PDFs are preserved. Three are committed as ordinary PDFs. Class.pdf and forgings.pdf are committed as byte-exact binary parts because the upload connector rejects large single binary payloads. Run `python scripts/restore_sources.py` after cloning to reconstruct them and verify SHA-256 checksums. Every part was matched against the original local Git blob hash.

The previous release directories are partially imported as directly browsable source code and tables. Some larger historical geometry datasets, evidence crops, HTML explorers, and prior release ZIPs reside in the separate complete workspace archive provided in the handoff. See the asset manifest. The v0.8 experiment itself has all required direct inputs and can be run without retrieving older releases. Source extraction and older v0.5–v0.7 pipelines require the corresponding archived layouts/assets.

No canonical glyph or recipe was changed in this import. Historical JSON formatting in some engine inputs was compacted without changing values. Source file IDs and human review notes remain intact.
