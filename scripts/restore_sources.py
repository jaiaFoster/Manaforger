#!/usr/bin/env python3
"""Reassemble split original source PDFs. No third-party dependencies."""
from pathlib import Path
import hashlib
ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "sources"
SHA256 = {
    "Class.pdf": "f519dee99d638ffea71b4435868a45dd554246dc745bc013d3951afb8037af8a",
    "forgings.pdf": "ef9166a6d4eeb4c3b95c3226e1b82bf48a75bc6bcb82104281915b01f0f09bff",
    "Calligraphic Runedex.pdf": "feddd3ea1e0d975eed8e2bd164834d42467e1159994247b0d5a8631d1b9738f7",
    "Rune Portraits.pdf": "a1dfd493dc4d2528603a0c729a62290f90e7f670de56a56c9511c214d6a55d90",
    "Translations.pdf": "75f025aa7b3fc3b628f767909d127500d426d83ce6f349d11a4d289c6c0e109d",
}
COUNTS = {"Class.pdf": 9, "forgings.pdf": 6}
for name, expected in SHA256.items():
    dest = SOURCES / name
    if dest.exists():
        data = dest.read_bytes()
    else:
        if name not in COUNTS:
            raise FileNotFoundError(dest)
        parts = [SOURCES / "parts" / f"{name}.part{i:02d}" for i in range(1, COUNTS[name]+1)]
        data = b"".join(p.read_bytes() for p in parts)
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise ValueError(f"SHA256 mismatch for {name}: {actual}")
    if not dest.exists():
        dest.write_bytes(data)
    print(f"Verified: {name} ({len(data)} bytes)")
