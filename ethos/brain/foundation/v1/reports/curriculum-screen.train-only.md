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
