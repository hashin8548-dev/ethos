from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
sys.path.insert(0, str(TOOLS_DIR))

import validate_foundation as foundation  # noqa: E402


SCHEMA_DIR = REPO_ROOT / "spec" / "brain" / "v1" / "schemas"
FIXTURE_DIR = REPO_ROOT / "spec" / "brain" / "v1" / "fixtures"


class StrictEncodingTests(unittest.TestCase):
    def test_duplicate_json_keys_rejected(self) -> None:
        with self.assertRaises(foundation.DataFormatError):
            foundation.strict_json_loads(b'{"a":1,"a":2}')

    def test_non_finite_numbers_rejected(self) -> None:
        with self.assertRaises(foundation.DataFormatError):
            foundation.strict_json_loads(b'{"value":NaN}')

    def test_bom_rejected(self) -> None:
        with self.assertRaises(foundation.DataFormatError):
            foundation.strict_json_loads(b'\xef\xbb\xbf{"ok":true}')

    def test_jsonl_requires_final_lf(self) -> None:
        with self.assertRaises(foundation.DataFormatError):
            foundation.strict_jsonl_loads(b'{"x":1}', "fixture.jsonl")

    def test_jsonl_rejects_blank_rows(self) -> None:
        with self.assertRaises(foundation.DataFormatError):
            foundation.strict_jsonl_loads(b'{"x":1}\n\n', "fixture.jsonl")

    def test_jsonl_requires_object_rows(self) -> None:
        with self.assertRaises(foundation.DataFormatError):
            foundation.strict_jsonl_loads(b'[1,2]\n', "fixture.jsonl")


class SplitAndPathTests(unittest.TestCase):
    def test_source_split_known_vectors(self) -> None:
        salt = "ethos-english-foundation-v1"
        self.assertEqual(
            foundation.expected_source_split("src_example_0001", salt, 9000, 9500),
            "test",
        )
        self.assertEqual(
            foundation.expected_source_split("src_000001", salt, 9000, 9500),
            "validation",
        )
        self.assertEqual(
            foundation.expected_source_split("src_test_0001", salt, 9000, 9500),
            "train",
        )

    def test_invalid_cutoffs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            foundation.expected_source_split("src_1", "salt", 9500, 9000)

    def test_noncanonical_path_separators_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaises(foundation.DataFormatError):
                foundation._safe_path(root, "folder//file.jsonl")

    def test_path_traversal_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "safe.txt").write_text("ok", encoding="utf-8")
            with self.assertRaises(foundation.DataFormatError):
                foundation._safe_path(root, "../escape.txt")

    def test_symlink_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            outside = root.parent / (root.name + "-outside.txt")
            outside.write_text("no", encoding="utf-8")
            try:
                (root / "alias.txt").symlink_to(outside)
                with self.assertRaises(foundation.DataFormatError):
                    foundation._safe_path(root, "alias.txt")
            finally:
                outside.unlink(missing_ok=True)


