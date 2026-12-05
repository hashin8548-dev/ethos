# External brain foundation format — v1

This specification defines the **English-language foundation corpus** stored in the external brain. It is not a pretrained model, a weight bundle, a RAG index, or a corpus committed to this repository.

The specification is versioned in this repository at `spec/brain/v1/`. Runtime data belongs outside the source checkout, under:

```text
ethos.brain/
  manifest.md                    # existing human-readable brain manifest; preserve it
  foundation/
    v1/
      manifest.json
      sources/
        00000.jsonl
        raw/                     # optional retained original artifacts
      documents/
        00000.jsonl
      examples/
        train/00000.jsonl
        validation/00000.jsonl
        test/00000.jsonl
      reports/
        readiness.json
        duplicates.jsonl
        exclusions.jsonl
        READY_FOR_REVIEW.md
      exports/
        byte-v1/
          train.txt
          validation.txt
          test.txt
          train.index.jsonl
          validation.index.jsonl
          test.index.jsonl
```

Do not move, overwrite, or reinterpret existing checkpoint, optimizer, model, experience, or neural-memory files as foundation data. `foundation/v1/` is additive and independently versioned.

## 1. Purpose and scope

The foundation teaches **advanced, concept-rich English**: orthography, vocabulary, morphology, syntax, grammar, semantics, discourse, composition and ordinary language use, with deliberate exposure to precise definitions, semantic distinctions, conceptual relations, explanatory prose and natural argument. It is intended to strengthen the linguistic and semantic substrate from which later learning may develop reasoning; it is not itself a reasoning algorithm or a broad subject-knowledge curriculum.

The content-selection profile is specified in [ADVANCED_ENGLISH_CURRICULUM.md](ADVANCED_ENGLISH_CURRICULUM.md). It is a curriculum-policy layer, not a change to the v1 JSONL wire format. Curators must prioritize natural human-authored material that explains, defines, contrasts, classifies, relates, qualifies, argues and revises ideas while retaining varied narrative, dialogue, correspondence, descriptive and figurative language. A generic collection of literary paragraphs is not sufficient merely because it is fluent or canonical.

Use original human-authored English material with clear provenance and reviewable rights. Do not deliberately construct a broad subject-matter curriculum in programming, science, medicine, politics, history, geography, law, or other specialist domains. This is a **corpus-purpose rule, not a keyword filter**: ordinary language material may mention these subjects. Assess the dominant purpose, instructional depth and actual contribution of each work, not isolated words. Specialist texts on language, semantics, rhetoric or argument may be considered when their primary contribution is advanced English discourse and their share remains proportionate.

For v1, do not include text generated, rewritten, distilled, or supplied as synthetic training output by another general-purpose LLM. Do not include pretrained model weights, tokenizer vocabularies learned from an external model, embeddings, or hosted-generation artifacts. Do not include private/personal data.

## 2. Canonical records

There are three record types, each stored as UTF-8 JSON Lines (JSONL):

- **Source**: one provenance and rights record for an originating work, archive item, or coherent source bundle. It includes an `original_artifact` retention record: when the original bytes are retained, store the relative path under `sources/raw/`, media type, and exact byte count; otherwise set the retention fields to null while preserving the original SHA-256 and source locator.
- **Document**: one complete normalized text unit derived from a source. Preserve the whole document; do not silently truncate it.
- **Example**: a training-eligible span in a document. It references the document by ID and uses half-open UTF-8 byte offsets rather than copying the text a second time. A whole document is represented by `start_byte: 0` and `end_byte: UTF8 byte length`.

Schemas are in `schemas/`, including the duplicate-pair and exclusion-report formats. Shape examples are in `fixtures/`; fixture hashes and split assignments are illustrative, not importable production evidence.

### JSONL wire format

- UTF-8, no byte-order mark (BOM), LF line endings, and a final LF.
- Exactly one JSON object per physical line. Serialize compactly; embedded newlines inside strings must be JSON-escaped.
- Reject blank lines, malformed JSON, duplicate object keys, invalid UTF-8, and unknown schema versions.
- IDs are stable opaque identifiers, unique within their record type, and never recycled.
- Keep complete source/document/example records separate. Do not put binary assets or model state into JSONL.
- Preserve paragraph, heading, punctuation, and dialogue boundaries. Normalized document text is Unicode NFC with LF line endings. Record every material transformation; never silently paraphrase or modernize source wording.

## 3. Provenance, rights, and review gates

A source is not eligible merely because it has a URL or a license string. The source record must identify its origin, retrieval time, original-byte SHA-256, license basis, and rights review.

