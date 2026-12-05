# Ethos English foundation v1 — candidate corpus

Candidate-only dataset staged in the repository-local path explicitly requested by the maintainer. Normative record formats remain defined in `spec/brain/v1/`; the reference validator uses this directory as its dataset root.

Inventory: 10 sources, 10 documents, 225 paragraph/stanza-aligned examples, 1,710,575 normalized UTF-8 bytes.
Source splits: train 8, validation 1, test 1; example splits: train 168, validation 33, test 24.

## Curriculum alignment

This candidate was assembled under the earlier broad literary/expressive English scope. The project now has a more demanding proposal, [advanced-english-semantics-v1](../../../../spec/brain/v1/ADVANCED_ENGLISH_CURRICULUM.md), emphasizing definitions, distinctions, conceptual relations, compositional meaning, explanation, argument and discourse coherence while retaining natural narrative and dialogue.

A preliminary **train-only genre inventory** is now recorded in [curriculum-screen.train-only.md](reports/curriculum-screen.train-only.md). It covers only the eight documents assigned to train and finds a narrative-heavy source mix: approximately 64.43% narrative prose, 9.18% drama/dialogue, 0.48% poetry and 25.91% one essay collection by whitespace-delimited word units. These are genre proxies, not a passage-level classification against the profile's discourse modes. The report flags a substantial unresolved source-identity issue affecting 58,703 of the counted train word units. This is not a completed curriculum audit or scope approval.

## Passage-level review locator matrix

A separate [train-only passage-review locator matrix](reports/passage-review.train-only.md) provides 152 explicitly defined v2 high-cue retrieval rows plus 64 deterministic, source-stratified low-cue controls. The CSV pins each row to a document SHA-256 and paragraph ordinal without duplicating passage text. This v2 set is distinct from, and does not reproduce or replace, the earlier aggregate-only 101-item screen. Human review fields remain blank; no source, scope or manifest approval is implied. A sensitivity calculation excluding the disputed #289/#27805 record leaves 167,105 units: 51.93% narrative prose, 12.41% drama/dialogue, 0.64% poetry and 35.02% one essay collection. This is arithmetic over the preliminary inventory, not an independently measured replacement corpus; the essay contribution is still concentrated in one historical source. A separate [lexical-cue train-only prescreen](reports/curriculum-screen.train-only.md) now provides a deterministic candidate-paragraph queue and manual spot-check observations: 101 of 1,692 eligible paragraphs were queued (5.97%), comprising 28,648 word units (12.69% of train). This is only a review-prioritization heuristic with known false positives, not passage-level curriculum coverage; 76.54% of its candidate word units come from the Emerson essay collection.

The validator's `ready_for_review` result checks data structure and integrity; it does not establish curriculum fit or independently approve scope. Keep all scope approvals pending. Do not retrofit curriculum labels, generate new examples, export, fit the tokenizer, import or train until the profile and source selection have been reviewed. The v1 JSONL schema has no curriculum-profile field; do not add ad hoc properties to the manifest or records.

## Latest pre-review-packet CI revalidation

The latest documentation/profile revision was revalidated in GitHub Actions [run #64](https://github.com/hashin8548-dev/ethos/actions/runs/47478710003) on commit `70d711f0f3fe039c14f3e4bbc1776bfa42488adc`:

- 26 Python tests passed and the one-Rust-source boundary guard passed.
- Candidate validator returned `ready_for_review`, 10 sources / 10 documents / 225 examples, zero errors, 270 warnings, and an empty export-artifact list.
- The workflow explicitly skipped Rust compilation/tests because canonical root `ethos.rs` is still absent from the remote repository.

This is candidate structure/integrity validation only. It does not approve advanced-English scope, rights, source fidelity or trainer split isolation.

## Official validation

The reference validator ran in GitHub Actions [run #34](https://github.com/hashin8548-dev/ethos/actions/runs/47380727239) on commit `74d2c2377503ec521164f20de98ecce2d3a3b3a0`.

- Result: `ready_for_review`
- Errors: 0
- Warnings: 270 (independent review gates, missing exports, and external test-isolation limitation)
- Schema, shard hashes/counts, record references, source-disjoint splits, document/example hashes, UTF-8 byte boundaries, duplicate reports and canonical shard inventory all passed.
- No trusted-reviewer allowlist was supplied; none of the pending reviews was approved.
- The official validator generated `reports/readiness.json` inside the CI working tree and printed it in the run logs. The timestamped report is not committed; rerun the validator to regenerate it for the current corpus revision.

## Provenance and review status

**The source audit has identified additional provenance blockers.** Beyond the #11 discrepancy below, retained #16 and #46 raw files also differ in size from current official PGLAF mirror listings (#16: 288,760 vs 262,846 bytes; #46: 162,383 vs 181,890 bytes). The retained #289 raw file identifies itself as eBook #27805, not #289. Catalogue metadata for #16, #35, #43, #844, #1065, #1952 and #2945 also needs version/source reconciliation. These findings do not by themselves prove literary-body text differences. See [source-audit.md](reports/source-audit.md) for exact evidence and limits. All ten rights records and all content/manifest approvals remain pending; do not generate exports or train.

**A concrete official-mirror mismatch has been found for eBook #11.** The official Project Gutenberg-hosted mirror index lists `/1/11/11-0.txt` at 151,191 bytes, while this corpus retains 174,311 bytes from a third-party GitHub mirror. These cannot be byte-identical; the official mirror file begins with a different header. The retained SHA-256 identifies only the third-party mirror artifact. This source requires human reconciliation of edition/version and exact text before approval. See [source-audit.md](reports/source-audit.md).

The retained raw artifacts are exact UTF-8 files from pinned third-party GitHub mirrors of Project Gutenberg works. Hashes identify those captured mirror bytes; they have not been byte-verified against official Project Gutenberg downloads. All ten rights reviews remain `review_required`. Independent Philippine territorial copyright, author-term, edition, source-chain and redistribution review remains pending. The A Christmas Carol mirror omits the usual Project Gutenberg start/license preamble and requires particular attention.

The 10-source pilot has only one validation source and one test source; it is not statistically robust. Keep the test split sealed from training, tokenizer fitting, curriculum/model selection and hyperparameter selection.

No training exports are present or were generated. Candidate review is not approval and does not authorize training. No model weights, optimizer/checkpoint, tokenizer, neural memory or experience state was touched.

Run from the repository root:

```sh
python -m pip install -r tools/requirements.txt
python tools/validate_foundation.py ethos/brain/foundation/v1
```
