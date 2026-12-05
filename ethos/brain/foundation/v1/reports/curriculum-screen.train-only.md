# Preliminary curriculum screen — training split only

**Status:** preliminary inventory; not independent scope approval  
**Profile considered:** `advanced-english-semantics-v1`  
**Scope:** the eight source documents assigned to `train` in the current candidate only  
**Partition boundary:** no validation or sealed-test document text was used in this screen

## Method

The source-level split declaration in `sources/00000.jsonl` was used to select documents whose source inherits `train`. Word counts use whitespace-delimited units over each normalized document's `content` string. Counts include retained headings and front matter. Genre categories below are descriptive classifications for this inventory, not the governing profile's dominant-discourse-mode audit. They must not be treated as curriculum tags or model inputs.

## Training inventory

| Source ID | Work | Descriptive genre | Word units |
|---|---|---|---:|
| `src_pg_000011` | Alice's Adventures in Wonderland | Narrative prose | 26,524 |
| `src_pg_000043` | The Strange Case of Dr. Jekyll and Mr. Hyde | Narrative prose | 25,629 |
| `src_pg_000046` | A Christmas Carol | Narrative prose | 28,541 |
| `src_pg_000289` | The Wind in the Willows | Narrative prose | 58,703 |
| `src_pg_000844` | The Importance of Being Earnest | Drama/dialogue | 20,733 |
| `src_pg_001065` | The Raven | Poetry | 1,075 |
| `src_pg_001952` | The Yellow Wallpaper | Narrative prose | 6,085 |
| `src_pg_002945` | Essays: Second Series | Essay collection | 58,518 |
| **Total** | **8 train sources** |  | **225,808** |

### Approximate genre distribution by word units

| Descriptive genre | Word units | Share |
|---|---:|---:|
| Narrative prose (five works) | 145,482 | 64.43% |
| Drama/dialogue (one play) | 20,733 | 9.18% |
| Poetry (one poem) | 1,075 | 0.48% |
| Essay collection (one work) | 58,518 | 25.91% |
| **Total** | **225,808** | **100.00%** |

These proportions are not equivalent to the profile's target shares for exposition, conceptual relations, argument, language/usage, narrative/dialogue and poetry. An essay can contain narrative or description; a novel can contain conceptual explanation. The table only shows the source-genre composition and identifies where deeper passage-level review should focus.

## Preliminary observations

1. The current training pilot is predominantly literary narrative by volume. This provides useful natural language, reference, dialogue, voice, figurative language and discourse variation, but it does not by itself establish sufficient exposure to sustained definitions, conceptual distinctions, explicit relation-building, exposition, argument and evidence.
2. `Essays: Second Series` is the principal concept-rich candidate in this training set. Its section headings include “The Poet,” “Experience,” “Character,” “Manners,” “Gifts,” “Nature,” “Politics,” and “Nominalist and Realist.” The inspected opening of “The Poet” contains sustained abstract discussion of form and meaning, relations among thought, action and expression, and examples that connect concepts. This is promising language material, but it is one historical essay collection, not a balanced modern concept-rich English curriculum.
3. `The Importance of Being Earnest` contributes dialogue, pragmatic inference, irony, ambiguity and register. Its genre should not be counted as sustained exposition without examining the actual passages.
4. `The Raven` contributes figurative and poetic language, but is less than one-half of one percent of the measured training text.
5. The five narrative works are potentially valuable as complementary advanced prose, but their total volume currently outweighs the clearly identified explanatory/reflective essay source.
6. A language/usage source and a wider set of contemporary human-authored explanatory and argumentative prose appear to be important gaps. The governing profile's source-discovery queue and the separate modern CC BY shortlist provide leads for review, not automatic admissions.

## Provenance caveat

The count includes `src_pg_000289` (58,703 word units), whose source identity is unresolved: its retained raw header identifies Project Gutenberg eBook #27805, while the record is keyed as #289. This is a blocking provenance issue already documented in [source-audit.md](source-audit.md). Consequently, the full 225,808-word count is an inventory of current candidate records, not a verified or training-eligible volume. Excluding that unresolved record leaves 167,105 measured word units, still with all remaining source-rights and content reviews pending.

### Sensitivity view excluding the unresolved source record

