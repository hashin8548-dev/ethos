# Source acquisition audit

Captured originals are exact UTF-8 text files retrieved from pinned third-party GitHub repository snapshots. SHA-256 and byte count refer to the exact mirror file preserved under `sources/raw/`, not a byte-verified download from the official Project Gutenberg host.

| Source ID | Work | PG ID | Split | Raw bytes | Raw SHA-256 |
|---|---|---:|---|---:|---|
| src_pg_000011 | Alice's Adventures in Wonderland | 11 | train | 174311 | 01b38ea4c710a84bc18d0bd41271a5a1a92b94e97b2812f4dece97d4a694725e |
| src_pg_000016 | Peter Pan | 16 | validation | 288760 | 99cabfc4a63d2416680dbe2e20be00ac4ee3ea9388f984652fa18bd64aab96cf |
| src_pg_000035 | The Time Machine | 35 | test | 204357 | 531e11d1185ca4a86cb7acf60fd45943c1591945aea40f4f1c1ea577dfd6e2d9 |
| src_pg_000043 | The Strange Case of Dr. Jekyll and Mr. Hyde | 43 | train | 163753 | a3c79809cb81346030c11aa7ef71963f3041367f50dfee4bdc26927c06658908 |
| src_pg_000046 | A Christmas Carol | 46 | train | 162383 | 44b8f1b6ba7f1963ea8f30275aee51286df991098e8e8ee6860837efa3f160f8 |
| src_pg_000289 | The Wind in the Willows | 289 | train | 348803 | d433649b307638e69a8d3dc6276da15af4c3718df7be6002eadbdc3227271708 |
| src_pg_000844 | The Importance of Being Earnest | 844 | train | 142384 | a252ddf108cc24f2b1ad7c412c20464ef3ed75d8ff27e5b873b9b8f8ace742c9 |
| src_pg_001065 | The Raven | 1065 | train | 27284 | 5818a7d577306f6ec67bb48f9cffc774f205219fb74fb7a949befcb8043075f8 |
| src_pg_001952 | The Yellow Wallpaper | 1952 | train | 52571 | 94506eef155a1207ee2a6d0cd97e56d94ec7267839c5d31597dcd4d754f088bf |
| src_pg_002945 | Essays: Second Series | 2945 | train | 347343 | f6ced10f7f9616e84e8691c4e45ef72d62b4de53871f1015e7f77d17dae51527 |

## Official mirror comparison sample

The official Project Gutenberg-hosted mirror index for eBook #11 lists `https://gutenberg.pglaf.org/1/11/11-0.txt` at **151,191 bytes** (directory entry dated 2025-06-27). The retained candidate raw artifact `sources/raw/src_pg_000011.txt` is **174,311 bytes**. The file sizes differ by 23,120 bytes, so this candidate artifact is **not byte-identical** to that currently listed official mirror file. The official mirror page begins with `*** START OF THE PROJECT GUTENBERG EBOOK 11 ***`; the candidate third-party mirror begins with a full title/preamble/license block. This is a concrete source-version/wrapper discrepancy, not a legal conclusion. The captured hash remains correct only for the retained third-party mirror bytes. Reviewer must reconcile content/version and choose an authoritative source before approval.

