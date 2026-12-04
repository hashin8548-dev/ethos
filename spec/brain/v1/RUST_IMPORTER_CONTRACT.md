# Rust Foundation Importer and Split-Isolated Trainer Contract

**Contract:** Ethos English foundation v1  
**Status:** implementation contract; Rust integration not yet present  
**Applies to:** the one-file Rust model implementation and its external brain  
**Authority:** this document adds runtime requirements to the data format in [README.md](README.md). It does not replace the schemas or validator.

## 1. Purpose and non-goals

The runtime importer converts one independently approved `foundation/v1/` corpus into an immutable, verified dataset snapshot that the trainer can consume through separate train, validation, and sealed-test interfaces.

The importer is data infrastructure. It does not:
- train, initialize, resize, or otherwise mutate model parameters;
- mutate optimizer state, RNG/training progress, checkpoints, tokenizer state, or neural memory;
- turn source/document records into neural-memory or experience records;
- approve a source, document, example, rights decision, or manifest;
- generate, rewrite, paraphrase, or synthesize corpus text;
- choose model architecture, hyperparameters, or a curriculum.

The implementation must remain inside the existing single first-party Rust source file. Inline modules are permitted. Do not add a second first-party Rust source file.

## 2. Admission is a complete conjunction of gates

A foundation is importable only when all of the following are true:

1. The manifest schema version is supported and `manifest.status == "approved"`.
2. `manifest.approval.status == "approved"`, and its reviewer identity is authorized for the `manifest` role by a maintainer-controlled allowlist stored outside the corpus.
3. Every source has approved rights, a trusted reviewer authorized for `rights`, non-empty evidence, and a license identifier other than `UNKNOWN`.
4. Every document has approved document review, an independently trusted `document` reviewer, `scope_review.status == "in_scope"` with a trusted `scope` reviewer, and `duplicate_review.status == "unique"` with a trusted `duplicate` reviewer.
5. Every selected example has `quality_review.status == "approved"` and a trusted reviewer authorized for `example`.
6. Every record, shard, reference, count, byte range, digest, split and duplicate disposition passes the v1 contract.
7. There are no validation errors, unresolved review gates, rejected records included in canonical training data, or source-disjoint split violations.

A string reviewer ID inside the corpus is never proof of authority. The allowlist is an independent trust root. The readiness report is useful audit evidence, but it is not itself an authorization token; the runtime must verify the underlying records and the configured allowlist rather than trusting a producer-supplied `result: "approved"`.

Candidate and `ready_for_review` datasets are never importable for training. Rejected manifests are never importable. Missing or inaccessible trust configuration fails closed.

## 3. Full preflight before model-state access

Import is a two-phase operation. The first phase must complete before any code path obtains mutable access to model or training state.

### Phase A — verify and stage

1. Resolve the external brain root and the exact `foundation/v1/` root. Read the manifest as bytes and compute its SHA-256.
2. Strictly parse the manifest and validate every field against the supported v1 contract. Reject unsupported schema versions, unknown required semantics, duplicate JSON object keys, non-finite numbers, malformed UTF-8, a BOM, CR line endings, missing final LF, blank JSONL records, and malformed JSON.
3. Validate every declared path before opening it. Paths must be relative, canonical, traversal-free, contained by the foundation root, and free of symlinks or platform-equivalent reparse points. Use directory-handle-relative, no-follow file opens (or an equivalent platform-safe primitive) so a path cannot be swapped to a symlink between validation and opening. If the platform cannot provide a safe containment guarantee, fail closed. Reject unlisted canonical shards and missing declared shards.
4. Resolve the trusted reviewer allowlist outside the dataset root. Validate its structure and role assignments. Never accept a reviewer allowlist supplied from inside the corpus itself.
5. Create a fresh staging directory in the external brain on the same filesystem as its final immutable-snapshot destination. The staging path must be unique and must not overwrite an existing corpus, model, checkpoint, optimizer, tokenizer, neural-memory, or experience file.
6. Copy the manifest, reviewer allowlist snapshot, every declared canonical source/document/example shard, duplicate/exclusion reports, and any retained original artifacts into staging while hashing the copied bytes. Compare every copied byte count and SHA-256 with its declaration. Validate from the staged copy, not from the mutable producer directory, to close the preflight/use time-of-check-to-time-of-use gap.
7. Parse and validate all staged records. Enforce unique IDs, referential integrity, record counts, normalized document hashes, source original-artifact hashes where retained, example slice hashes and UTF-8 boundaries, source split derivation, split inheritance, review authority, and exact-duplicate canonical dispositions. Reconcile duplicate and exclusion reports. Stream large JSONL shards and documents; do not load the entire corpus or duplicate full document text for each example into memory. Use checked arithmetic for all declared counts, offsets, and byte totals. Apply explicit configurable limits for manifest size, shard count, shard size, record size, and total staged bytes; exceeding a limit must fail with a precise diagnostic rather than truncate.
8. Check directory inventory and every path again against the staged snapshot. The staged snapshot must be self-contained; later training must not fall back to reading mutable producer paths.
9. On any failure, mark the import blocked, close handles, and remove only the staging directory created by this import attempt. Preserve all pre-existing brain/model state. Emit a machine-readable error report outside model state where possible.
10. On success, flush staged files and directory metadata, then atomically publish the snapshot by renaming the staging directory into an immutable, content-addressed location keyed by the manifest SHA-256. If that destination already exists, verify it byte-for-byte and reuse it; never overwrite it.

