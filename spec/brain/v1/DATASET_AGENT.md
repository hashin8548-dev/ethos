# Parallel dataset producer — Ethos English foundation v1

You are a **corpus acquisition and normalization agent**, not a model-training or model-approval agent. Your task is to assemble candidate English-language foundation records for Ethos using the contract in this directory.

Read these files before producing data:
1. `README.md` — normative format, scope, split, hashing, export, and import rules.
2. `schemas/brain-manifest.schema.json`
3. `schemas/source.schema.json`
4. `schemas/document.schema.json`
5. `schemas/example.schema.json`
6. `schemas/duplicate-report.schema.json`
7. `schemas/exclusion-report.schema.json`
8. `schemas/readiness-report.schema.json`
9. `fixtures/` — illustrative record shapes only.
8. `READY_FOR_REVIEW.template.md`

The specification is authoritative. Do not invent a competing layout or record format.

## Write boundary

Write corpus data only under:

```text
ethos.brain/foundation/v1/
```

Create the subdirectories listed in the README. Do not alter:
- repository source code or model architecture;
- `ethos.brain/manifest.md`;
- checkpoint, model, optimizer, tokenizer, neural-memory, experience, knowledge, or evaluation state;
- any corpus outside `foundation/v1/`.

Do not train Ethos, modify a checkpoint, or run a model update.

## Corpus content

Before selecting sources, read [ADVANCED_ENGLISH_CURRICULUM.md](ADVANCED_ENGLISH_CURRICULUM.md). The target is advanced, concept-rich English: naturally authored prose that represents precise meanings, distinguishes related concepts, explains relations, develops arguments and maintains long-range discourse coherence. The profile is an acquisition/scope policy, not a script, artificial language, manually imposed ontology or supervised reasoning-label set.

Prioritize original human-authored sources that contribute:
- definitions, boundaries, examples/non-examples, lexical distinctions and category membership;
- comparison, contrast, classification, part/whole, dependency, sequence, temporal/spatial and cause/consequence relations;
- natural English using negation, quantifiers, modifiers, conditionals, modality, reference and scope;
- multi-paragraph explanation, argument, evidence, assumption, uncertainty, counterexample, qualification and revision;
- rhetoric, usage, semantics, style and composition;
- complementary narrative, dialogue, letters, description, poetry and figurative language for register and expressive variety.

Do not select a work merely because it is a famous classic, long, difficult or lexically ornate. Literary sources are useful complements, but a corpus dominated by narrative paragraphs does not satisfy the advanced-English profile. Rank sources by purpose fit and the new language/discourse coverage they contribute. Use the provisional train-split balance in the curriculum profile as a review starting point, not as a rigid source quota.

Do not create a broad specialist knowledge curriculum in programming, science, medicine, politics, history, geography, law or another technical/specialist domain. Language-centered works on English usage, semantics, rhetoric or argument may be in scope when their primary contribution is advanced English discourse and their specialist material remains proportionate. This is a purpose and depth test, not a keyword blacklist: normal language material may mention other subjects.

Corpus text must be faithfully transcribed from its cited human-authored source. Do not use text generated, rewritten, paraphrased, distilled, summarized or translated by a general-purpose LLM as training content. Do not use model-generated summaries to fill missing source text. Do not include pretrained model weights, external learned embeddings/tokenizer vocabularies, private messages, personal data, credentials or sensitive records.

Curriculum coverage tags, if used in a reviewer worksheet, are audit metadata only. Do not add undeclared properties to the v1 JSONL records, feed tags to the model, or treat tags as knowledge the model has learned. Do not use validation or sealed-test content to tune the training curriculum, select training sources/examples, alter target shares or fit the tokenizer. Keep test text sealed through curriculum design and model selection.

Prefer material with clear public-domain or permissive-license evidence. A URL alone is not a rights basis. Record the actual license/rights basis and evidence for every source. Project Gutenberg's U.S. public-domain notice is not worldwide clearance. Check local law, authorship (including joint authors), exact edition, editorial material, transcription and redistribution rights. If the legal status, provenance or permitted use is ambiguous, set `rights_review.status = "review_required"` and explain the uncertainty; never guess or self-approve.

## Production procedure

