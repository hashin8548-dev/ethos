# Producer-side staging checks and official validator result

Producer-side checks recomputed raw mirror SHA-256 and byte counts, extraction boundaries, normalized document hashes, NFC/LF/BOM constraints, unique IDs, references, source split derivation, example split inheritance, UTF-8 byte offsets, contiguous span coverage, example slice hashes, and shard byte counts/hashes.

Exact normalized-document SHA-256 matches: 0. Five-word-shingle 64-bit SimHash candidates at >= 0.90: 0.

## Official validator

The reference validator `0.1.0` and all seven Draft 2020-12 schemas ran in GitHub Actions [run #34](https://github.com/hashin8548-dev/ethos/actions/runs/47380727239), commit `74d2c2377503ec521164f20de98ecce2d3a3b3a0`.

- Result: `ready_for_review`
- Sources / documents / examples: 10 / 10 / 225
- Validation errors: 0
- Warnings: 270
- All schema, canonical shard integrity/inventory, record-reference, normalization, hash, split, UTF-8-boundary and duplicate-report checks passed.
- The warnings are unresolved independent rights/document/scope/duplicate/example/manifest reviews, absent training exports, and the validator's explicit limitation that dataset files cannot establish future trainer test isolation.
- No maintainer-controlled trusted-reviewer allowlist was supplied. All review gates remain pending.
- The validator wrote `reports/readiness.json` in the ephemeral CI checkout and printed the generated JSON in the workflow log. The timestamped report is not committed; rerun the command to regenerate it against the current candidate tree.

The CI command intentionally omitted `--write-exports`. No exports were produced. This is a candidate validation result, not a dataset approval or training authorization.

## Still not verified

- Byte-for-byte equality between third-party mirror originals and official Project Gutenberg downloads.
- Philippine territorial rights and edition/author-term status for each work.
- Independent human rights, scope, document, duplicate, example and manifest approval.
- Trainer-side train-only gradient updates and sealed-test enforcement.