### Windows-specific path-confined I/O

The generic no-follow requirement above is security-critical on Windows. Windows reparse points include symbolic links, directory junctions/mount points, and other reparse-point mechanisms; checking only a path string or only the leaf entry is insufficient.

**Preferred implementation when supported:** use Win32 `CreateFile3` with `FILE_FLAG_DISALLOW_PATH_REDIRECTS` for each declared input path. Microsoft documents that this flag prevents path redirection through reparse points or symbolic links; a redirected path fails with `ERROR_PATH_REDIRECTED`. When opening a directory handle, include `FILE_FLAG_BACKUP_SEMANTICS`. Open and retain handles for each directory component and each leaf. Query every opened handle with `GetFileInformationByHandleEx(FileAttributeTagInfo)`; reject it if `FileAttributes` contains `FILE_ATTRIBUTE_REPARSE_POINT`, regardless of the `ReparseTag`, so unknown and non-redirecting reparse types are not silently accepted. Keep the returned file handle open and hash/copy bytes from that handle; do not validate by handle and then reopen the path using ordinary path-based I/O.

`CreateFile3` is documented as available on Windows 11 24H2 desktop and Windows Server 2025. The implementation must make this compatibility boundary explicit:
- If those versions are the minimum supported importer platform, state and enforce that minimum.
- If older Windows versions must be supported, detect whether the API is available at runtime. When unavailable, fail closed unless a separately reviewed and tested fallback is implemented.
- A fallback must open each path component relative to already-open directory handles without following reparse points, retain those handles through enumeration and file copying, and verify the opened objects remain beneath the trusted root. Lexical path checks, a pre-open attribute check, `Path::canonicalize` followed by a fresh open, or `FILE_FLAG_OPEN_REPARSE_POINT` by itself are not sufficient substitutes for the full-path no-redirection guarantee.
- Treat inability to prove containment on a filesystem, network share, or Windows version as an import blocker, not as permission to downgrade the guarantee.

Use handle-derived identity/final-path queries as additional verification where appropriate, not as a replacement for no-redirection opens. Microsoft documents `GetFinalPathNameByHandleW` for retrieving the resolved path from an already-open file or directory handle. Do not compare path strings alone to establish object identity.

**Windows regression cases** must cover a reparse point at every path depth: leaf symlink, ancestor symlink, directory junction, mounted-folder reparse point, and an unsupported/unknown reparse tag. Also test a concurrent path replacement between enumeration and open, a replacement after the file handle is acquired, and the behavior when `CreateFile3` is unavailable. All redirection cases must fail closed before model/training state is acquired; copied bytes must come from the verified open handles.