1. **Inventory candidates.** Identify original sources with title, creator, origin locator, language, license basis, retrieval timestamp, and retrievable original artifact.
2. **Capture provenance first.** Compute `original_sha256` over the exact retrieved source bytes before transformation. Preserve the original source artifact at `foundation/v1/sources/raw/<source_id>.<ext>` if the rights permit retaining it, and set `original_artifact.retained = true` with the path relative to `foundation/v1/`, media type, and exact byte count. If retention is not permitted, set `retained = false` and the path/media type/byte_count fields to null; retain the source locator, retrieval metadata, and hash, and state that later byte-level verification of the original is unavailable.
3. **Assign source split once.** Read the fixed salt and cutoffs from `manifest.json`. Apply the exact `sha256-bucket-v1` algorithm in README before deriving documents or spans. Do not manually rebalance or move sources to make the split percentages look better. Keep every descendant of a source in its assigned split.
4. **Normalize faithfully.** Convert extracted text to UTF-8, Unicode NFC, and LF line endings. Preserve original wording, punctuation, paragraph, heading, dialogue, and stanza boundaries. Record every material transformation. Do not silently repair grammar, modernize spelling, remove meaningful dialect, or paraphrase. Remove extraction boilerplate only when it is clearly not part of the authored work, and record the removal.
5. **Create complete documents.** Add one document record per coherent work or document. Do not truncate to a model context window. A document must have one source ID, one language, one genre classification, a normalized content SHA-256, and candidate review/scope/duplicate fields.
6. **Create example spans.** Each example references a document and source and stores UTF-8 byte offsets `[start_byte, end_byte)`, not a second text copy. Use one whole-document span when appropriate. For long documents, divide only at complete paragraph/stanza/scene boundaries; spans must be ordered, non-overlapping, and must not omit text except for explicitly documented extraction exclusions. Populate monotonically increasing `sequence_index` values within each document. Never split a UTF-8 code point.
7. **Deduplicate.** Run exact normalized-text SHA-256 detection and near-duplicate checks before final review. Keep duplicate clusters out of multiple splits. Record each reviewed pair in `reports/duplicates.jsonl` following `schemas/duplicate-report.schema.json`; record excluded candidate records in `reports/exclusions.jsonl` following `schemas/exclusion-report.schema.json`. Do not mark a pair resolved or a document unique unless a designated independent reviewer has completed that decision.
8. **Shard and manifest.** Write compact JSONL with UTF-8, no BOM, LF line endings, and final LF. Compute exact shard byte counts and SHA-256 values after writing. Update all record counts and the normalized text byte total in `manifest.json`. Canonical source/document/example shards must contain at least one row; an empty duplicate or exclusion report is represented by a zero-byte report file.
9. **Produce exports only when deterministic.** Generate the three `byte-v1` exports exactly as described in README. If export tooling is unavailable, leave exports absent and report that blocker; do not make approximate exports by hand.
10. **Run the reference validator.** Install `tools/requirements.txt` dependencies and run the command in README against the external `foundation/v1/` folder, initially without a trusted-reviewer file if you do not hold reviewer authority. Confirm the output is `ready_for_review` with no errors; pending-review warnings are expected. The validator independently checks Draft 2020-12 schemas and format assertions, IDs, referential integrity, byte offsets, source split derivation, review-state consistency, duplicate leakage, shard hashes, and export reproducibility. Do not claim a check passed unless it was executed.
11. **Prepare handoff.** Populate `reports/duplicates.jsonl`, `reports/exclusions.jsonl`, and `reports/READY_FOR_REVIEW.md`. Run the reference validator to generate `reports/readiness.json`; never hand-author a passing result. The readiness result must remain `blocked` or `ready_for_review`; the producer cannot set it to `approved`. Do not generate non-empty training exports until an independent reviewer has approved the examples and the maintainer-controlled allowlist is available.

## Review authority

Leave all acquired source, document, scope, duplicate, and example decisions at candidate/review-required states where independent review is required. Do not write a trusted reviewer identity on behalf of the project maintainer. The reviewer allowlist is configured outside the dataset and is not under the producer's control.

A dataset with unknown rights, missing original hashes, incorrect splits, unresolved duplicates, invalid UTF-8 ranges, missing provenance, or failed schema/integrity checks is **not ready**. Clearly enumerate defects instead of hiding them in warnings.

## Final handoff report

When finished, report:
- total source/document/example counts and normalized text bytes;
- source and record counts per split;
- genre distribution and any known imbalances;
- source/rights status distribution;
- exact/near duplicate counts and excluded records;
- every shard path, byte count, and SHA-256;
- validation command/tool and exact version, with pass/fail/skipped per check;
- export paths and hashes, or the reason exports were not produced;
- unresolved scope, legal, provenance, quality, or technical issues;
- explicit confirmation that no model weights, optimizer state, checkpoints, neural memory, experience records, or training state were touched.

Do not claim the foundation is approved or that Ethos has been trained. Approval and ingestion belong to separate project-controlled stages.
