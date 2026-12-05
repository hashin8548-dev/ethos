# Foundation v1 — producer handoff

**Dataset ID:** `english-foundation-v1`
**Producer / agent:** Orpheus corpus producer
**Prepared at (UTC):** 2026-12-04T15:57:43.179Z
**Manifest path:** `ethos/brain/foundation/v1/manifest.json`
**Status:** `candidate` — official validator says `ready_for_review`; not approved.

## Inventory

| Record | Count | Shards | Bytes |
|---|---:|---:|---:|
| Sources | 10 | 1 | 21,950 |
| Documents | 10 | 1 | 1,756,489 |
| Examples | 225 | 3 | 107,109 |
| Normalized text | — | — | 1,710,575 |

## Split distribution

- Sources: train 8, validation 1, test 1.
- Examples: train 168, validation 33, test 24.
- Genre mix: prose 7, drama 1, essay 1, poetry 1.
- Ten sources is a small pilot; validation and test each contain one source. Do not use test data for training, tokenizer fitting, curriculum selection or model selection. This split is too small to support robust generalization claims.

## Official validator result

GitHub Actions [run #34](https://github.com/hashin8548-dev/ethos/actions/runs/47380727239), commit `74d2c2377503ec521164f20de98ecce2d3a3b3a0`, ran validator `0.1.0` with the seven Draft 2020-12 schemas:

- Result: `ready_for_review`
- Errors: 0
- Warnings: 270
- All schema, shard integrity, references, content hashes, source-disjoint split, UTF-8 byte-range, duplicate-report and canonical inventory checks passed.
- Warnings correspond to pending review decisions, absent exports and the external runtime test-isolation limitation.
- No trusted-reviewer allowlist was supplied. Rights and content reviews remain pending.
- The validator generated `reports/readiness.json` in the CI working tree and printed it in the workflow log. It is not committed because it is timestamped per run; rerun the official command to regenerate the current report.

## Provenance and integrity

**New source discrepancy:** the official Project Gutenberg mirror index lists eBook #11 at `https://gutenberg.pglaf.org/1/11/11-0.txt` as 151,191 bytes; the retained third-party mirror `src_pg_000011` is 174,311 bytes. Exact byte equivalence is therefore disproved for this source. Reconcile the edition/version and text before approval. The raw SHA-256 in this corpus remains the hash of the third-party mirror only. Details and URLs: [source-audit.md](source-audit.md).

- [x] Source records include immutable mirror locators and retrieval timestamps.
- [x] Exact captured mirror bytes are retained and SHA-256 hashed before normalization.
- [ ] Captured mirrors compared byte-for-byte with official Project Gutenberg downloads.
- [ ] Philippine territorial rights, author death dates, original publication/edition provenance and redistribution status independently reviewed.
- [x] Candidate rights evidence linked; all rights statuses remain `review_required`.
- [x] Human-authored Project Gutenberg texts only; no LLM-generated or rewritten training text was intentionally included.
- [x] Public literary/expressive English; no specialist curriculum or private data intentionally included.
- [x] JSONL generated as compact UTF-8, no BOM, LF-terminated; producer-side parse checks performed.
- [x] IDs and references are unique/resolvable; source/document links and split inheritance checked.
- [x] Document hashes, example slice hashes, raw mirror hashes and shard hashes recomputed.
- [x] Source-disjoint split assignments recomputed using the manifest salt and cutoffs.
- [x] Example spans are ordered, non-overlapping, paragraph/stanza-aligned and cover each document.
- [x] Exact duplicate screening found zero duplicate pairs.
- [x] Five-word-shingle SimHash screen performed; 0 candidates at >= 0.90 require independent disposition.
- [x] Test split has not been used for training or model selection; no training occurred.
- [x] `reports/duplicates.jsonl` and `reports/exclusions.jsonl` are present.
- [x] Official validator executed; result is `ready_for_review` with zero validation errors.
- [ ] Independent rights, scope, document, duplicate, example and manifest approvals complete.
- [ ] Nonempty training exports generated (withheld pending approval).

## Known limitations / unresolved items

- Additional official-source audit found #16 (288,760 candidate bytes vs 262,846 official) and #46 (162,383 vs 181,890) are not byte-identical to current official PGLAF mirror files. The #46 candidate also omits the standard PG preamble.
- The candidate source record src_pg_000289 is misattributed: its retained raw header identifies Project Gutenberg eBook #27805, while the record labels it #289. An independent reviewer must decide the authoritative identifier/source and require full dependent-record regeneration if re-keying. The mismatch propagates to one normalized document (doc_pg_000289_001) and 42 train examples; all 42 example reviews remain pending.
- Current catalogue metadata differs from retained headers for #16, #35, #43, #844, #1065, #1952 and #2945. These date/release discrepancies are audit leads, not proof of body-text differences.
- No source-level rights, scope, document, duplicate, example or manifest approval is granted by these findings. All approval fields stay pending. See [source-audit.md](source-audit.md) for source URLs, sizes, exact distinctions and the sources not yet byte-compared.

- Source bytes came from pinned third-party GitHub mirrors; they have not been byte-compared with official Project Gutenberg downloads.
- The A Christmas Carol mirror omits the standard start/license preamble and needs source-chain/edition investigation.
- All independent rights and quality reviews remain pending; no trusted reviewer identities were asserted.
- The 10-source split is small (8 train, 1 validation, 1 test); it is not statistically robust.
- The new curriculum profile proposal `advanced-english-semantics-v1` is defined in [ADVANCED_ENGLISH_CURRICULUM.md](../../../../../spec/brain/v1/ADVANCED_ENGLISH_CURRICULUM.md). This candidate was assembled under the earlier broad literary/expressive scope and has not been assessed against the new profile. Its `ready_for_review` validator result is structural/integrity validation, not evidence of advanced-English curriculum coverage or scope approval. Keep scope approvals pending; do not retrofit ad hoc curriculum tags into the v1 JSONL schema. A train-only inventory is in [curriculum-screen.train-only.md](curriculum-screen.train-only.md); it is a coarse genre count, not passage-level scope approval. It shows narrative-heavy content and an unresolved 58,703-word source-ID issue; excluding that record leaves 167,105 units but still a single essay collection as the main concept-rich source. A lexical-cue prescreen in the same report queued 101/1,692 eligible paragraphs (5.97%; 28,648 word units) for human review, with known dialogue/narrative false positives; it is not semantic coverage. One Emerson essay collection contributes 76.54% of those candidate words.
- The official validator reported zero errors and 270 warnings; this does not establish legal rights or human content approval.
- No exports, training or model-state changes occurred.

## Train-only passage-review locator matrix

A separate [v2 passage-review protocol](passage-review.train-only.md) and [CSV locator matrix](passage-review.train-only.csv) are available for advanced-English passage review. The matrix contains 152 high-cue retrieval rows and 64 deterministic low-cue controls (eight from each of the eight train sources). It uses only source/document shard rows 1 and 4–10 and verifies train split inheritance. Validation row 2 and sealed-test row 3 were not fetched.

This is not a reconstruction of the earlier 101-candidate queue: that report retained aggregate counts but no exact paragraph locator list or complete regex lexicon. The v2 queue is separately defined. Each row points to a document content hash and paragraph ordinal; no paragraph text is duplicated in the CSV and all human decision fields remain pending/blank. This matrix does not approve source rights, curriculum scope, passage fidelity, examples or the manifest. The #289/#27805 source identity defect remains blocking.

## Requested reviewer action

1. Verify each retained mirror copy against the corresponding official Project Gutenberg download and record any byte/version differences.
2. Review Philippine territorial copyright status, author death dates, edition provenance, and redistribution rights for each work.
3. Independently assess language scope and extraction fidelity; review exact and near-duplicate evidence.
4. Complete rights, document, scope, duplicate and example reviews using the maintainer-controlled reviewer allowlist.
5. Independently approve or reject the manifest only after all record-level gates are resolved.

Do not set record or manifest approval fields on behalf of a reviewer. Dataset approval and runtime importer/trainer approval are separate gates. No exports or training are authorized by this handoff.
