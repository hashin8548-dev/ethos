# Producer-side staging checks

Producer-side checks recomputed raw mirror SHA-256 and byte counts, extraction boundaries, normalized document hashes, NFC/LF/BOM constraints, unique IDs, references, source split derivation, example split inheritance, UTF-8 byte offsets, contiguous span coverage, example slice hashes, and shard byte counts/hashes.

Exact normalized-document SHA-256 matches: 0. Five-word-shingle 64-bit SimHash candidates at >= 0.90: 0.

**Not run:** official `tools/validate_foundation.py`, pinned JSON Schema validation, trusted-reviewer allowlist checks, and independent human review.

This is not an official readiness result. `reports/readiness.json` is intentionally not hand-authored.