Allowed rights states are `review_required`, `approved`, and `rejected`. Unknown or ambiguous rights remain `review_required`; they must never be auto-approved. Only a designated project maintainer/reviewer may mark rights approved. The producer that gathers material must not approve its own work. The `reviewer_id`, `reviewed_at`, and non-empty evidence fields are mandatory for an approval. An `approved` source may not use the `UNKNOWN` license identifier. The importer must resolve reviewer IDs against a configured trusted-reviewer allowlist; a string in a record is not proof of authority.

Document review and scope review are separate from rights review. A document is importable only when:
1. its source rights review is approved;
2. the document review is approved;
3. the scope decision is `in_scope`;
4. exact/near-duplicate review has independently marked the document `unique`;
5. every example selected from it is approved; and
6. the source has a valid deterministic split assignment.

A producer should normally emit candidate records and a `READY_FOR_REVIEW.md` handoff, not self-approve records.

## 4. Deterministic, source-disjoint splits

Split assignment happens **before** examples are generated and at source level. All documents and examples descended from the same source inherit that source's split. Never split paragraphs, chunks, or examples independently.

The manifest defines a fixed salt and basis-point cutoffs. For each source:

1. Compute SHA-256 over UTF-8 bytes of `salt + NUL + source_id`.
2. Interpret the first eight digest bytes as an unsigned big-endian 64-bit integer.
3. Compute `bucket = integer mod 10000`.
4. Assign `train` when `bucket < train_end_exclusive`; otherwise `validation` when `bucket < validation_end_exclusive`; otherwise `test`.

The default cutoffs are 9000 and 9500 (90/5/5). They are defaults, not immutable requirements. The two cutoffs must satisfy `0 < train_end_exclusive < validation_end_exclusive < 10000`. Persist the exact salt and cutoffs in the manifest; never change them after the dataset has been approved. If the source inventory is too small or imbalanced for a useful split, stop and report it instead of manually moving individual documents across splits.

Deduplicate before final split approval. Exact duplicates are identified by normalized-content SHA-256. Near duplicates must be reported and resolved so substantially equivalent text cannot leak across splits. Keep one canonical copy or keep an entire duplicate cluster in one split. Record pair decisions in `reports/duplicates.jsonl` using `schemas/duplicate-report.schema.json`; record removed candidates in `reports/exclusions.jsonl` using `schemas/exclusion-report.schema.json`. Empty report files are valid zero-row JSONL; canonical source/document/example shards must not be empty.

The test split is sealed: it is never used for gradient updates, tokenizer fitting, curriculum selection, model selection, or hyperparameter tuning. Validation may guide model selection but is not training data. Report test metrics only after decisions are frozen.

## 5. Hashing and shard integrity

Use SHA-256 everywhere in this foundation contract:

- `source.original_sha256`: exact bytes of the retrieved original source artifact.
- `document.content_sha256`: exact UTF-8 bytes of the normalized `content` string, without adding a newline.
- `example.text_sha256`: exact UTF-8 bytes of the referenced document slice `content.encode("utf-8")[start_byte:end_byte]`.
- Each shard `sha256`: exact bytes of the complete JSONL file on disk, including LF terminators.
- Each shard `byte_count`: exact file size in bytes.

FNV hashes from older event/run records are not substitutes for these SHA-256 checks. Recompute all hashes during validation; never trust a manifest's claimed value without checking the bytes.

## 6. Dataset layout and export

The canonical records live under `foundation/v1/`; export files are derived and may be regenerated.

The manifest lists every source, document, and example shard with its relative path, record count, byte count, SHA-256, and (for example shards) split. Paths must remain inside `foundation/v1/`; reject absolute paths, parent traversal, symlinks, and unlisted files presented as canonical shards.

The `exports/byte-v1/` files are deterministic UTF-8 streams for the current byte-level model interface. Build each split independently by selecting approved examples for that split, ordering by `source_id`, `document_id`, then `sequence_index`, extracting the referenced byte slices, and inserting exactly two LF bytes between consecutive examples. Do not trim, paraphrase, normalize a second time, or merge splits. Write one sidecar index JSONL row per exported example with its IDs, split, exported start/end byte offsets, original document offsets, and content hash. The export SHA-256 and byte count belong in the readiness report.

These exports do **not** imply that the existing `train --corpus` command can safely consume all three splits. The importer/trainer must accept explicit train, validation, and test inputs, and must not perform a second random holdout split. Until that adapter exists and is tested, do not start foundation training from these exports.

## 7. Required validator behavior