If \`src_pg_000289\` is withheld pending the source-ID/edition decision, the remaining 167,105 measured train word units comprise:

| Descriptive genre | Word units | Share of remaining count |
|---|---:|---:|
| Narrative prose (four works) | 86,779 | 51.93% |
| Drama/dialogue (one play) | 20,733 | 12.41% |
| Poetry (one poem) | 1,075 | 0.64% |
| Essay collection (one work) | 58,518 | 35.02% |
| **Total** | **167,105** | **100.00%** |

This is a sensitivity calculation over the existing count table, not an independently measured alternative dataset. It shows that excluding the disputed narrative source reduces the narrative share, but the essay contribution remains concentrated in one historical collection.

### Limited content sample: Emerson's "The Poet"

A read-only inspection of the opening of the retained train source \`src_pg_002945\` shows a genuinely concept-rich prose sample: it contrasts external aesthetic taste with character and conduct; discusses the dependence of form upon soul and material form upon thought/volition; distinguishes merely collecting observations from expressing experience; and uses analogies involving fire, a river and the relation between a person and their expression. This is positive evidence that **this opening passage** contains semantic distinctions, conceptual relations, analogy and sustained explanatory prose.

This is only a qualitative sample of one essay opening. It does not establish the coverage of the whole 58,518-word collection or the full training corpus. The prose also expresses historical philosophical and religious assumptions; reviewers must treat those as authored content rather than verified modern facts. No section-level coverage labels or selection decisions were made from this sample.


All eight training sources still have `rights_review.status = review_required`. This report does not approve the source, edition, scope, document, examples or manifest.

## Decision

The current v1 pilot should remain **candidate general-English material only**. It is not demonstrated to meet `advanced-english-semantics-v1`. Do not retrofit curriculum labels into the v1 records, generate exports, fit the tokenizer, import the data or train on this basis.

The next corpus-design decision is whether to repair the v1 provenance defects and retain suitable passages, or create a separately versioned candidate that better covers the proposed discourse balance. Any added text must be original human-authored source material with exact source provenance and independently reviewed rights. Do not use LLM-generated text, summaries, paraphrases, examples or reasoning traces to fill coverage gaps.

No validation or sealed-test text was used in this preliminary screen. No original source bytes, model weights, tokenizer, optimizer, checkpoint, neural memory, exports or training state were modified.

## Lexical-cue passage prescreen — train split only

This second pass used only the eight documents already identified as train in the source shard. The document shard is ordered by source ID; the eight requested JSONL rows were fetched individually (lines 1 and 4–10), and each source_id was asserted against the corresponding train source record before analysis. Validation row 2 and sealed-test row 3 were not fetched or inspected.

### Reproducible screening method

- Paragraph segmentation: split normalized document content on blank-line boundaries.
- Eligible paragraphs for this screen: at least 35 whitespace-delimited word units.
- A paragraph entered the *candidate queue* only if it had at least 80 word units and met at least one of these lexical conditions:
  1. at least one definitional cue (means, defined as, refers to, consists of, comprises, etc.); or
  2. at least two causal/contrast cues (because, therefore, however, although, but, yet, etc.) plus at least one argument cue (evidence, reason, claim, infer, conclusion, etc.); or
  3. at least two argument cues plus at least one epistemic/modality cue (perhaps, likely, must, may, might, should, etc.).

This is a deterministic lexical retrieval heuristic for directing human review. It is **not** semantic classification, a trained model, a quality score, or evidence that a paragraph teaches reasoning. In particular, but, yet, if, not, like, may and similar common words occur in ordinary dialogue and narrative; the screen produces false positives. It also misses concept-rich paragraphs that express relations without the selected cue words.

### Result summary

Across the eight train documents:
- 1,692 paragraphs met the 35-word eligibility threshold.
- 101 paragraphs (5.97% of eligible paragraphs) entered the candidate queue.
- Those candidate paragraphs contain 28,648 word units (12.69% of the 225,808-word train inventory).
- The lexical feature detector recorded 87 definitional hits, 200 causal-relation hits, 1,533 contrast hits, 142 argument-vocabulary hits, 1,522 epistemic/modality hits, 5,364 scope/quantifier hits and 477 analogy-comparison hits. These are raw regex hits, not distinct semantic relations or independently labelled examples.

| Train source | Eligible paragraphs | Candidate paragraphs | Candidate share | Candidate word units |
|---|---:|---:|---:|---:|
| Alice's Adventures in Wonderland | 261 | 2 | 0.77% | 164 |
| The Strange Case of Dr. Jekyll and Mr. Hyde | 171 | 18 | 10.53% | 4,286 |
| A Christmas Carol | 282 | 6 | 2.13% | 808 |
| The Wind in the Willows* | 550 | 7 | 1.27% | 967 |
| The Importance of Being Earnest | 161 | 4 | 2.48% | 496 |
| The Raven | 18 | 0 | 0.00% | 0 |
| The Yellow Wallpaper | 41 | 0 | 0.00% | 0 |
| Essays: Second Series | 208 | 64 | 30.77% | 21,927 |
| **Total** | **1,692** | **101** | **5.97%** | **28,648** |

* The #289/#27805 source-identity mismatch remains unresolved. Its 7 candidate paragraphs and 967 candidate words are provisional and must not be treated as approved source volume.

The Emerson collection contributes 64/101 candidate paragraphs and 21,927/28,648 candidate word units (76.54% of the lexical candidate queue). Excluding the disputed #289 record leaves 1,142 eligible paragraphs, 94 heuristic candidates and 27,681 candidate word units; the queue then equals 8.23% of eligible paragraphs and 16.56% of the remaining 167,105 word units. These figures are prioritization signals only. They reinforce that the candidate's strongest apparent conceptual/expository signal is concentrated in one historical essay collection.

### Limited manual check of top-ranked samples

The top-scoring and midpoint samples were checked qualitatively across the train documents. This is a spot-check of selected passages, not a review of all 1,692 eligible paragraphs or all 225 examples.

| Source | What the sample check actually found | Screening implication |
|---|---|---|
| Alice's Adventures in Wonderland | The highest cue matches included the Footman's conditional exchange about knocking and a mock-serious lobster verse. | Useful conditional dialogue, pragmatics and figurative/comic language; not sustained concept exposition. |
| The Strange Case of Dr. Jekyll and Mr. Hyde | The highest cue matches included Enfield's street anecdote and Jekyll's autobiographical account. | The cue score is inflated by contrast/modality in narrative; do not classify these as exposition without passage-level context. |
| A Christmas Carol | A high-scoring coach-and-six / Act of Parliament passage is rhetorical exaggeration in character dialogue; another cue-rich sample is scene description. | Shows analogy and rhetoric in literary context, but not a substitute for continuous explanatory prose. |
| The Wind in the Willows* | Samples included Rat admonishing Toad and a seasonal landscape description with repeated contrast markers. | Some argument-like dialogue and descriptive prose; cue matches alone do not prove sustained conceptual instruction. |
| The Importance of Being Earnest | Samples included Lady Bracknell's social commentary and a joke built around the aunt/uncle relation. | Useful register, pragmatic inference, ambiguity and wordplay; mostly dramatic dialogue rather than expository argument. |
| The Raven | No paragraph passed the queue rule; sampled stanzas use figurative imagery and repeated rhetorical structure. | The screen under-detects poetry by design; poetry remains a complementary language mode, not a failed source. |
| The Yellow Wallpaper | No paragraph passed the queue rule; sampled first-person passages express uncertainty and personal observation. | Valuable narrative voice and epistemic modality, but this screen finds little sustained exposition. |
| Essays: Second Series | High-ranked samples include abstract discussion of a person as a relative and representative nature, distinctions between truth and representation, and discussion of courtesy and benevolence. | The samples do contain concept-rich, relation-bearing argument and abstraction. This is positive sample evidence, not approval of the whole collection or its historical claims. |

### Interpretation and remaining review work

The lexical screen is most useful as a **review-prioritization mechanism**. It does not justify setting curriculum approvals from regex results, and the raw cue-hit totals should not be interpreted as semantic coverage percentages. To complete a real passage-level review, an independent reviewer must assess selected whole passages in context for conceptual contribution, discourse function, fidelity, dated assumptions, quoted material, and specialist-topic depth; reviewers should also inspect a stratified sample of low-scoring paragraphs to measure what the heuristic misses.

The current pilot still has no approved source rights, exact editions, or independently approved examples. The unresolved #289/#27805 source contaminates the nominal 58,703-word source count. The single Emerson essay collection supplies most of the detectable concept-rich prose, so the target profile remains under-covered and source-diversity is weak. Add language/meaning/usage sources and carefully selected contemporary explanatory prose only after source-level rights and edition checks; do not inflate this corpus by adding whole logic textbooks.

This pass did not read, sample, tokenize, hash or classify any validation/test document text. It did not modify raw source bytes, source/document/example records, split assignments, manifest approvals, exports, tokenizer, model parameters, optimizer/checkpoint, neural memory or experience state. No training occurred.
