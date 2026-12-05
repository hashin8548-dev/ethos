# Ethos advanced English curriculum — profile proposal v1

**Profile ID:** \`advanced-english-semantics-v1\`  
**Status:** proposal; not independently reviewed or approved  
**Applies to:** content selection and scope review for a future English foundation corpus  
**Wire-format impact:** none. This profile does not change the v1 JSONL schemas, manifest shape, validator or importer contract.

## 1. Purpose

The foundation target is advanced, concept-rich English: language material that develops the model's exposure to precise meanings, semantic distinctions, conceptual relations and extended explanatory discourse. The aim is to strengthen the language and representation substrate from which later learning may develop reasoning. The foundation is not itself a reasoning algorithm, a hard-coded ontology, a formal proof course, or a broad subject-knowledge curriculum.

A source is not suitable merely because it is a classic, difficult to read, long, or lexically ornate. It should provide substantial natural English in which writers define, distinguish, classify, compare, explain, relate, qualify, argue, revise or connect ideas. Literary narrative, dialogue and poetry remain necessary complementary material: they provide ordinary reference, pragmatic use, voice, register, figurative language and discourse variety. They must not dominate the corpus at the expense of concept-rich prose.

## 2. Non-goals and constraints

- Do not build an artificial language, phrasebook, prompt library, reasoning script or manually imposed semantic ontology.
- Do not treat tagged curriculum categories as learned knowledge or feed them to the model as labels. The model learns from the original text through the training objective.
- Do not add synthetic examples, LLM-written explanations, paraphrases, summaries, translations or distilled training material. Preserve original human-authored source wording.
- Do not turn the foundation into a broad specialist curriculum in programming, medicine, science, politics, history, geography, law or similar domains. Ordinary references to such topics are not automatically disqualifying; assess the dominant purpose and depth of the whole work.
- Do not treat historical usage manuals as definitive modern grammar authorities. Their dated norms, dialect assumptions and prescriptivism are part of their provenance and must be contextualized by reviewers.
- Do not infer that concept-rich training text guarantees reliable reasoning. Reasoning ability must be established later through held-out tasks, informative feedback, counterexamples, novel combinations and transfer evaluation.

## 3. Curriculum dimensions

The following are independent coverage dimensions, not a fixed ontology. Curators use them as an audit checklist to identify missing kinds of language, not as labels that define what the model must think.

### 3.1 Lexical and conceptual precision

Expose distinctions among near-synonyms, polysemy, ambiguity, literal and figurative senses, abstract and concrete reference, connotation, register, category membership, essential and incidental properties, examples and non-examples, definitions and boundary cases.

### 3.2 Relations among concepts

Include naturally expressed identity and equivalence, similarity and contrast, category and subcategory, part and whole, property and instance, prerequisite and dependency, sequence, temporal and spatial relations, means and ends, cause and consequence, evidence and hypothesis, rule and exception. Vary the language used to express the same relation; do not repeat a single template.

### 3.3 Compositional meaning

Seek rich ordinary prose using negation, conjunction, disjunction, quantifiers, comparison, modifiers, relative clauses, reference, tense, aspect, conditionals, modality, counterfactuals, presupposition, qualification and scope. The important signal is how these forms change what a sentence or passage commits to, not the frequency of isolated keywords.

### 3.4 Explanatory and argumentative discourse

Include extended passages that introduce a concept, clarify its limits, contrast it with alternatives, support a claim, distinguish observation from inference, state assumptions, weigh evidence, acknowledge uncertainty, answer objections, use counterexamples and revise conclusions. Prefer real authored prose to exercises consisting mainly of artificial syllogisms or fill-in-the-blank patterns.

### 3.5 Abstraction and analogy

Expose prose that moves from concrete instances to a generalization, relates an unfamiliar idea to a familiar one, compares structures across contexts, and explains where an analogy ceases to hold. Preserve caveats and counterexamples; do not extract only the memorable analogy and discard its limits.

### 3.6 Discourse and pragmatics

Include long-range coreference, topic continuity, paragraph transitions, cohesive devices, implicit and explicit relations, audience awareness, tone, register, politeness, dialogue, narration, correspondence, rhetorical emphasis and shifts between formal and informal English.

## 4. Provisional content balance

For a future training corpus, use the following as initial **word-count targets for the train split**, not rigid source quotas. Give each reviewed passage one dominant discourse mode for the audit; secondary coverage dimensions may overlap. The categories below sum to 100%:

| Dominant mode | Initial share | Intended language signal |
|---|---:|---|
| Exposition, definitions and classification | 25% | Concept introduction, category boundaries, clear explanation and examples |
| Comparison, contrast and conceptual relations | 20% | Similarity/difference, dependencies, part/whole, time, cause and consequence |
| Argument, evidence and reflective inference | 20% | Premises, conclusions, qualification, uncertainty, counterexample and revision |
| Language, meaning, usage and rhetoric | 15% | Lexical precision, syntax, grammar, semantics, style and discourse structure |
| Narrative, dialogue, letters and description | 15% | Natural reference, pragmatic variation, voice, cohesion and ordinary interaction |
| Poetry and figurative or compressed language | 5% | Metaphor, ambiguity, rhythm, unusual syntax and nonliteral meaning |

These values are starting hypotheses for a first substantial corpus, not claims about an optimal distribution. After the train split has enough independently reviewed material, report actual counts and coverage gaps. Change targets only using train data and predeclared design criteria. Do not use validation results to create training text or the sealed test split to select curriculum sources, alter target shares, tune the profile or choose examples.

A work can contribute to more than one dimension, but its bytes count only once in the dominant-mode distribution. Do not multiply-count overlapping tags to make coverage appear larger. Count normalized whitespace-delimited word units using one documented counting implementation; keep that audit measure separate from the model tokenizer, which is fitted only after dataset approval.

## 5. Source selection rubric

Review each source for all of the following:

1. **Purpose fit:** its dominant purpose is English usage, meaning, rhetoric, exposition, reflective argument, or expressive language—not merely a specialist subject described in English.
2. **Conceptual signal:** it contains real definitions, distinctions, examples, non-examples, comparisons, relations, explanations, qualifications or reasoned discussion.
3. **Linguistic range:** it offers meaningful variation in syntax, vocabulary, clause structure, reference, register and discourse.
4. **Context quality:** passages retain enough surrounding context to learn how a claim is introduced, developed, qualified and connected.
5. **Authorship and fidelity:** original human authorship and the exact edition/transcription/source chain are identifiable; the candidate bytes can be retained and hashed where lawful.
6. **Rights evidence:** jurisdiction-specific rights review covers the underlying work, joint authorship where relevant, edition, editorial additions, illustrations, transcription and the right to reproduce and redistribute the captured artifact.
7. **Diversity:** the source adds a language style, period, genre or discourse function not already saturated by the current train corpus.
8. **Known limitations:** dated usage rules, cultural assumptions, obsolete terminology, OCR errors, translation, specialist passages and source defects are documented rather than silently normalized away.

The curator should rank candidate sources by purpose fit and marginal coverage contribution, not by popularity, canonical status, download count or readability score alone. A small number of high-fit source works may be more valuable than a much larger volume of repetitive narrative prose.

## 6. Preliminary source-discovery queue

These are **catalogue-discovery candidates only**. They have not been downloaded, byte-compared to official mirror files, checked for complete edition provenance, reviewed for Philippine rights, scope-approved, or admitted to any corpus. Project Gutenberg's catalogue describes its copyright status as public domain in the United States; that statement is not worldwide clearance.

| Work and catalogue | Potential contribution | Limitations / review questions |
|---|---|---|
| [The King's English, H. W. and F. G. Fowler, eBook 75439](https://www.gutenberg.org/ebooks/75439) | Directly relevant usage, vocabulary, abstract/concrete expression, syntax, relative and conditional clauses, gerunds, comparison, metaphor and stylistic choices. The catalogue identifies the 1924 second edition. | Strongly dated and sometimes prescriptive; includes examples framed as errors. Use as historical evidence of distinctions and usage discussion, not as an unquestioned modern standard. Verify the complete edition, source scan, editorial additions and joint-author rights. |
| [On the Art of Writing, Arthur Quiller-Couch, eBook 17470](https://www.gutenberg.org/ebooks/17470) | Lectures on English rhetoric and style; useful for sustained explanation, literary distinctions and composition. The catalogue identifies Cambridge lectures delivered in 1913–1914. | Historical literary and educational assumptions; assess whether each section contributes language/discourse rather than unrelated literary history. |
| [The Philosophy of Style, Herbert Spencer, eBook 5849](https://www.gutenberg.org/ebooks/5849) | Extended argument about word choice, sentence arrangement, figures, suggestion, variety and the reader's effort in comprehension. | Contains historical psychological and rhetorical claims that should not be treated as modern empirical fact. Its value here is the English discourse and analysis, not automatic acceptance of every proposition. |
| [On the Study of Words, Richard Chenevix Trench, eBook 6480](https://www.gutenberg.org/ebooks/6480) | Lexical meaning, word history, semantic change and distinctions among related expressions. | Etymological and cultural claims need historical scrutiny; avoid treating outdated derivations as reliable present-day facts. Keep review focused on linguistic value and textual fidelity. |
| [Logic: Deductive and Inductive, Carveth Read, eBook 18440](https://www.gutenberg.org/ebooks/18440) | Advanced expository English about propositions, terms, proof, classification, inference and the structure of arguments. | This is the most specialist candidate in the core queue. Keep its contribution capped and limited to language-rich discussion of concepts and arguments; exclude mathematics-heavy or domain-specific passages that do not serve the English objective. |

Possible later or limited supplements—not core admissions—include [How We Think, John Dewey, eBook 37423](https://www.gutenberg.org/ebooks/37423), which is more directly educational/psychological, and [The Game of Logic, Lewis Carroll, eBook 4763](https://www.gutenberg.org/ebooks/4763), which uses accessible prose and formal diagrams but is primarily an introductory logic game. Include either only if a train-only coverage audit identifies a concrete gap and independent scope review finds it proportionate.

### Preliminary author-term indicators for Philippine review

The following death-year screen is a **starting point for a reviewer**, applying the general life-plus-50-year rule in Republic Act No. 8293, sections 213–214. The approximate expiry assumes the named author(s) and ordinary term apply, with the term calculated from 1 January of the year following death. It is not a legal determination for any retained eBook artifact.

| Candidate | Author death evidence | Illustrative ordinary term endpoint under PH life-plus-50 rule | Critical qualification |
|---|---|---|---|
| *The King's English* (#75439) | F. G. Fowler died 1918; H. W. Fowler died 1933. | If treated as a joint work, the last-surviving-author calculation would run to 31 Dec 1983 (term expires 1 Jan 1984). | Confirm the exact 1924 second-edition title page and authorship/edition history. Inspect prefatory matter, changes made for the second edition, quotations, and separately authored material. |
| *On the Art of Writing* (#17470) | Arthur Quiller-Couch died 1944. | 31 Dec 1994 (term expires 1 Jan 1995). | Verify the exact lecture/edition text and any later editorial matter, quotations, or illustrations. |
| *The Philosophy of Style* (#5849) | Herbert Spencer died 1903. | 31 Dec 1953 (term expires 1 Jan 1954). | Inspect quotations and cited extracts from other authors; their rights do not automatically follow Spencer's term. |
| *On the Study of Words* (#6480) | Richard Chenevix Trench died 1886. | 31 Dec 1936 (term expires 1 Jan 1937). | Inspect quotations, cited literary examples, the exact edition, and any editorial additions. |
| *Logic: Deductive and Inductive* (#18440) | Carveth Read died 1931. | 31 Dec 1981 (term expires 1 Jan 1982). | Logic is a specialist subject; consider only language-rich explanatory portions and inspect quoted material and edition provenance. |

The biography dates are supported by:
- [Oxford Dictionary of National Biography: H. W. Fowler](https://academic.oup.com/oxford-dictionary-of-national-biography/reference/63486/reference-article-abstract/580462065) and [English Heritage's H. W. Fowler biography](https://www.english-heritage.org.uk/visit/blue-plaques/henry-watson-fowler/); [Francis George Fowler biographical record](https://www.encyclopedia.com/reference/encyclopedias-almanacs-transcripts-and-maps/fowler-henry-watson).
- [University of Victoria: Arthur Quiller-Couch](https://dvpp.uvic.ca/quil2.html).
- [Oxford Dictionary of National Biography: Herbert Spencer](https://academic.oup.com/oxford-dictionary-of-national-biography/reference/63486/reference-article-abstract/582787423).
- [Westminster Abbey: Richard Chenevix Trench](https://www.westminster-abbey.org/abbey-commemorations/commemorations/richard-chenevix-trench) and [Oxford English Dictionary history project: Trench](https://oed.hertford.ox.ac.uk/whos-who/trench-r-c/).
- [*Nature* obituary: Prof. Carveth Read (1931)](https://www.nature.com/articles/1281067a0).

These sources identify the authors and death dates, not every rights holder in the acquired files.

Even where the underlying authorial work appears to be out of term, separately protected introductions, editorial notes, illustrations, translations, transcriptions, annotations, later additions, and quoted works may carry distinct rights. Project Gutenberg's US public-domain designation is not the basis of this Philippine term screen. A trusted reviewer must examine the exact original artifact, confirm the authorship and edition, identify excluded or separately protected elements, and record an evidence-backed disposition. Do not change any source to approved based on this table.


The current Project Gutenberg records provide useful discovery metadata: for example, The King's English catalogue identifies its authors, 1924 second edition, English language and usage subject; its text contents include vocabulary, concrete and abstract expression, syntax, conditional clauses and stylistic devices. On the Art of Writing is classified under English rhetoric and style. The Philosophy of Style is organized around word use, sentence structure, figures, climax, antithesis and variety. Logic: Deductive and Inductive is explicitly catalogued as a work on logic. These are fit signals, not source-integrity or rights approvals.

### Preliminary content-fit ranking from the primary text structures

This ranking uses the official catalogue metadata and visible title-page, preface, contents and selected text from the official Project Gutenberg reading files. It is a **content-fit ranking for further review**, not a rights decision, a byte acquisition, or approval of any chapter.

| Priority | Work | Directly evidenced language contribution | Selection boundary and review risk |
|---|---|---|---|
| 1 — high | The King's English (#75439), 1924 second edition | Its contents explicitly cover vocabulary (including concrete/abstract expression), syntax (relative clauses, gerunds, subordination and conditionals), rhetoric/metaphor/irony, punctuation, meaning (tautology, redundancy, contradiction, ambiguity) and style. | The preface says the authors used attributed literary and newspaper extracts, and the second edition added or substituted examples. Treat the work as a source of editorial explanation only after each embedded quotation/example is traced; do not automatically ingest quoted newspaper or contemporary literary passages. Its historical prescriptivism and examples of errors require contextual review. |
| 2 — high | The Philosophy of Style (#5849), Herbert Spencer | The contents organize sustained discussion around economy in word choice, sentence construction, figures, suggestion, poetry, climax, antithesis, variety and the ideal writer. The text explicitly explains abstract/concrete wording, clause order, qualification, and how sentence order changes comprehension of connected ideas. | Strongest explicit source sample for concept-rich explanatory prose. It frames its claims in historical "mental energy" terms and includes quotations from other authors; preserve it as historical discourse, not modern cognitive-science authority, and review quotations/edition provenance. |
| 3 — high / complementary | On the Art of Writing (#17470), Arthur Quiller-Couch | Twelve lectures include practice of writing, verse/prose distinction, jargon, difficulty of prose, principles of writing and style. The preface explicitly frames writing as a practiced art and acknowledges that the lectures retain repetitions and arguments left open. | Valuable extended natural lecture prose with argument, qualification and stylistic discussion. Lectures on literary lineage and universities may drift into literary history; select for language/discourse contribution rather than ingesting the entire book by default. Inspect literary quotations and named authorities. |
| 4 — medium / complementary | On the Study of Words (#6480), Richard Chenevix Trench | Seven lectures cover poetry in words, morality/history in words, new words, distinctions among words and the schoolmaster's use of words; the catalogue classifies the work under English etymology and semantics. | Direct lexical-semantic contribution, but etymological/historical claims can be obsolete or disputed, and moral/historical discussions are not automatically language-only. Review claims and quoted sources passage by passage. |
| 5 — limited supplement | Logic: Deductive and Inductive (#18440), Carveth Read | The catalogue and opening summary identify definitions of propositions/terms, classification, proof and inference. | Specialist logic rather than general English competence. Do not use as a core source or bulk corpus component. Consider only selected prose that contributes natural argument explanation and concept distinctions, after scope review. |

**Practical sourcing order:** inspect the exact official #75439 and #5849 artifacts first, then #17470, then #6480. Keep #18440 deferred as a limited supplement. The first two offer the most direct overlap with language, meaning and composition; this reduces the risk of letting formal-logic vocabulary dominate the foundation.

**Important quotation boundary:** The King's English preface explicitly explains that many examples are attributed to authors or newspapers and that the second edition has added/substituted examples. The Philosophy of Style also quotes literary and critical authorities. Even when the principal author's term appears expired under a preliminary local-law calculation, embedded quotations, periodical extracts, later editorial material and transcription contributions must be examined independently. A source's overall author death date cannot clear every included passage.


## 7. Acquisition and rights protocol

Use Project Gutenberg's published robot-access instructions for automated retrieval of specific eBooks and its official mirroring instructions for bulk or repeatable acquisition. Prefer its official downloadable plain-text artifact or official mirror rather than third-party GitHub mirrors. Capture the exact URL, edition/catalogue metadata, retrieval timestamp, response metadata where available, exact original bytes, byte count and SHA-256 before normalization. Preserve the acquired original under the v1 retention rules.

Project Gutenberg explains that its catalogue and files can change and that users outside the United States must check their own country's law. See:
- https://www.gutenberg.org/policy/robot_access.html
- https://www.gutenberg.org/help/mirroring.html
- https://www.gutenberg.org/policy/license.html

For Philippine review, Republic Act No. 8293, section 213.1 sets the general life-of-author-plus-50-year term; section 213.2 addresses joint authorship by reference to the last surviving author; section 214 specifies how the term is calculated. These provisions are a starting point for a qualified, work-specific review—not a legal determination for any listed candidate. Check the exact edition and any later editorial material, illustrations, introductions, notes, translation, source transcription and redistribution rights. Keep every source at \`review_required\` until a trusted independent reviewer records the evidence and decision. Do not infer approval from a Project Gutenberg label or author-death date alone.

## 8. Coverage audit and v1 compatibility

The v1 source/document/example schemas do not currently define curriculum tags or a curriculum-profile field. Do not add unrecognized properties to JSONL records or modify the approved wire contract informally. For a candidate handoff, identify this profile by ID and link in the human-readable review packet; keep a separate reviewer coverage worksheet if necessary. If machine-readable profile linkage becomes necessary, version the schema and validator deliberately, add fixtures and regression tests, and preserve compatibility with existing candidate data.

The coverage audit is for human review and corpus selection only. It must not:
- become extra model input or a supervised target;
- be used to generate or rewrite source text;
- imply knowledge or reasoning has been learned;
- access sealed-test text to tune train coverage or source selection.

## 9. Current candidate disposition

The repository's existing ten-source English foundation is still an unapproved candidate assembled under the earlier broad literary/expressive scope. Its official validator result of \`ready_for_review\` establishes schema, reference, hash, split and byte-range consistency; it does not establish advanced-English curriculum coverage, source rights, or human scope approval. Its source provenance and identifier defects remain documented in the candidate source audit and review issue.

Do not silently retrofit this profile onto the existing examples, approve their scope, generate exports, fit the tokenizer, import the data or train Ethos. First review the current candidate against the new profile using train-only coverage assessment, resolve source identity/provenance and rights, and decide whether to repair it or construct a better candidate. Preserve sealed-test isolation and all existing model/brain state.