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