class SchemaTests(unittest.TestCase):
    def test_all_schemas_are_valid_draft_2020_12(self) -> None:
        for name in foundation.SCHEMA_FILES:
            with self.subTest(schema=name):
                foundation._load_schema(SCHEMA_DIR, name)

    def test_all_fixtures_validate_against_their_schemas(self) -> None:
        mapping = {
            "manifest": "manifest.example.json",
            "source": "source.example.json",
            "document": "document.example.json",
            "example": "example.example.json",
            "readiness": "readiness-report.example.json",
            "duplicate": "duplicate-report.example.json",
            "exclusion": "exclusion-report.example.json",
        }
        for schema_name, fixture_name in mapping.items():
            with self.subTest(fixture=fixture_name):
                _, validator = foundation._load_schema(SCHEMA_DIR, schema_name)
                instance = foundation.strict_json_loads(
                    (FIXTURE_DIR / fixture_name).read_bytes(),
                    fixture_name,
                )
                errors = list(validator.iter_errors(instance))
                self.assertEqual(errors, [], "\n".join(error.message for error in errors))


    def test_same_split_exact_duplicates_require_one_canonical(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            audit = foundation.Audit(Path(temp), SCHEMA_DIR, trusted={})
            digest = "a" * 64
            audit.source_by_id["src_a"] = {"source_id": "src_a", "split": "train"}
            audit.document_by_id = {
                "doc_a": {
                    "source_id": "src_a",
                    "content_sha256": digest,
                    "duplicate_review": {"status": "unique", "canonical_document_id": None},
                },
                "doc_b": {
                    "source_id": "src_a",
                    "content_sha256": digest,
                    "duplicate_review": {"status": "unique", "canonical_document_id": None},
                },
            }
            audit.check_exact_duplicate_leakage()
            self.assertIn(
                "EXACT_DUPLICATE_DISPOSITION_INVALID",
                {issue["code"] for issue in audit.errors},
            )

    def test_same_split_exact_duplicate_with_canonical_is_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            audit = foundation.Audit(Path(temp), SCHEMA_DIR, trusted={})
            digest = "b" * 64
            audit.source_by_id["src_a"] = {"source_id": "src_a", "split": "train"}
            audit.document_by_id = {
                "doc_a": {
                    "source_id": "src_a",
                    "content_sha256": digest,
                    "duplicate_review": {"status": "unique", "canonical_document_id": None},
                },
                "doc_b": {
                    "source_id": "src_a",
                    "content_sha256": digest,
                    "duplicate_review": {"status": "duplicate", "canonical_document_id": "doc_a"},
                },
            }
            audit.check_exact_duplicate_leakage()
            self.assertEqual(audit.errors, [])

class ExportTests(unittest.TestCase):
    def test_export_is_deterministic_and_indexes_byte_offsets(self) -> None:
        trusted = {
            "rights-reviewer": {"rights"},
            "document-reviewer": {"document"},
            "scope-reviewer": {"scope"},
            "duplicate-reviewer": {"duplicate"},
            "example-reviewer": {"example"},
        }
        with tempfile.TemporaryDirectory() as temp:
            audit = foundation.Audit(Path(temp), SCHEMA_DIR, trusted)
            content = "Hi, 世界!\n"
            encoded = content.encode("utf-8")
            start = len("Hi, ".encode("utf-8"))
            end = len(encoded)
            piece = encoded[start:end]
            source = {
                "source_id": "src_1",
                "split": "train",
                "rights_review": {"status": "approved", "reviewer_id": "rights-reviewer"},
            }
            document = {
                "document_id": "doc_1",
                "source_id": "src_1",
                "content": content,
                "review": {"status": "approved", "reviewer_id": "document-reviewer"},
                "scope_review": {"status": "in_scope", "reviewer_id": "scope-reviewer"},
                "duplicate_review": {"status": "unique", "reviewer_id": "duplicate-reviewer"},
            }
            example = {
                "example_id": "ex_1",
                "document_id": "doc_1",
                "source_id": "src_1",
                "split": "train",
                "sequence_index": 0,
                "start_byte": start,
                "end_byte": end,
                "text_sha256": foundation.sha256_bytes(piece),
                "quality_review": {"status": "approved", "reviewer_id": "example-reviewer"},
            }
            audit.source_by_id["src_1"] = source
            audit.document_by_id["doc_1"] = document
            audit.example_rows = [example]
            first = audit.export_payloads()
            second = audit.export_payloads()
            self.assertEqual(first, second)
            train_text, train_index = first["train"]
            self.assertEqual(train_text, piece)
            index = json.loads(train_index.decode("utf-8"))
            self.assertEqual(index["export_start_byte"], 0)
            self.assertEqual(index["export_end_byte"], len(piece))
            self.assertEqual(first["validation"], (b"", b""))
            self.assertEqual(first["test"], (b"", b""))


def make_candidate_dataset(root: Path, corrupt_utf8_offset: bool = False, approved: bool = False) -> None:
    root.mkdir(parents=True, exist_ok=True)
    sources = []
    documents = []
    examples_by_split = {split: [] for split in foundation.SPLITS}
    for index, source_id in enumerate(("src_test_0001", "src_000001", "src_example_0001")):
        split = foundation.expected_source_split(source_id, "ethos-english-foundation-v1", 9000, 9500)
        sources.append({
            "schema_version": 1,
            "source_id": source_id,
            "title": f"Example source {index}",
            "creator": "Example Author",
            "origin": {
                "kind": "url",
                "locator": f"https://example.test/source-{index}",
                "retrieved_at": "2026-12-04T00:00:00Z",
            },
            "language": "en",
            "license": {
                "identifier": "CC0-1.0" if approved else "UNKNOWN",
                "url": None,
                "terms_summary": "Test-only rights assertion." if approved else "Candidate fixture; rights review is pending.",
            },
            "rights_review": {
                "status": "approved" if approved else "review_required",
                "reviewer_id": "reviewer-rights" if approved else None,
                "reviewed_at": "2026-12-04T00:00:00Z" if approved else None,
                "evidence": "Test-only independent rights review." if approved else "",
            },
            "original_sha256": "0" * 64,
            "original_artifact": {
                "retained": False,
                "relative_path": None,
                "media_type": None,
                "byte_count": None,
            },
            "split": split,
            "notes": "Temporary integration-test source.",
        })
        document_id = f"doc_test_{index}"
        content = f"éclair language sample {index}."
        encoded = content.encode("utf-8")
        documents.append({
            "schema_version": 1,
            "document_id": document_id,
            "source_id": source_id,
            "title": f"Example document {index}",
            "language": "en",
            "genre": "prose",
            "content": content,
            "normalization": {
                "encoding": "UTF-8",
                "unicode_normalization": "NFC",
                "line_ending": "LF",
                "transformations": [],
            },
            "content_sha256": foundation.sha256_bytes(encoded),
            "review": {
                "status": "approved" if approved else "candidate",
                "reviewer_id": "reviewer-document" if approved else None,
                "reviewed_at": "2026-12-04T00:00:00Z" if approved else None,
                "notes": "Test-only independent document review." if approved else "Candidate fixture.",
            },
            "scope_review": {
                "status": "in_scope" if approved else "review_required",
                "reviewer_id": "reviewer-scope" if approved else None,
                "reviewed_at": "2026-12-04T00:00:00Z" if approved else None,
                "rationale": "Ordinary English-language prose." if approved else "Candidate fixture.",
            },
            "duplicate_review": {
                "status": "unique" if approved else "review_required",
                "duplicate_kind": None,
                "canonical_document_id": None,
                "reviewer_id": "reviewer-duplicate" if approved else None,
                "reviewed_at": "2026-12-04T00:00:00Z" if approved else None,
            },
        })
        start = 1 if corrupt_utf8_offset and index == 0 else 0
        examples_by_split[split].append({
            "schema_version": 1,
            "example_id": f"ex_test_{index}",
            "document_id": document_id,
            "source_id": source_id,
            "split": split,
            "sequence_index": 0,
            "start_byte": start,
            "end_byte": len(encoded),
            "language": "en",
            "genre": "prose",
            "text_sha256": foundation.sha256_bytes(encoded[start:]),
            "quality_review": {
                "status": "approved" if approved else "candidate",
                "reviewer_id": "reviewer-example" if approved else None,
                "reviewed_at": "2026-12-04T00:00:00Z" if approved else None,
                "notes": "Test-only independent example review." if approved else "Candidate fixture.",
            },
        })

    def write_shard(relative: str, rows: list[dict]) -> dict:
        data = foundation._jsonl_dump(rows)
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return {
            "path": relative,
            "record_count": len(rows),
            "byte_count": len(data),
            "sha256": foundation.sha256_bytes(data),
        }

    source_shard = write_shard("sources/00000.jsonl", sources)
    document_shard = write_shard("documents/00000.jsonl", documents)
    example_shards = []
    for split in foundation.SPLITS:
        shard = write_shard(f"examples/{split}/00000.jsonl", examples_by_split[split])
        shard["split"] = split
        example_shards.append(shard)

    manifest = {
        "schema_version": 1,
        "foundation_id": "english-foundation-v1",
        "status": "approved" if approved else "candidate",
        "scope": "english-language",
        "objective": "Acquire English-language competence.",
        "format": {
            "record_format": "jsonl",
            "encoding": "UTF-8",
            "unicode_normalization": "NFC",
            "line_ending": "LF",
            "bom": False,
        },
        "policy": {
            "human_authored_only": True,
            "synthetic_general_llm_text": False,
            "pretrained_model_artifacts": False,
            "private_personal_data": False,
            "specialist_domain_curriculum": False,
        },
        "split_policy": {
            "strategy": "source-disjoint",
            "algorithm": "sha256-bucket-v1",
            "salt": "ethos-english-foundation-v1",
            "bucket_count": 10000,
            "train_end_exclusive": 9000,
            "validation_end_exclusive": 9500,
        },
        "shards": {
            "source_shards": [source_shard],
            "document_shards": [document_shard],
            "example_shards": example_shards,
        },
        "counts": {
            "sources": len(sources),
            "documents": len(documents),
            "examples": sum(len(rows) for rows in examples_by_split.values()),
            "normalized_text_bytes": sum(len(row["content"].encode("utf-8")) for row in documents),
        },
        "approval": {
            "status": "approved" if approved else "not_reviewed",
            "reviewer_id": "reviewer-manifest" if approved else None,
            "reviewed_at": "2026-12-04T00:00:00Z" if approved else None,
            "evidence": "Test-only independent manifest approval." if approved else "",
        },
    }
    (root / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    reports = root / "reports"
    reports.mkdir(exist_ok=True)
    (reports / "duplicates.jsonl").write_bytes(b"")
    (reports / "exclusions.jsonl").write_bytes(b"")


class DatasetIntegrationTests(unittest.TestCase):
    def test_candidate_dataset_passes_structure_but_remains_unapproved(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "foundation" / "v1"
            make_candidate_dataset(root)
            audit = foundation.Audit(root, SCHEMA_DIR, trusted={})
            report = audit.run(write_exports=False)
            self.assertEqual(report["result"], "ready_for_review")
            self.assertEqual(report["errors"], [])
            self.assertGreater(report["counts"]["warnings"], 0)
            self.assertEqual(report["counts"]["sources"], 3)
            self.assertEqual(report["counts"]["documents"], 3)
            self.assertEqual(report["counts"]["examples"], 3)

    def test_candidate_dataset_cannot_write_training_exports(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "foundation" / "v1"
            make_candidate_dataset(root)
            audit = foundation.Audit(root, SCHEMA_DIR, trusted={})
            report = audit.run(write_exports=True)
            self.assertEqual(report["result"], "ready_for_review")
            self.assertIn("EXPORT_WRITE_BLOCKED", {item["code"] for item in report["warnings"]})
            for split in foundation.SPLITS:
                export = root / "exports" / "byte-v1" / f"{split}.txt"
                index = root / "exports" / "byte-v1" / f"{split}.index.jsonl"
                self.assertFalse(export.exists())
                self.assertFalse(index.exists())

    def test_independently_approved_dataset_generates_three_exports(self) -> None:
        trusted = {
            "reviewer-rights": {"rights"},
            "reviewer-document": {"document"},
            "reviewer-scope": {"scope"},
            "reviewer-duplicate": {"duplicate"},
            "reviewer-example": {"example"},
            "reviewer-manifest": {"manifest"},
        }
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "foundation" / "v1"
            make_candidate_dataset(root, approved=True)
            audit = foundation.Audit(root, SCHEMA_DIR, trusted=trusted)
            report = audit.run(write_exports=True)
            self.assertEqual(report["result"], "approved")
            self.assertEqual(report["errors"], [])
            self.assertEqual(len(report["artifacts"]), 6)
            for split in foundation.SPLITS:
                export = root / "exports" / "byte-v1" / f"{split}.txt"
                index = root / "exports" / "byte-v1" / f"{split}.index.jsonl"
                self.assertTrue(export.is_file())
                self.assertTrue(index.is_file())
                self.assertGreater(export.stat().st_size, 0)
                self.assertGreater(index.stat().st_size, 0)

    def test_utf8_codepoint_boundary_violation_blocks_dataset(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "foundation" / "v1"
            make_candidate_dataset(root, corrupt_utf8_offset=True)
            audit = foundation.Audit(root, SCHEMA_DIR, trusted={})
            report = audit.run(write_exports=False)
            self.assertEqual(report["result"], "blocked")
            self.assertIn(
                "EXAMPLE_SPLITS_UTF8_CODEPOINT",
                {issue["code"] for issue in report["errors"]},
            )


if __name__ == "__main__":
    unittest.main()
