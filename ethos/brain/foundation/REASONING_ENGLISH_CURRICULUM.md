# Ethos — reasoning-oriented English foundation

**Status:** curriculum design candidate; not an approved dataset or training export  
**Purpose:** define the language foundation that precedes experience-driven capability acquisition  
**Scope:** advanced, concept-rich natural English; not a separate artificial language and not a scripted reasoning policy

## 1. Objective

Ethos should first acquire a strong command of English as a medium for representing meaning. The foundation should expose it to language that expresses precise concepts, distinguishes related meanings, connects ideas, explains relationships, qualifies claims, and develops an argument across extended discourse.

This is still English-language pretraining. The corpus must not become a broad factual curriculum in science, history, medicine, politics, programming, or other subjects. Logic, semantics, rhetoric, and epistemic language are included only to the extent that they teach the linguistic and conceptual structures used to express relations, explanations, evidence, and inference.

The model receives ordinary human-authored text and learns through its language-model objective. This document is a corpus design record; it is not text to feed to the model as instructions.

## 2. What the English should express

The curriculum should cover these capabilities through naturally occurring prose, dialogue, essays, and explanations:

| Coverage | Language phenomena to expose |
|---|---|
| Semantic precision | definitions, word senses, reference, category membership, essential/incidental properties, ambiguity, examples and exceptions |
| Concept relationships | identity, similarity, contrast, class/subclass, part/whole, property/instance, dependency, sequence, spatial and temporal relations, cause/consequence, means/ends, evidence/hypothesis |
| Compositional meaning | negation, quantifiers, conjunction/disjunction, conditional and counterfactual clauses, comparison, modality, tense/aspect, pronoun reference and scope |
| Explanation | definitions followed by examples, causal explanations, comparisons, taxonomies, process descriptions, summaries, paraphrases and multi-paragraph development |
| Argumentative discourse | claims, premises, conclusions, warrants, assumptions, evidence, implications, qualifications, counterexamples, objections and revisions |
| Abstraction | moving from instances to categories and principles, analogies, generalization, recognizing an analogy's limits, and applying a relation in a different context |
| Epistemic calibration | certainty, probability, possibility, uncertainty, source attribution, observation versus inference, correlation versus causation, and limits of evidence |
| Long-range coherence | coreference, topic continuity, discourse markers, dependency across sentences, consistent terminology and concept development over extended passages |
| Register and style | precise but readable formal English, educated general prose, dialogue, correspondence, debate, narrative exposition and varied sentence structures |

Metadata may record which coverage dimensions a source exercises. Those labels are for sampling audits and evaluation; they must not be supplied to the model as a hand-authored ontology it is expected to obey.

## 3. Initial mixture target

Use token/byte volume, not the number of book titles, when estimating the mixture. These are starting bands for a pilot and must be adjusted using held-out evaluation:

- **60% general advanced English:** varied human-authored prose, essays, correspondence, dialogue, drama, narrative exposition and clear non-specialist explanation. This preserves broad linguistic range and prevents the model becoming a logic-textbook imitator.
- **25% concept-rich exposition:** definitions, distinctions, conceptual taxonomies, relation-rich explanations, analogies, abstraction and sustained treatment of an idea.
- **15% argument and inference discourse:** claims, evidence, objections, causal and analogical reasoning, qualification, counterexamples, uncertainty and revision of a position.

The specialist component must remain a minority. Do not import entire textbooks merely because their title concerns logic. Select only text that adds useful English or conceptual coverage; exclude repetitive exercises, answer keys, exam prompts, administrative material and unrelated specialist content.

## 4. Human-authored source candidates

The following modern open textbooks are promising because their published source pages identify a CC BY 4.0 license. They are **candidates only**: no text has been copied into the corpus, no license audit has been performed at chapter/asset level, and no source is approved.

| Work | Authors / editors | Useful coverage | Primary source and rights evidence |
|---|---|---|---|
| *The (In)Credible Argument: Crafting and Analyzing Arguments in College* (2017) | Jenn Kepka | claims, questions at issue, argument frameworks, bias, fallacies, evidence and argument analysis | https://pressbooks.pub/theincredibleargument/ — CC BY 4.0 except where otherwise noted |
| *Introduction to Philosophy: Logic* (2020) | Bahram Assadian, Matthew Knachel, Cassiano Terra Rodrigues, Michael Shaffer, Nathan Smith; edited by Benjamin Martin and Christina Hendricks | types of arguments, validity, evaluating arguments and common reasoning errors | https://press.rebus.community/intro-to-phil-logic/ — CC BY 4.0 except where otherwise noted |
| *Fundamental Methods of Logic* | Matthew Knachel | arguments and explanations, validity/soundness, deduction, induction, analogical and causal arguments, probability | https://human.libretexts.org/Bookshelves/Philosophy/Logic_and_Reasoning/Fundamental_Methods_of_Logic_(Knachel) — CC BY 4.0 |
| *Introduction to Logic and Critical Thinking, 2e* | Matthew J. Van Cleave | reconstructing arguments, formal evaluation, induction, probability, statistical and informal fallacies | https://human.libretexts.org/Bookshelves/Philosophy/Logic_and_Reasoning/Introduction_to_Logic_and_Critical_Thinking_2e_(van_Cleave) — CC BY 4.0 |