Primary platform references:
- [CreateFile3 — no-redirection behavior, error, and supported Windows versions](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfile3)
- [CREATEFILE3_EXTENDED_PARAMETERS — FILE_FLAG_DISALLOW_PATH_REDIRECTS and directory handles](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/ns-fileapi-createfile3_extended_parameters)
- [Reparse Point Operations — detecting reparse points and FILE_FLAG_OPEN_REPARSE_POINT](https://learn.microsoft.com/en-us/windows/win32/fileio/reparse-point-operations)
- [GetFinalPathNameByHandleW — resolved path for an open handle](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-getfinalpathnamebyhandlew)
- [GetFileInformationByHandleEx — query file metadata from an open handle](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-getfileinformationbyhandleex)
- [FILE_ATTRIBUTE_TAG_INFO — file attributes and reparse tag](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_attribute_tag_info)

A proposed derived location is `ethos.brain/imports/foundation/<manifest_sha256>/<reviewer_allowlist_sha256>/`. Both hashes participate in the snapshot identity: the same manifest evaluated against a changed trust allowlist is a distinct admission decision. This is runtime cache/snapshot data, not a new canonical corpus and not model state. If a different location is selected, preserve the same containment, immutability, and atomic-publication properties.

### Phase B — expose read-only dataset views

Only after Phase A succeeds may the importer return a validated snapshot handle. The handle records at minimum:
- foundation ID and manifest SHA-256;
- all declared shard paths, byte counts and SHA-256 values;
- split algorithm, salt and cutoffs;
- importer implementation/version and source revision;
- reviewer-allowlist digest and reviewer identities/roles used;
- the exact immutable snapshot location.

The snapshot handle exposes read-only train and validation views, plus a sealed-test capability that cannot yield test examples until the freeze gate in Section 6 succeeds. It does not expose mutable model, optimizer, tokenizer, checkpoint, RNG, or neural-memory references.

The corpus import operation itself must not modify any model/training state. Publishing the verified corpus snapshot is the only successful side effect of the import phase.

## 4. Deterministic split contract

Recompute every source split using the exact v1 algorithm:

```text
digest = SHA256(UTF8(salt + NUL + source_id))
integer = unsigned_big_endian(digest[0..8])
bucket = integer mod 10000

if bucket < train_end_exclusive: train
else if bucket < validation_end_exclusive: validation
else: test
```

Do not trust a stored split without recomputing it. Every document inherits its source split; every example inherits both its document's and source's split. Any mismatch blocks import.

The split unit is the source, not a document, paragraph, example, shard, or exported line. The importer must not reshuffle, reassign, rebalance, or generate a second random holdout.

## 5. Trainer interface and capability boundaries

The runtime API should make accidental split misuse difficult by construction:

- A training iterator yields only `TrainBatch` values. The optimizer/gradient-update entrypoint accepts only that training-batch type, not a generic batch with a caller-controlled split string.
- Validation evaluation accepts a read-only model view and `ValidationExamples`. It has no mutable optimizer, checkpoint, tokenizer, training RNG, or neural-memory handle.
- Test evaluation accepts a read-only model view and `SealedTestExamples`. It has no gradient/update route and is available only after a run configuration and candidate checkpoint have been frozen and hashed.
- No common public iterator should return examples from an arbitrary split to a trainer. Split-specific handles and batch types should remain distinct.
- Tokenizer fitting, vocabulary construction, curriculum statistics and training-window sampling may inspect train only. Validation may guide model selection; it may not fit the tokenizer or become a gradient source. Test may not guide training, tokenizer fitting, curriculum selection, hyperparameter selection or model selection.
- Evaluation must not advance training RNG state. Use deterministic evaluation or a separately versioned evaluation RNG whose state is not part of training. Disable training-only stochastic behavior such as dropout during evaluation.
- Training examples are consumed as their approved spans in deterministic order or by a reproducible train-only sampling policy. Record the sampler policy and seed. Never cross-reference another split while constructing a train batch.

Use implementation-specific Rust types only after inspecting the real model source. The type names above define the semantic boundary, not a fabricated module/API declaration.

## 6. Validation and test lifecycle

Validation and test are different lifecycle stages.

**Validation**
- May be evaluated during training at configured checkpoints.
- May inform checkpoint selection, early stopping, or hyperparameter/model selection.
- Must not produce gradients or mutate model, optimizer, tokenizer, training RNG, or neural memory.
- The chosen metric, cadence, and selection rule must be recorded.

**Test**
- Remains sealed during training and all model/configuration selection.
- May be opened only for a final evaluation after the selected configuration and checkpoint are frozen.
- Before reading test examples, persist the frozen configuration digest and checkpoint digest.
- Test evaluation must be read-only and must not mutate training state.
- Record the test evaluation as a final measurement tied to those digests.
- If test results are subsequently used to change the model, tokenizer, data, training configuration, or selection rule, that test set is consumed and cannot continue to be described as an untouched final holdout. A new independently held-out test set is then required for an unbiased final result.

The runtime can enforce that only train reaches optimizer updates. It cannot make a human forget a reported test metric; provenance must make post-test decisions auditable.

## 7. Failure atomicity and preservation

The primary safety invariant is:

> Every failure before a validated immutable snapshot is published leaves all pre-existing Ethos model/training state byte-for-byte unchanged.

The state covered by this invariant includes:
- model parameters and configuration;
- optimizer moments, step counters and schedules;
- training and sampling RNG state;
- tokenizer vocabulary and tokenizer training state;
- checkpoints and checkpoint-generation pointers;
- neural-memory state;
- experience and feedback records;
- training progress and existing run provenance.

Do not initialize the model, fit the tokenizer, advance an RNG, allocate a mutable optimizer session, or write a checkpoint as part of preflight. Do not “roll back” by restoring a guessed prior state; prevent mutation until validation completes.

After training is explicitly started, checkpoint writes must use the existing crash-safe checkpoint protocol or a separately verified atomic protocol. The importer must not weaken alternating-slot, checksum, generation-selection, or recovery semantics.

## 8. Provenance requirements

Every foundation training run must record at minimum:

- foundation ID and exact manifest SHA-256;
- all source/document/example shard paths, byte counts and SHA-256 values;
- split strategy, algorithm, salt, bucket count and cutoffs;
- importer version and source commit;
- reviewer allowlist digest and approved role decisions;
- immutable snapshot identity;
- tokenizer implementation/version and the fact that fitting used train only;
- model architecture/configuration digest and initial checkpoint identity;
- training sampler policy, RNG seed, optimizer configuration, steps and consumed train-example/token counts;
- validation cadence, metrics and checkpoint-selection decision;
- a test-seal event tied to the frozen configuration/checkpoint hashes, plus final test metrics if evaluated.

Keep the provenance append-only or content-addressed. Never rewrite a past run to make an altered dataset or configuration appear to be the original experiment.

## 9. Required failure and isolation tests

The Rust integration is not accepted until tests establish all of the following:

| Test | Required outcome |
|---|---|
| Candidate or `ready_for_review` manifest | Import blocked; no model/training state mutation |
| Approved manifest with untrusted manifest reviewer | Import blocked |
| One source with unknown/unapproved rights | Import blocked |
| One unapproved/out-of-scope/duplicate-review-pending document | Import blocked |
| One unapproved example | Import blocked |
| Altered shard byte, count, or SHA-256 | Import blocked |
| Missing/unlisted shard or traversal/symlink path | Import blocked |
| Duplicate JSON key, BOM, CRLF, malformed UTF-8, blank JSONL line, or missing final LF | Import blocked |
| Invalid source split or child split inheritance | Import blocked |
| Invalid UTF-8 span boundary or incorrect example hash | Import blocked |
| Exact duplicate leakage or invalid canonical disposition | Import blocked |
| Input changed while staging | Published snapshot still validates against its staged hashes, or import fails closed |
| Any preflight failure | Before/after digest of every listed model/training state component is identical |
| Training API receives validation/test data | Impossible through public trainer API or rejected before optimizer access |
| One optimizer step | Consumes only train examples and changes optimizer/model state only through the train path |
| Validation evaluation | No gradient, optimizer, tokenizer, training RNG, checkpoint, or neural-memory mutation |
| Test access before freeze | Rejected |
| Test evaluation after freeze | Read-only; provenance contains frozen config/checkpoint digests |
| Process interruption during staging/publication | No partial snapshot is exposed as valid; existing snapshots and model state remain intact |
| Restart and reuse | Snapshot identity and run provenance reproduce exactly |

Synthetic fixtures are appropriate for these importer and trainer boundary tests. They are not a substitute for a real, independently approved English corpus.

## 10. Implementation gate

This contract is ready to implement, but the connected GitHub repository currently contains only specification, Python validation tooling, and CI. It does not contain the canonical `ethos.rs` or its Rust build/dependency context.

Therefore:
- Do not invent model or checkpoint APIs.
- Do not add another first-party Rust source file.
- Do not create a replacement model or trainer to make this specification appear implemented.
- Do not begin foundation training from the byte-v1 exports.
- Start integration only after the actual canonical Rust source and build context are available in the repository.
- Once available, map each requirement to the real existing model/checkpoint/optimizer interfaces, implement the smallest safe vertical slice, and prove its state-preservation and split-isolation tests before training.

**Current status:** design contract written; no Rust importer, three-split trainer integration, approved corpus, or foundation training is claimed complete.