Sources: [official mirror directory entry](https://gutenberg.pglaf.org/1/11/) and [official mirror text](https://gutenberg.pglaf.org/1/11/11-0.txt).


- Rights review: 10 `review_required`; none approved or rejected.
- Project Gutenberg's U.S.-public-domain framing is not treated as worldwide clearance. Philippine territorial status, author death dates, edition provenance and mirror redistribution rights require independent review.
- A Christmas Carol (eBook #46) mirror omits the usual Project Gutenberg start/license preamble; raw bytes are retained but provenance evidence is weaker.
- No private/personal data or LLM-generated/rewritten training text was intentionally included.

## Duplicate screen

- Exact normalized-document SHA-256 matches: 0.
- Five-word-shingle 64-bit SimHash candidates at similarity >= 0.90: 0.
- This is an automated producer-side screen only. All document duplicate-review fields remain `review_required`.

## Additional official-source version and identifier findings

The following checks were made against the retained raw-file headers and current Project Gutenberg catalogue or official PGLAF mirror listings on 2026-12-04. A byte-count difference proves only that two files are not byte-identical; it does not establish that the literary body text differs. Catalogue date/version mismatches are review signals, not byte comparisons.

### Further official mirror size mismatches

| eBook | Retained candidate file | Official PGLAF listing | Difference | Finding |
|---:|---:|---:|---:|---|
| 11 | 174,311 bytes | 151,191 bytes (11-0.txt, listing dated 2025-06-27) | 23,120 bytes | Not byte-identical; already recorded above. |
| 16 | 288,760 bytes | 262,846 bytes (16-0.txt, listing dated 2025-10-11) | 25,914 bytes | Not byte-identical. Candidate header says last updated 2021-02-15; current catalogue says last updated 2025-10-11. |
| 46 | 162,383 bytes | 181,890 bytes (46-0.txt, listing dated 2021-11-13) | 19,507 bytes | Not byte-identical. The retained candidate starts at the work's title and omits the standard Project Gutenberg preamble; the official file contains the preamble and start marker. |

Official directory/file references:
- #11: https://gutenberg.pglaf.org/1/11/ and https://gutenberg.pglaf.org/1/11/11-0.txt
- #16: https://gutenberg.pglaf.org/1/16/ and https://gutenberg.pglaf.org/1/16/16-0.txt
- #46: https://gutenberg.pglaf.org/4/46/ and https://gutenberg.pglaf.org/4/46/46-0.txt

The exact retained hashes remain valid for the third-party mirror artifacts only. No complete body-text diff or official-file SHA-256 comparison was performed for these sources.

### eBook identifier mismatch: retained #27805 is recorded as #289

The candidate record src_pg_000289 and its path sources/raw/src_pg_000289.txt are attributed to Project Gutenberg eBook #289. However, the retained raw file's own header identifies The Wind in the Willows, release date January 14, 2009, eBook #27805, and illustrator Paul Bransom. The official #289 catalogue says there is an improved edition at eBook #27805; the #27805 catalogue metadata matches the retained file's header. This is an identifier/source-record mismatch, not merely a header-size discrepancy. The source record, manifest references and split must remain unapproved until an independent reviewer decides whether to replace the raw source with the actual #289 text or deliberately re-key the corpus entry to #27805 and recompute dependent IDs, provenance, documents and examples. Do not perform that migration as a review shortcut.

Catalogue references:
- https://www.gutenberg.org/ebooks/289
- https://www.gutenberg.org/ebooks/27805

### Additional catalogue metadata discrepancies to reconcile

The retained third-party headers do not consistently reflect the current official catalogue metadata:

| eBook | Retained raw header | Current official catalogue observation | Review implication |
|---:|---|---|---|
| 16 | Last updated 2021-02-15 | Last updated 2025-10-11 | Version is stale relative to current official edition. |
| 35 | Last updated 2020-10-22 | Last updated 2026-06-16 | Version is stale relative to current official edition. |
| 43 | Last updated 2023-05-22 | Last updated 2026-05-12 | Version is stale relative to current official edition. |
| 844 | Release date 2006-08-29 | Catalogue release date 1997-03-01 | Release metadata conflicts; establish which official text and edition the mirror represents. |
| 1065 | Last updated 2024-10-29 | Last updated 2026-09-30 | Version is stale relative to current official catalogue. |
| 1952 | Last updated 2021-01-04 | Last updated 2026-09-16 | Version is stale relative to current official edition. |
| 2945 | Last updated 2008-12-01 | Last updated 2013-02-01 | Version is stale relative to current official edition. |

These date observations are not proof of body-text differences, and no byte-level official comparison is claimed for #35, #43, #844, #1065, #1952 or #2945. The reviewer must compare the exact official file to the retained artifact and determine whether any discrepancy is limited to wrappers/metadata or changes the work, edition, transcription or scope.

### Review disposition

- Keep all ten source rights statuses at review_required; no source, document, example or manifest approval is implied by this audit.
- Treat #11, #16 and #46 as confirmed non-byte-identical to the currently listed official PGLAF files.
- Treat #289/#27805 as a blocking source-identifier mismatch requiring an explicit independent disposition and, if re-keyed, a fully traceable corpus migration.
- Reconcile the official current version and exact file for every remaining source; update source provenance only after the authoritative artifact has been captured and hash-verified.
- No retained raw source, source record, document, example, split, manifest, approval status, export, tokenizer or model state was modified by this audit.

### Downstream corpus lineage affected by the #289/#27805 mismatch

A direct parse of the current committed document and all three example shards shows the identifier defect propagates into the candidate records:

- One normalized document: doc_pg_000289_001, with source_id src_pg_000289.
- Forty-two examples reference that document/source. All 42 are assigned to train; none are in validation or test.
- All 42 example-quality reviews remain candidate/pending, not approved.
- The document shard and example shards parse as JSONL; this check confirms reference lineage, not that the source identifier is accurate or that the underlying edition is suitable.

If the source is replaced or re-keyed, the reviewer/producer must regenerate and validate the source record, raw provenance/hash, document and normalized hash, all 42 example spans/hashes/IDs, and any affected shard hashes/counts and split derivations. Keep these records unapproved until that reconciliation is complete.
