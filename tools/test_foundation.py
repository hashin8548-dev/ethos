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


if __name__ == "__main__":
    unittest.main()
