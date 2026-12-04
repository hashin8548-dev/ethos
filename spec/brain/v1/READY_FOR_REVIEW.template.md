# Foundation v1 — producer handoff

**Dataset ID:**  
**Producer / agent:**  
**Prepared at (UTC):**  
**Manifest path:** `foundation/v1/manifest.json`  
**Status:** `candidate` (producer must not self-approve)

## Inventory

| Record | Count | Shards | Bytes |
|---|---:|---:|---:|
| Sources |  |  |  |
| Documents |  |  |  |
| Examples |  |  |  |
| Normalized text | — | — |  |

## Scope and provenance

- [ ] All source records include an origin locator and retrieval timestamp.
- [ ] Original source artifact hashes were computed from exact bytes.
- [ ] License/rights evidence is attached or linked for every source.
- [ ] Unknown or ambiguous rights remain `review_required`.
- [ ] Documents are original human-authored English; no general-purpose LLM-generated, rewritten, or distilled text was used.
- [ ] Material is general English-language content, not a specialist-domain curriculum.
- [ ] No private/personal data was included.

## Integrity and splits

- [ ] All JSONL files are UTF-8 without BOM, LF-terminated, and parse strictly.
- [ ] All record IDs are unique and all references resolve.
- [ ] Content and shard SHA-256 hashes were recomputed.
- [ ] Source-level split assignment matches `sha256-bucket-v1`.
- [ ] Every document/example inherits its source split.
- [ ] Exact and near duplicates were checked before approval; cross-split leakage is absent.
- [ ] Test split is sealed and has not been used for training or model selection.

## Reports and remaining issues

- [ ] `reports/duplicates.jsonl` is present.
- [ ] `reports/exclusions.jsonl` is present.
- [ ] `reports/readiness.json` records validator version, checks, errors, and warnings.
- [ ] Shard paths, counts, byte counts, and hashes match the manifest.

**Known limitations / unresolved items:**

**Requested reviewer action:**

Do not set record or manifest approval fields. Independent review and the runtime importer are separate gates.
