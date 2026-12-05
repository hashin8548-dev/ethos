# Train-only passage review locator matrix — v2

**Status:** reviewer aid only; no source, scope, passage or manifest approvals  
**Curriculum profile:** `advanced-english-semantics-v1` (proposal)  
**Source snapshot:** `70d711f0f3fe039c14f3e4bbc1776bfa42488adc`  
**CSV:** [passage-review.train-only.csv](passage-review.train-only.csv)

## Why this is a separate v2 screen

The preceding [train-only curriculum screen](curriculum-screen.train-only.md) reported 101 lexical candidates (28,648 word units), but it preserved only aggregate counts and qualitative spot-check notes—not exact paragraph locators or a fully specified cue lexicon. Those 101 rows therefore cannot be faithfully reconstructed from the published report.

This packet does **not** pretend to reproduce that set. It adds a new, explicit v2 retrieval procedure with paragraph-level locators and an independent low-cue control sample. Its 152 high-cue rows are a distinct machine-generated review queue, not a correction to the prior 101 count. Keep the screens separate when interpreting their counts.

## Train-only provenance boundary

Only source-shard and document-shard rows 1 and 4–10 were fetched. For each selected row, the source record was checked to have `split = train`, and its `source_id` was required to match the document record. Validation row 2 and sealed-test row 3 of the document shard were not fetched or inspected.

Each locator is pinned by source ID, document ID, document-shard line, normalized document `content_sha256`, and 1-based paragraph ordinal after splitting normalized `content` on `/\n\s*\n/`. The CSV deliberately stores no paragraph text or excerpt. A reviewer resolves the locator against the pinned document record rather than creating another copy of still-unapproved corpus text.

## Reproducible v2 lexical features

Counts are case-insensitive regex word/phrase matches over each paragraph. Feature groups can overlap; counts are raw lexical hits, not distinct semantic relations.

| Feature | Matched terms |
|---|---|
| Definition | mean, means, meaning, defined, definition, refers, consists, comprises, denotes, signifies, called |
| Relation | because, therefore, thus, hence, consequently, as a result, since, if, unless, although, though, however, but, yet, whereas, while, instead, rather than, despite, nevertheless, nonetheless, on the other hand, in contrast, by contrast |
| Argument | reason(s), evidence, claim(s), infer, inference, conclude, conclusion, argument, argue, proof, prove, assert, assertion, suggest, demonstrate, imply, implies, indicate, support, consider |
| Epistemic/modality | perhaps, probably, possibly, likely, may, might, must, should, could, would, can, seem(s), seemed, appear(s), appeared, suppose, presume, assume, believe, think, doubt, uncertain, certain |
| Scope/quantifier | all, any, some, every, none, no, not, only, except, each, either, neither, most, few, several, many, much, less, more |
| Analogy/comparison | like, as, similar, analogous, resemble(s), resemblance, compared, than, unlike |

A paragraph enters the **high-cue retrieval set** when it has at least 80 whitespace-delimited words and satisfies at least one condition:

1. one or more definition hits; or
2. at least two relation hits and one or more argument hits; or
3. at least two argument hits and one or more epistemic/modality hits.

This lexicon is explicit so the queue can be reproduced, but it is not a semantic classifier. Common words such as *but*, *if*, *not*, *may*, *like* and *as* create false positives; passages expressing important distinctions without matching cues can be missed.

## Deterministic low-cue control sample

The controls are intended to help reviewers inspect potential false negatives, not to estimate corpus-wide coverage:

1. Within each train source, take eligible (35+ word) paragraphs that are not in the high-cue set.
2. Sort them by word count ascending, with paragraph ordinal as the tie-break, and divide that ordered list into four near-equal rank-based length strata.
3. In each stratum, choose the two paragraphs with the lowest total cue-hit density (all six feature groups; hits per 100 words).
4. Break density ties by ascending 32-bit FNV-1a hash over the UTF-16 code units of `<source_id>:<paragraph_ordinal>:low-control-v3`; use paragraph ordinal as a final tie-break.

This selects eight controls per source (64 total). It is a deterministic targeted sample, **not** a probability sample, so it cannot support confidence intervals or a numeric false-negative-rate estimate. The Raven and Yellow Wallpaper sources have no high-cue rows, but each still contributes eight low-cue controls.

## Results

| Train source | Eligible paragraphs | High-cue rows | High-cue word units | Low-cue controls |
|---|---:|---:|---:|---:|
| Alice's Adventures in Wonderland | 261 | 5 | 495 | 8 |
| The Strange Case of Dr. Jekyll and Mr. Hyde | 171 | 23 | 5,639 | 8 |
| A Christmas Carol | 282 | 12 | 1,558 | 8 |
| The Wind in the Willows* | 550 | 19 | 2,572 | 8 |
| The Importance of Being Earnest | 161 | 9 | 1,125 | 8 |
| The Raven | 18 | 0 | 0 | 8 |
| The Yellow Wallpaper | 41 | 0 | 0 | 8 |
| Essays: Second Series | 208 | 84 | 28,505 | 8 |
| **Total** | **1,692** | **152** | **39,894** | **64** |

* `src_pg_000289` remains disputed: its source record identifies eBook #289, while its retained raw header identifies eBook #27805. Its 19 high-cue rows and eight controls are provisional locators only; they do not resolve source identity or permit rights/scope approval.

## Reviewer workflow

1. Open the source/document JSONL shard lines named in the CSV at the pinned source snapshot. Confirm the document SHA-256 before using the paragraph locator.
2. Split the normalized `content` string on blank-line boundaries using the expression above and retrieve the 1-based ordinal. Review the whole paragraph in its surrounding section, not just its first sentence.
3. Complete the human-only CSV fields: `scope_disposition`, `curriculum_dimensions`, `discourse_function`, `fidelity_review`, `historical_content_notes`, `specialist_depth_notes`, `reviewer_id`, `reviewed_at`, and `decision_rationale`. Do not infer these from lexical hits.
4. Treat source rights, source identity, edition and extraction fidelity as separate gates. Passage-level usefulness cannot cure a source-level rights or provenance defect.
5. Use the maintainer-controlled trusted reviewer allowlist for any later record approval. Do not self-approve or write approval fields from this review matrix.

## Remaining caveats

- All eight source records still have `rights_review.status = review_required`.
- The #289/#27805 identity issue and #11/#16/#46 source-chain discrepancies remain open.
- The prior screen's 101 candidates and this v2 screen's 152 high-cue rows are not the same set and must not be added together.
- The low-cue controls are selected for inspection, not randomly sampled; they do not make the screen statistically representative.
- Lexical cues are audit-only. Do not retrofit features into v1 records, create curriculum labels, select source approval, fit the tokenizer, export, import or train based on this report.

No validation/test document text was fetched. No source/document/example records, split assignments, manifest approvals, exports, tokenizer, model, optimizer/checkpoint, neural memory or experience state was changed. No training occurred.