A validator/importer implementing this contract must fail closed and produce a machine-readable `reports/readiness.json` with `result` = `blocked`, `ready_for_review`, or `approved`, plus counts, errors, warnings, and the exact validator version.

It must check, at minimum:

1. JSON Schema validation for the manifest and every JSONL record.
2. UTF-8/BOM/LF/final-newline rules and strict JSON parsing (including duplicate-key rejection).
3. Unique IDs, valid source/document/example references, and no unreferenced or missing canonical shards.
4. Every declared record count, byte count, and SHA-256 against the actual file.
5. Source original hashes when source artifacts are retained; retained-artifact path containment (relative to the foundation root, under `sources/raw/`), media type, exact byte count, and source SHA-256 checks; normalized document hashes; UTF-8 byte boundaries and example-slice hashes. A non-retained original must be reported as a provenance-verification limitation.
6. The deterministic source split calculation and exact split inheritance from source to document to example.
7. Rights, document, scope, duplicate, and example review gates; a `candidate` record is never training-eligible.
8. Duplicate/near-duplicate leakage across splits; duplicate reports and exclusions are reconciled.
9. English-language and foundation-scope checks, with human review for ambiguous or specialist-dominant material.
10. Export reproducibility: regenerating each split produces byte-identical export and index files.
11. Source/example split integrity and explicit reporting of the test-isolation boundary. A dataset-only validator can verify partition construction but cannot prove how a future trainer consumed it; runtime train-only gradient updates and test isolation must be enforced and recorded by the trainer.
12. Reviewer identity against a configured trusted-reviewer allowlist; arbitrary producer-supplied reviewer IDs do not confer approval.

Schema validity alone is not approval. An approved manifest requires independent maintainer approval after all checks pass. The validator must never convert missing evidence or an unknown license into approval.

### Run the validator and tests

The reference validator is `tools/validate_foundation.py` (Python 3.10+). Its JSON Schema implementation is pinned in `tools/requirements.txt` and checks Draft 2020-12 schemas with format assertion enabled.

```sh
python -m pip install -r tools/requirements.txt
python -m unittest discover -s tools -p "test_*.py" -v
python tools/validate_foundation.py /path/to/ethos.brain/foundation/v1 \
  --trusted-reviewers-file /path/to/ethos.brain/trusted-reviewers.json \
  --write-exports
```

The trusted reviewer allowlist is maintainer-controlled and must be stored **outside** `foundation/v1/`, not produced by the dataset agent. Example:

```json
{
  "schema_version": 1,
  "reviewers": [
    {
      "reviewer_id": "maintainer-id",
      "roles": ["rights", "document", "scope", "duplicate", "example", "manifest"]
    }
  ]
}
```

Roles are independently assigned from: `rights`, `document`, `scope`, `duplicate`, `example`, and `manifest`. An approved field containing an unknown or unauthorized reviewer ID is an error, not approval. `--write-exports` only emits spans whose source, document, scope, duplicate, and example approvals all pass. The validator writes `reports/readiness.json` atomically and never changes model/optimizer/checkpoint/neural-memory state.

The readiness result `approved` means the corpus records passed the dataset review gates. It does not certify runtime test isolation, importer atomicity, or training behavior. The report includes an explicit runtime-isolation warning because those properties require trainer-side enforcement and training-run evidence.

## 8. Import contract

The future Ethos importer should accept one approved `foundation/v1/manifest.json`, validate the complete dataset before mutating model state, and then expose the three splits as separate streams. Import must be atomic with respect to the model: a failed validation leaves checkpoints, optimizer state, neural memory, and training progress unchanged.

Training may read only `train`; evaluation uses `validation` and `test` under their separate rules. Persist the manifest SHA-256, shard hashes, foundation ID, importer version, split policy, and training configuration in the training-run provenance. Do not import corpus records into the learned neural-memory store as if they were experiences.

The detailed runtime requirements are specified in [`RUST_IMPORTER_CONTRACT.md`](RUST_IMPORTER_CONTRACT.md). It defines complete trusted-review admission, immutable staged snapshots, atomic publication, split-specific trainer interfaces, validation/test lifecycle, provenance, and required state-preservation/isolation tests.

## 9. Implementation status

This directory establishes the **v1 data contract, reference validator/exporter, and runtime importer contract**. The validator checks schemas, source-level splits, cross-record references, byte ranges, hashes, reviewer allowlists, exact duplicate leakage, duplicate/exclusion reports, and deterministic exports. The Rust atomic importer and explicit three-split training/evaluation adapter remain unimplemented; the importer contract is a design/acceptance target, not an implementation claim. Dataset approval alone does not authorize training; do not claim that training has occurred until the importer and trainer gates pass.