These resources overlap. Do not ingest all four wholesale. First map their chapter-level coverage, compare overlapping passages, inspect embedded third-party material and identify the clearest contemporary English examples. Select a small, non-redundant set of chapters. Preserve the required CC BY attribution and record exact version, author/chapter authorship, retrieval time, URL, license text, source-byte SHA-256 and retained raw artifact.

The older works below are optional supplements, not automatic admissions:

- David Hume, *An Enquiry Concerning Human Understanding*, Project Gutenberg eBook 9662 — association of ideas, causation, probability and evidence.
- John Locke, *An Essay Concerning Humane Understanding*, Volume 1, eBook 10615 — ideas, abstraction, general terms, words and meaning.
- John Stuart Mill, *A System of Logic, Ratiocinative and Inductive*, eBook 27942 — propositions, inference, induction and causal methods.
- George Boole, *An Investigation of the Laws of Thought*, eBook 15114 — logical relations and formal expression; select explanatory prose carefully because the mathematical notation is dense.
- Francis Bacon, *Novum Organum*, eBook 45988 — observation, induction, evidence and explanatory method.

Project Gutenberg describes its rights assessments as U.S.-based and explicitly tells users outside the United States to check their own country's law. Philippine Republic Act No. 8293, section 213, generally sets authorial copyright at the author's life plus 50 years, subject to the statute's other provisions. That is a review starting point, not a blanket clearance: verify author/editor/translator death dates, edition, source chain, exact official artifact and any later editorial contributions. Keep all such records at `review_required` until independently reviewed.

## 5. Admission and processing rules

1. **No LLM-generated training targets.** Do not add synthetic passages, LLM rewrites, model-produced summaries, generated chain-of-thought, generated question/answer pairs or distilled outputs. Ethos must not receive another general-purpose LLM as a hidden teacher.
2. **Preserve original wording.** Do not paraphrase, modernize, simplify or splice source passages into newly authored explanations. Apply only documented encoding/normalization and structural extraction.
3. **Use source-disjoint partitions.** Assign each originating work to one split before extracting examples. Every derived document and span inherits that split. Do not let chapters or near-duplicate excerpts from a source cross train, validation and test.
4. **Prefer coherent spans.** Preserve full paragraphs and connected exposition. Do not reduce the corpus to isolated sentences, vocabulary lists, logic symbols or disconnected definitions.
5. **Keep natural variation.** Include both concise and extended sentences, explicit and implicit relations, multiple registers, dialogue and continuous prose. Avoid making every paragraph follow one repeated definition/example/conclusion template.
6. **Do not mistake exercises for natural discourse.** Exercises may be useful for a later, separately designed learning/evaluation phase, but the foundation corpus should primarily be continuous source prose. Keep answer keys and generated explanations out of next-token pretraining.
7. **Review content purpose, not keywords.** A text can mention science or politics without becoming a subject-matter source. Conversely, a long specialist chapter should not be admitted merely because it is written in English. Review the dominant purpose and the language/concept coverage it contributes.
8. **Keep provenance complete.** Retain original bytes where allowed; hash the exact source, normalized document and every selected span. Record transformations, version, license basis, attribution and every independent review decision.

## 6. How to tell whether the foundation worked

Next-token loss is necessary but insufficient. Maintain source-disjoint held-out evaluation sets for:

- distinguishing closely related word meanings and resolving reference;
- tracking whether a relation is causal, temporal, hierarchical, conditional, evidential or merely correlated;
- interpreting negation, quantifier scope, modality and conditional language;
- reconstructing the claims and supporting reasons in an unfamiliar passage;
- producing coherent paraphrases and summaries without reversing a claim or dropping a qualification;
- connecting concepts across a long passage while preserving the relation between them;
- transferring a learned relation to new wording and unfamiliar examples;
- recognizing when evidence is insufficient and when an analogy or generalization no longer applies.

Keep evaluation materials out of training and tokenizer fitting. A language-model loss reduction or fluent imitation of textbook prose must not be reported as proof of reasoning. Later capability learning requires actual tasks, checkable outcomes, feedback and transfer tests.

## 7. Relationship to the existing v1 pilot

The repository-local `foundation/v1/` data remains a small, candidate general-English pilot. It is not approved, has unresolved source-provenance defects, and does not yet contain the reasoning-oriented curriculum described here. Keep that dataset unchanged while its source review proceeds. Build the concept-rich extension as a separately versioned candidate dataset after this source-selection policy is reviewed; do not silently mutate v1 or start training from it.

**Current status:** design only. No additional source bytes, training examples, exports, tokenizer updates, model weights or training state have been created or modified.
