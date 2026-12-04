#!/usr/bin/env python3
"""Audit and export an Ethos English foundation v1 dataset.

This is data-validation infrastructure. It never loads a model or mutates
model, optimizer, checkpoint, experience, or neural-memory state.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import unicodedata
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

try:
    from jsonschema import Draft202012Validator, FormatChecker
    from jsonschema.exceptions import SchemaError
except ImportError as exc:  # pragma: no cover - exercised by CLI install check
    raise SystemExit(
        "Missing dependency. Install with: "
        "python -m pip install -r tools/requirements.txt"
    ) from exc


VERSION = "0.1.0"
SCHEMA_DIR = Path(__file__).resolve().parents[1] / "spec" / "brain" / "v1" / "schemas"
SCHEMA_FILES = {
    "manifest": "brain-manifest.schema.json",
    "source": "source.schema.json",
    "document": "document.schema.json",
    "example": "example.schema.json",
    "readiness": "readiness-report.schema.json",
    "duplicate": "duplicate-report.schema.json",
    "exclusion": "exclusion-report.schema.json",
}
SPLITS = ("train", "validation", "test")
REVIEW_ROLES = ("rights", "document", "scope", "duplicate", "example", "manifest")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class DataFormatError(ValueError):
    """Raised when bytes do not conform to the strict on-disk format."""


class DuplicateKeyError(DataFormatError):
    """Raised for a JSON object containing a duplicate key."""


def _object_no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError(f"duplicate JSON object key: {key!r}")
        result[key] = value
    return result


def _reject_nonfinite(value: str) -> None:
    raise DataFormatError(f"non-standard JSON numeric constant: {value}")


def strict_json_loads(raw: bytes, label: str = "<bytes>") -> Any:
    if raw.startswith(b"\xef\xbb\xbf"):
        raise DataFormatError(f"{label}: UTF-8 BOM is forbidden")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise DataFormatError(f"{label}: invalid UTF-8: {exc}") from exc
    try:
        return json.loads(
            text,
            object_pairs_hook=_object_no_duplicate_keys,
            parse_constant=_reject_nonfinite,
        )
    except (json.JSONDecodeError, DuplicateKeyError, DataFormatError) as exc:
        raise DataFormatError(f"{label}: {exc}") from exc


def strict_jsonl_loads(raw: bytes, label: str, allow_empty: bool = False) -> list[dict[str, Any]]:
    if raw.startswith(b"\xef\xbb\xbf"):
        raise DataFormatError(f"{label}: UTF-8 BOM is forbidden")
    try:
        raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise DataFormatError(f"{label}: invalid UTF-8: {exc}") from exc
    if b"\r" in raw:
        raise DataFormatError(f"{label}: CR/CRLF line endings are forbidden; use LF")
    if not raw:
        if allow_empty:
            return []
        raise DataFormatError(f"{label}: empty JSONL shard is forbidden")
    if not raw.endswith(b"\n"):
        raise DataFormatError(f"{label}: JSONL file must end with LF")
    rows: list[dict[str, Any]] = []
    for line_number, line in enumerate(raw[:-1].split(b"\n"), start=1):
        if not line:
            raise DataFormatError(f"{label}:{line_number}: blank JSONL line")
        value = strict_json_loads(line, f"{label}:{line_number}")
        if not isinstance(value, dict):
            raise DataFormatError(f"{label}:{line_number}: each JSONL row must be an object")
        rows.append(value)
    return rows


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def expected_source_split(source_id: str, salt: str, train_end: int, validation_end: int) -> str:
    """Return the v1 split: SHA256(salt + NUL + source_id), first 8 bytes BE."""
    if not (0 < train_end < validation_end < 10000):
        raise ValueError("split cutoffs must satisfy 0 < train < validation < 10000")
    digest = hashlib.sha256((salt + "\0" + source_id).encode("utf-8")).digest()
    bucket = int.from_bytes(digest[:8], byteorder="big", signed=False) % 10000
    if bucket < train_end:
        return "train"
    if bucket < validation_end:
        return "validation"
    return "test"


def _safe_path(root: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not relative:
        raise DataFormatError("empty path is forbidden")
    if "\\" in relative:
        raise DataFormatError(f"backslash path separator is forbidden: {relative!r}")
    pure = PurePosixPath(relative)
    if pure.is_absolute() or pure.as_posix() != relative or any(part in ("", ".", "..") for part in pure.parts):
        raise DataFormatError(f"path must be relative and traversal-free: {relative!r}")
    root_real = root.resolve(strict=True)
    candidate = root.joinpath(*pure.parts)
    current = root
    for part in pure.parts:
        current = current / part
        if current.is_symlink():
            raise DataFormatError(f"symlinks are forbidden in dataset paths: {relative!r}")
    resolved = candidate.resolve(strict=True)
    try:
        resolved.relative_to(root_real)
    except ValueError as exc:
        raise DataFormatError(f"path escapes dataset root: {relative!r}") from exc
    if not resolved.is_file():
        raise DataFormatError(f"dataset path is not a file: {relative!r}")
    return resolved


def _safe_write(root: Path, relative: str, data: bytes) -> Path:
    if not relative or "\\" in relative:
        raise DataFormatError(f"invalid output path: {relative!r}")
    pure = PurePosixPath(relative)
    if pure.is_absolute() or pure.as_posix() != relative or any(part in ("", ".", "..") for part in pure.parts):
        raise DataFormatError(f"output path must be relative and traversal-free: {relative!r}")
    root_real = root.resolve(strict=True)
    parent = root
    for part in pure.parts[:-1]:
        parent = parent / part
        if parent.is_symlink():
            raise DataFormatError(f"symlink directory forbidden in output path: {relative!r}")
        parent.mkdir(exist_ok=True)
    parent_real = parent.resolve(strict=True)
    try:
        parent_real.relative_to(root_real)
    except ValueError as exc:
        raise DataFormatError(f"output path escapes dataset root: {relative!r}") from exc
    destination = parent / pure.parts[-1]
    if destination.is_symlink():
        raise DataFormatError(f"symlink file forbidden in output path: {relative!r}")
    fd, temp_name = tempfile.mkstemp(prefix=f".{destination.name}.", suffix=".tmp", dir=parent_real)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, destination)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise
    return destination


def _load_schema(schema_dir: Path, name: str) -> tuple[dict[str, Any], Draft202012Validator]:
    schema_path = schema_dir / SCHEMA_FILES[name]
    raw = schema_path.read_bytes()
    schema = strict_json_loads(raw, str(schema_path))
    if not isinstance(schema, dict):
        raise DataFormatError(f"{schema_path}: schema root must be an object")
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        raise DataFormatError(f"{schema_path}: schema must explicitly declare Draft 2020-12")
    Draft202012Validator.check_schema(schema)
    return schema, Draft202012Validator(schema, format_checker=FormatChecker())


def _schema_errors(
    validator: Draft202012Validator,
    instance: Any,
    label: str,
) -> list[str]:
    errors = []
    for error in sorted(validator.iter_errors(instance), key=lambda e: (list(map(str, e.absolute_path)), e.message)):
        location = "/".join(str(part) for part in error.absolute_path) or "$"
        errors.append(f"{label} at {location}: {error.message}")
    return errors


def _jsonl_dump(rows: list[dict[str, Any]]) -> bytes:
    if not rows:
        return b""
    return b"".join(
        (json.dumps(row, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
        for row in rows
    )


def _trusted_reviewers(path: Path | None) -> dict[str, set[str]]:
    if path is None:
        return {}
    data = strict_json_loads(path.read_bytes(), str(path))
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise DataFormatError("trusted-reviewer file must be an object with schema_version: 1")
    reviewers = data.get("reviewers")
    if not isinstance(reviewers, list):
        raise DataFormatError("trusted-reviewer file requires a reviewers array")
    result: dict[str, set[str]] = {}
    for index, record in enumerate(reviewers):
        if not isinstance(record, dict):
            raise DataFormatError(f"reviewers[{index}] must be an object")
        reviewer_id = record.get("reviewer_id")
        roles = record.get("roles")
        if not isinstance(reviewer_id, str) or not reviewer_id.strip():
            raise DataFormatError(f"reviewers[{index}].reviewer_id must be non-empty")
        if reviewer_id in result:
            raise DataFormatError(f"duplicate trusted reviewer ID: {reviewer_id}")
        if not isinstance(roles, list) or not roles or any(role not in REVIEW_ROLES for role in roles):
            raise DataFormatError(f"reviewers[{index}].roles must contain valid roles")
        result[reviewer_id] = set(roles)
    return result


class Audit:
    def __init__(self, root: Path, schema_dir: Path, trusted: dict[str, set[str]]) -> None:
        self.root = root.resolve(strict=True)
        self.schema_dir = schema_dir
        self.trusted = trusted
        self.schemas: dict[str, dict[str, Any]] = {}
        self.validators: dict[str, Draft202012Validator] = {}
        self.errors: list[dict[str, Any]] = []
        self.warnings: list[dict[str, Any]] = []
        self.checks: list[dict[str, Any]] = []
        self.counts = {"sources": 0, "documents": 0, "examples": 0}
        self.source_by_id: dict[str, dict[str, Any]] = {}
        self.document_by_id: dict[str, dict[str, Any]] = {}
        self.example_rows: list[dict[str, Any]] = []
        self.shard_paths: set[str] = set()
        self.pending_reviews = False
        self.approval_complete = True
        self.export_artifacts: list[dict[str, Any]] = []

    def check(self, check_id: str, status: str, message: str, records_checked: int = 0) -> None:
        self.checks.append({
            "check_id": check_id,
            "status": status,
            "message": message,
            "records_checked": records_checked,
        })

    def issue(
        self,
        target: str,
        code: str,
        message: str,
        path: str | None = None,
        record_type: str | None = None,
        record_id: str | None = None,
    ) -> None:
        item: dict[str, Any] = {"code": code, "message": message}
        if path is not None:
            item["path"] = path
        if record_type is not None:
            item["record_type"] = record_type
        if record_id is not None:
            item["record_id"] = record_id
        (self.errors if target == "error" else self.warnings).append(item)

    def load_schemas(self) -> None:
        for name in SCHEMA_FILES:
            schema, validator = _load_schema(self.schema_dir, name)
            self.schemas[name] = schema
            self.validators[name] = validator
        self.check("schema-meta-validation", "pass",
                   "All schemas are valid Draft 2020-12 schemas with format checking enabled.")

    def validate_schema(self, name: str, instance: Any, label: str,
                        record_type: str | None = None, record_id: str | None = None) -> bool:
        failures = _schema_errors(self.validators[name], instance, label)
        for failure in failures:
            self.issue("error", "SCHEMA_VALIDATION", failure, label,
                       record_type, record_id)
        return not failures

    def load_shard_group(
        self,
        entries: list[dict[str, Any]],
        record_type: str,
        path_prefix: str,
    ) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        seen_paths: set[str] = set()
        for entry_index, entry in enumerate(entries):
            relative = entry.get("path")
            label = f"{record_type} shard {entry_index}"
            try:
                if not isinstance(relative, str) or not relative.startswith(path_prefix):
                    raise DataFormatError(f"shard path must start with {path_prefix!r}")
                if relative in seen_paths or relative in self.shard_paths:
                    raise DataFormatError(f"shard path listed more than once: {relative}")
                seen_paths.add(relative)
                self.shard_paths.add(relative)
                path = _safe_path(self.root, relative)
                raw = path.read_bytes()
                if len(raw) != entry.get("byte_count"):
                    raise DataFormatError(f"{relative}: byte_count does not match actual size")
                if sha256_bytes(raw) != entry.get("sha256"):
                    raise DataFormatError(f"{relative}: SHA-256 mismatch")
                records = strict_jsonl_loads(raw, relative)
                if len(records) != entry.get("record_count"):
                    raise DataFormatError(f"{relative}: record_count does not match actual rows")
                if record_type == "example" and not relative.startswith(f"examples/{entry.get('split')}/"):
                    raise DataFormatError(f"{relative}: path does not match declared split")
                self.check(f"shard:{relative}", "pass",
                           f"{record_type} shard integrity verified.", len(records))
                for row_index, row in enumerate(records, start=1):
                    record_id = row.get({
                        "source": "source_id",
                        "document": "document_id",
                        "example": "example_id",
                    }[record_type])
                    row["_schema_valid"] = self.validate_schema(
                        record_type, row, f"{relative}:{row_index}",
                        record_type, record_id if isinstance(record_id, str) else None
                    )
                    row["_dataset_path"] = relative
                    if record_type == "example" and row.get("split") != entry.get("split"):
                        self.issue("error", "EXAMPLE_SHARD_SPLIT_MISMATCH",
                                   "Example split does not match its manifest shard split.",
                                   relative, "example", record_id)
                    rows.append(row)
            except (OSError, DataFormatError) as exc:
                self.issue("error", "SHARD_INVALID", str(exc), relative if isinstance(relative, str) else None, record_type)
                self.check(f"shard:{label}", "fail", str(exc))
        return rows

    def trusted_approval(self, review: dict[str, Any], role: str,
                         label: str, record_type: str, record_id: str,
                         expected_status: str = "approved") -> bool:
        if not isinstance(review, dict) or review.get("status") != expected_status:
            self.pending_reviews = True
            self.approval_complete = False
            self.issue("warning", "REVIEW_PENDING",
                       f"{label} is not independently approved.", record_type=record_type, record_id=record_id)
            return False
        reviewer = review.get("reviewer_id")
        if not isinstance(reviewer, str) or role not in self.trusted.get(reviewer, set()):
            self.approval_complete = False
            self.issue("error", "UNTRUSTED_REVIEWER",
                       f"{label} is marked approved by an ID not authorized for role {role!r}.",
                       record_type=record_type, record_id=record_id)
            return False
        return True

    def load_and_check_manifest(self) -> dict[str, Any] | None:
        path = self.root / "manifest.json"
        try:
            if path.is_symlink() or not path.is_file():
                raise DataFormatError("manifest.json must be a regular file")
            manifest = strict_json_loads(path.read_bytes(), str(path))
            if not isinstance(manifest, dict):
                raise DataFormatError("manifest root must be an object")
            if not self.validate_schema("manifest", manifest, "manifest.json", "manifest", None):
                return None
            return manifest
        except (OSError, DataFormatError) as exc:
            self.issue("error", "MANIFEST_INVALID", str(exc), "manifest.json", "manifest")
            return None

    def check_source_records(self, rows: list[dict[str, Any]], manifest: dict[str, Any]) -> None:
        split_policy = manifest.get("split_policy", {})
        salt = split_policy.get("salt", "")
        train_end = split_policy.get("train_end_exclusive", -1)
        validation_end = split_policy.get("validation_end_exclusive", -1)
        for row in rows:
            if row.get("_schema_valid") is False:
                continue
            source_id = row.get("source_id")
            if not isinstance(source_id, str):
                continue
            if source_id in self.source_by_id:
                self.issue("error", "DUPLICATE_SOURCE_ID", "source_id is not unique.",
                           row["_dataset_path"], "source", source_id)
                continue
            self.source_by_id[source_id] = row
            try:
                expected = expected_source_split(source_id, salt, train_end, validation_end)
                if row.get("split") != expected:
                    self.issue("error", "SOURCE_SPLIT_MISMATCH",
                               f"Expected split {expected!r}, found {row.get('split')!r}.",
                               row["_dataset_path"], "source", source_id)
            except (TypeError, ValueError) as exc:
                self.issue("error", "SPLIT_POLICY_INVALID", str(exc), "manifest.json", "manifest")
            if row.get("rights_review", {}).get("status") == "rejected":
                self.approval_complete = False
                self.issue("error", "REJECTED_SOURCE",
                           "Rejected source is present in canonical source shards.",
                           row["_dataset_path"], "source", source_id)
            self.trusted_approval(row.get("rights_review"), "rights",
                                  "Source rights review", "source", source_id)
            artifact = row.get("original_artifact")
            if isinstance(artifact, dict) and artifact.get("retained") is True:
                relative = artifact.get("relative_path")
                try:
                    if not isinstance(relative, str) or not relative.startswith("sources/raw/"):
                        raise DataFormatError("retained source artifact must be under sources/raw/")
                    artifact_path = _safe_path(self.root, relative)
                    raw = artifact_path.read_bytes()
                    if len(raw) != artifact.get("byte_count"):
                        raise DataFormatError("retained source artifact byte_count mismatch")
                    if sha256_bytes(raw) != row.get("original_sha256"):
                        raise DataFormatError("retained source original_sha256 mismatch")
                    if not artifact.get("media_type"):
                        raise DataFormatError("retained source artifact is missing media_type")
                except (OSError, DataFormatError) as exc:
                    self.issue("error", "SOURCE_ARTIFACT_INVALID", str(exc),
                               row["_dataset_path"], "source", source_id)
            else:
                self.issue("warning", "SOURCE_ARTIFACT_NOT_RETAINED",
                           "Original source bytes are not retained; only locator and declared hash remain.",
                           row["_dataset_path"], "source", source_id)
        self.counts["sources"] = len(rows)
        self.check("source-records", "pass" if not any(
            item["code"] in {"DUPLICATE_SOURCE_ID", "SOURCE_SPLIT_MISMATCH", "SOURCE_ARTIFACT_INVALID", "REJECTED_SOURCE"}
            for item in self.errors
        ) else "fail", "Source references, source splits, rights, and retained artifact evidence checked.", len(rows))

    def check_document_records(self, rows: list[dict[str, Any]]) -> None:
        for row in rows:
            if row.get("_schema_valid") is False:
                continue
            document_id = row.get("document_id")
            source_id = row.get("source_id")
            if not isinstance(document_id, str):
                continue
            if document_id in self.document_by_id:
                self.issue("error", "DUPLICATE_DOCUMENT_ID", "document_id is not unique.",
                           row["_dataset_path"], "document", document_id)
                continue
            self.document_by_id[document_id] = row
            source = self.source_by_id.get(source_id)
            if source is None:
                self.issue("error", "UNKNOWN_SOURCE_REFERENCE",
                           f"Document references unknown source_id {source_id!r}.",
                           row["_dataset_path"], "document", document_id)
            content = row.get("content")
            if isinstance(content, str):
                encoded = content.encode("utf-8")
                if unicodedata.normalize("NFC", content) != content:
                    self.issue("error", "DOCUMENT_NOT_NFC", "Document content is not Unicode NFC.",
                               row["_dataset_path"], "document", document_id)
                if "\r" in content or "\ufeff" in content:
                    self.issue("error", "DOCUMENT_NORMALIZATION", "Document contains CR or BOM.",
                               row["_dataset_path"], "document", document_id)
                if SHA256_RE.fullmatch(str(row.get("content_sha256", ""))) and sha256_bytes(encoded) != row.get("content_sha256"):
                    self.issue("error", "DOCUMENT_HASH_MISMATCH", "Normalized content SHA-256 mismatch.",
                               row["_dataset_path"], "document", document_id)
            review = row.get("review", {})
            if review.get("status") == "rejected":
                self.issue("error", "REJECTED_DOCUMENT", "Rejected document is in canonical documents.",
                           row["_dataset_path"], "document", document_id)
            self.trusted_approval(review, "document", "Document review", "document", document_id)
            scope = row.get("scope_review", {})
            if scope.get("status") == "out_of_scope":
                self.issue("error", "OUT_OF_SCOPE_DOCUMENT", "Out-of-scope document is in canonical documents.",
                           row["_dataset_path"], "document", document_id)
            elif scope.get("status") != "in_scope":
                self.pending_reviews = True
                self.approval_complete = False
                self.issue("warning", "SCOPE_REVIEW_PENDING", "Document scope review is pending.",
                           row["_dataset_path"], "document", document_id)
            else:
                self.trusted_approval(scope, "scope", "Document scope review", "document", document_id, "in_scope")
            duplicate = row.get("duplicate_review", {})
            if duplicate.get("status") == "duplicate":
                self.approval_complete = False
                self.trusted_approval(
                    duplicate, "duplicate", "Duplicate document disposition",
                    "document", document_id, "duplicate"
                )
            elif duplicate.get("status") != "unique":
                self.pending_reviews = True
                self.approval_complete = False
                self.issue("warning", "DUPLICATE_REVIEW_PENDING", "Document duplicate review is pending.",
                           row["_dataset_path"], "document", document_id)
            else:
                self.trusted_approval(duplicate, "duplicate", "Document duplicate review", "document", document_id, "unique")
        self.counts["documents"] = len(rows)
        self.check("document-records", "pass" if not any(
            item["code"] in {"DUPLICATE_DOCUMENT_ID", "UNKNOWN_SOURCE_REFERENCE", "DOCUMENT_NOT_NFC", "DOCUMENT_HASH_MISMATCH", "REJECTED_DOCUMENT", "OUT_OF_SCOPE_DOCUMENT"}
            for item in self.errors
        ) else "fail", "Document references, normalization, content hashes, scope, and duplicate reviews checked.", len(rows))

    def check_example_records(self, rows: list[dict[str, Any]]) -> None:
        example_ids: set[str] = set()
        sequence_indexes: dict[str, set[int]] = {}
        span_ranges: dict[str, list[tuple[int, int, int]]] = {}
        for row in rows:
            if row.get("_schema_valid") is False:
                continue
            example_id = row.get("example_id")
            document_id = row.get("document_id")
            source_id = row.get("source_id")
            if not isinstance(example_id, str):
                continue
            if example_id in example_ids:
                self.issue("error", "DUPLICATE_EXAMPLE_ID", "example_id is not unique.",
                           row["_dataset_path"], "example", example_id)
                continue
            example_ids.add(example_id)
            document = self.document_by_id.get(document_id)
            source = self.source_by_id.get(source_id)
            if document is None:
                self.issue("error", "UNKNOWN_DOCUMENT_REFERENCE",
                           f"Example references unknown document_id {document_id!r}.",
                           row["_dataset_path"], "example", example_id)
                continue
            if source is None:
                self.issue("error", "UNKNOWN_SOURCE_REFERENCE",
                           f"Example references unknown source_id {source_id!r}.",
                           row["_dataset_path"], "example", example_id)
                continue
            if document.get("source_id") != source_id:
                self.issue("error", "EXAMPLE_SOURCE_MISMATCH",
                           "Example source_id does not match its document.",
                           row["_dataset_path"], "example", example_id)
            if source.get("split") != row.get("split"):
                self.issue("error", "EXAMPLE_SPLIT_MISMATCH",
                           "Example split does not match its source split.",
                           row["_dataset_path"], "example", example_id)
            content = document.get("content")
            if isinstance(content, str):
                encoded = content.encode("utf-8")
                start, end = row.get("start_byte"), row.get("end_byte")
                if not isinstance(start, int) or not isinstance(end, int) or start < 0 or end <= start or end > len(encoded):
                    self.issue("error", "EXAMPLE_BYTE_RANGE_INVALID",
                               "Example byte range must satisfy 0 <= start < end <= document UTF-8 byte length.",
                               row["_dataset_path"], "example", example_id)
                else:
                    try:
                        span = encoded[start:end]
                        span.decode("utf-8", errors="strict")
                    except UnicodeDecodeError:
                        self.issue("error", "EXAMPLE_SPLITS_UTF8_CODEPOINT",
                                   "Example offsets split a UTF-8 code point.",
                                   row["_dataset_path"], "example", example_id)
                    else:
                        if sha256_bytes(span) != row.get("text_sha256"):
                            self.issue("error", "EXAMPLE_HASH_MISMATCH",
                                       "Example slice SHA-256 mismatch.",
                                       row["_dataset_path"], "example", example_id)
                        span_ranges.setdefault(document_id, []).append((start, end, row.get("sequence_index", -1)))
            sequence = row.get("sequence_index")
            if isinstance(sequence, int):
                bucket = sequence_indexes.setdefault(document_id, set())
                if sequence in bucket:
                    self.issue("error", "DUPLICATE_SEQUENCE_INDEX",
                               "sequence_index must be unique within a document.",
                               row["_dataset_path"], "example", example_id)
                bucket.add(sequence)
            quality = row.get("quality_review", {})
            self.trusted_approval(quality, "example", "Example quality review", "example", example_id)
            if source.get("rights_review", {}).get("status") == "rejected":
                self.issue("error", "INELIGIBLE_SOURCE_EXAMPLE",
                           "Example derives from a rejected source.", row["_dataset_path"], "example", example_id)
            if document.get("review", {}).get("status") == "rejected" or document.get("scope_review", {}).get("status") == "out_of_scope":
                self.issue("error", "INELIGIBLE_DOCUMENT_EXAMPLE",
                           "Example derives from a rejected or out-of-scope document.",
                           row["_dataset_path"], "example", example_id)
            if document.get("duplicate_review", {}).get("status") == "duplicate":
                self.issue("error", "DUPLICATE_DOCUMENT_EXAMPLE",
                           "A duplicate document must not produce a training example.",
                           row["_dataset_path"], "example", example_id)
            self.example_rows.append(row)
        for document_id, spans in span_ranges.items():
            ordered = sorted(spans, key=lambda item: item[2])
            previous_end = -1
            for start, end, sequence in ordered:
                if start < previous_end:
                    self.issue("error", "EXAMPLE_SPANS_OVERLAP",
                               f"Example spans overlap or are not ordered in document {document_id!r}.",
                               record_type="document", record_id=document_id)
                    break
                previous_end = end
        self.counts["examples"] = len(rows)
        self.check("example-records", "pass" if not any(
            item["code"] in {"DUPLICATE_EXAMPLE_ID", "UNKNOWN_DOCUMENT_REFERENCE", "EXAMPLE_SOURCE_MISMATCH", "EXAMPLE_SPLIT_MISMATCH",
                             "EXAMPLE_BYTE_RANGE_INVALID", "EXAMPLE_SPLITS_UTF8_CODEPOINT", "EXAMPLE_HASH_MISMATCH",
                             "DUPLICATE_SEQUENCE_INDEX", "INELIGIBLE_SOURCE_EXAMPLE", "INELIGIBLE_DOCUMENT_EXAMPLE",
                             "DUPLICATE_DOCUMENT_EXAMPLE", "EXAMPLE_SPANS_OVERLAP"}
            for item in self.errors
        ) else "fail", "Example references, split inheritance, UTF-8 boundaries, hashes, and quality gates checked.", len(rows))

    def check_exact_duplicate_leakage(self) -> None:
        hashes: dict[str, list[str]] = {}
        for document_id, document in self.document_by_id.items():
            digest = document.get("content_sha256")
            if isinstance(digest, str) and SHA256_RE.fullmatch(digest):
                hashes.setdefault(digest, []).append(document_id)
        leaked = False
        for document_ids in hashes.values():
            if len(document_ids) <= 1:
                continue
            splits = {
                self.source_by_id.get(self.document_by_id[doc_id].get("source_id"), {}).get("split")
                for doc_id in document_ids
            }
            if len(splits) > 1:
                leaked = True
                self.issue("error", "EXACT_DUPLICATE_CROSS_SPLIT",
                           f"Exact duplicate documents appear across splits: {', '.join(sorted(document_ids))}.",
                           record_type="document")
                continue
            canonical_ids = [
                doc_id for doc_id in document_ids
                if self.document_by_id[doc_id].get("duplicate_review", {}).get("status") == "unique"
            ]
            duplicate_ids = [
                doc_id for doc_id in document_ids
                if self.document_by_id[doc_id].get("duplicate_review", {}).get("status") == "duplicate"
            ]
            valid_cluster = (
                len(canonical_ids) == 1
                and len(duplicate_ids) == len(document_ids) - 1
                and all(
                    self.document_by_id[doc_id].get("duplicate_review", {}).get("canonical_document_id") == canonical_ids[0]
                    for doc_id in duplicate_ids
                )
            )
            if not valid_cluster:
                leaked = True
                self.issue("error", "EXACT_DUPLICATE_DISPOSITION_INVALID",
                           f"Exact duplicate documents in one split must resolve to exactly one unique canonical document: {', '.join(sorted(document_ids))}.",
                           record_type="document")
        self.check("exact-duplicate-leakage", "fail" if leaked else "pass",
                   "Exact normalized-content duplicates were checked for cross-split leakage and canonical disposition.",
                   len(self.document_by_id))

    def check_report_jsonl(self, relative: str, schema_name: str) -> list[dict[str, Any]]:
        try:
            path = _safe_path(self.root, relative)
            rows = strict_jsonl_loads(path.read_bytes(), relative, allow_empty=True)
            valid_rows: list[dict[str, Any]] = []
            before_errors = len(self.errors)
            for index, row in enumerate(rows, start=1):
                row["_schema_valid"] = self.validate_schema(
                    schema_name, row, f"{relative}:{index}"
                )
                if row["_schema_valid"]:
                    valid_rows.append(row)
            status = "fail" if len(self.errors) > before_errors else "pass"
            self.check(f"report:{relative}", status, "Report JSONL parsed and schema-checked.", len(rows))
            return valid_rows
        except FileNotFoundError:
            self.pending_reviews = True
            self.approval_complete = False
            self.issue("warning", "REPORT_MISSING", f"Expected report file is missing: {relative}", relative)
        except (OSError, DataFormatError) as exc:
            self.issue("error", "REPORT_INVALID", str(exc), relative)
        return []

    def check_reports(self) -> None:
        duplicates = self.check_report_jsonl("reports/duplicates.jsonl", "duplicate")
        exclusions = self.check_report_jsonl("reports/exclusions.jsonl", "exclusion")
        seen_pairs: set[tuple[str, str]] = set()
        seen_clusters: set[str] = set()
        for row in duplicates:
            if row.get("_schema_valid") is False:
                continue
            if not all(field in row for field in (
                "left_document_id", "right_document_id", "kind", "decision"
            )):
                continue
            left = row["left_document_id"]
            right = row["right_document_id"]
            pair_key = tuple(sorted((left, right)))
            cluster_id = row["cluster_id"]
            if pair_key in seen_pairs or cluster_id in seen_clusters:
                self.issue("error", "DUPLICATE_REPORT_ROW_REPEATED",
                           "Duplicate-pair record or cluster_id is repeated.",
                           "reports/duplicates.jsonl", "document", left)
            seen_pairs.add(pair_key)
            seen_clusters.add(cluster_id)
            left_doc = self.document_by_id.get(left)
            right_doc = self.document_by_id.get(right)
            if left == right or left_doc is None or right_doc is None:
                self.issue("error", "DUPLICATE_REPORT_REFERENCE",
                           "Duplicate report must reference two distinct existing documents.",
                           "reports/duplicates.jsonl", "document", str(left))
                continue
            if row["decision"] == "review_required":
                self.pending_reviews = True
                self.approval_complete = False
                self.issue("warning", "DUPLICATE_PAIR_REVIEW_PENDING",
                           "A duplicate pair remains unresolved.",
                           "reports/duplicates.jsonl", "document", str(left))
                continue
            reviewer = row.get("reviewer_id")
            if not isinstance(reviewer, str) or "duplicate" not in self.trusted.get(reviewer, set()):
                self.issue("error", "UNTRUSTED_DUPLICATE_REPORT_REVIEWER",
                           "Resolved duplicate-pair report lacks an authorized duplicate reviewer.",
                           "reports/duplicates.jsonl", "document", str(left))
                continue
            if row["decision"] == "confirmed_duplicate":
                left_split = self.source_by_id.get(left_doc.get("source_id"), {}).get("split")
                right_split = self.source_by_id.get(right_doc.get("source_id"), {}).get("split")
                if left_split is not None and right_split is not None and left_split != right_split:
                    self.issue("error", "DUPLICATE_REPORT_CROSS_SPLIT",
                               "A confirmed duplicate pair cannot span dataset splits.",
                               "reports/duplicates.jsonl", "document", left)
                canonical = row.get("canonical_document_id")
                duplicate_id = right if canonical == left else left if canonical == right else None
                if duplicate_id is None:
                    self.issue("error", "DUPLICATE_CANONICAL_INVALID",
                               "Canonical document must be one of the pair members.",
                               "reports/duplicates.jsonl", "document", str(left))
                    continue
                duplicate_review = self.document_by_id[duplicate_id].get("duplicate_review", {})
                canonical_review = self.document_by_id[canonical].get("duplicate_review", {})
                if duplicate_review.get("status") != "duplicate" or duplicate_review.get("canonical_document_id") != canonical:
                    self.issue("error", "DUPLICATE_PAIR_DISPOSITION_MISMATCH",
                               "Pair decision conflicts with the document duplicate disposition.",
                               "reports/duplicates.jsonl", "document", duplicate_id)
                if canonical_review.get("status") != "unique":
                    self.issue("error", "DUPLICATE_CANONICAL_NOT_UNIQUE",
                               "The canonical document in a duplicate pair must be marked unique.",
                               "reports/duplicates.jsonl", "document", canonical)
            else:
                for doc_id in (left, right):
                    if self.document_by_id[doc_id].get("duplicate_review", {}).get("status") != "unique":
                        self.issue("error", "DISTINCT_PAIR_DISPOSITION_MISMATCH",
                                   "A pair marked distinct must have unique document dispositions.",
                                   "reports/duplicates.jsonl", "document", doc_id)
        for document_id, document in self.document_by_id.items():
            duplicate_review = document.get("duplicate_review", {})
            if duplicate_review.get("status") == "duplicate":
                canonical = duplicate_review.get("canonical_document_id")
                represented = any(
                    row.get("decision") == "confirmed_duplicate"
                    and document_id in (row.get("left_document_id"), row.get("right_document_id"))
                    and row.get("canonical_document_id") == canonical
                    for row in duplicates
                )
                if not represented:
                    self.issue("error", "DUPLICATE_DISPOSITION_MISSING_REPORT",
                               "Document marked duplicate has no matching confirmed duplicate-pair report.",
                               "reports/duplicates.jsonl", "document", document_id)
        for row in exclusions:
            if row.get("_schema_valid") is False:
                continue
            record_type = row.get("record_type")
            record_id = row.get("record_id")
            if record_type not in ("source", "document", "example") or not isinstance(record_id, str):
                continue
            if record_type == "source" and record_id in self.source_by_id:
                self.issue("warning", "EXCLUDED_SOURCE_IN_CANONICAL_DATA",
                           "Exclusion report references a source still present in canonical source records.",
                           "reports/exclusions.jsonl", "source", record_id)
            if record_type == "document" and record_id in self.document_by_id:
                self.issue("warning", "EXCLUDED_DOCUMENT_IN_CANONICAL_DATA",
                           "Exclusion report references a document still present in canonical document records.",
                           "reports/exclusions.jsonl", "document", record_id)
            if record_type == "example" and any(item.get("example_id") == record_id for item in self.example_rows):
                self.issue("warning", "EXCLUDED_EXAMPLE_IN_CANONICAL_DATA",
                           "Exclusion report references an example still present in canonical example records.",
                           "reports/exclusions.jsonl", "example", record_id)
            reviewer = row.get("reviewer_id")
            if not isinstance(reviewer, str) or not (self.trusted.get(reviewer, set()) & {"rights", "scope", "duplicate", "document", "example"}):
                self.issue("error", "UNTRUSTED_EXCLUSION_REVIEWER",
                           "Exclusion report lacks a trusted reviewer identity.",
                           "reports/exclusions.jsonl", record_type, record_id)
        self.check("duplicate-reports", "pass" if not any(
            item["code"].startswith(("DUPLICATE_REPORT", "DUPLICATE_CANONICAL", "DUPLICATE_PAIR", "DISTINCT_PAIR", "UNTRUSTED_DUPLICATE"))
            for item in self.errors
        ) else "fail", "Duplicate report references, dispositions, and reviewer authority checked.", len(duplicates))
        self.check("exclusion-reports", "pass" if not any(
            item["code"] == "UNTRUSTED_EXCLUSION_REVIEWER" for item in self.errors
        ) else "fail", "Exclusion report references and reviewer authority checked.", len(exclusions))

    def load_unlisted_shards_check(self) -> None:
        expected = self.shard_paths
        actual: set[str] = set()
        for folder in ("sources", "documents", "examples"):
            base = self.root / folder
            if base.exists():
                for path in base.rglob("*.jsonl"):
                    relative = path.relative_to(self.root).as_posix()
                    if folder == "sources" and relative.startswith("sources/raw/"):
                        continue
                    actual.add(relative)
        unlisted = sorted(actual - expected)
        missing = sorted(expected - actual)
        for path in unlisted:
            self.issue("error", "UNLISTED_CANONICAL_SHARD",
                       "JSONL shard exists in a canonical directory but is absent from manifest.", path)
        for path in missing:
            self.issue("error", "MISSING_CANONICAL_SHARD",
                       "Manifest shard path is missing from the canonical directory inventory.", path)
        self.check("canonical-shard-inventory", "pass" if not unlisted and not missing else "fail",
                   "Manifest and canonical JSONL shard inventory reconciled.", len(actual))

    def export_payloads(self) -> dict[str, tuple[bytes, bytes]]:
        eligible: list[dict[str, Any]] = []
        for example in self.example_rows:
            source = self.source_by_id.get(example.get("source_id"), {})
            document = self.document_by_id.get(example.get("document_id"), {})
            if (
                source.get("rights_review", {}).get("status") == "approved"
                and "rights" in self.trusted.get(source.get("rights_review", {}).get("reviewer_id"), set())
                and document.get("review", {}).get("status") == "approved"
                and "document" in self.trusted.get(document.get("review", {}).get("reviewer_id"), set())
                and document.get("scope_review", {}).get("status") == "in_scope"
                and "scope" in self.trusted.get(document.get("scope_review", {}).get("reviewer_id"), set())
                and document.get("duplicate_review", {}).get("status") == "unique"
                and "duplicate" in self.trusted.get(document.get("duplicate_review", {}).get("reviewer_id"), set())
                and example.get("quality_review", {}).get("status") == "approved"
                and "example" in self.trusted.get(example.get("quality_review", {}).get("reviewer_id"), set())
            ):
                eligible.append(example)
        outputs: dict[str, tuple[bytes, bytes]] = {}
        for split in SPLITS:
            selected = [item for item in eligible if item.get("split") == split]
            selected.sort(key=lambda item: (
                item["source_id"], item["document_id"], item["sequence_index"], item["example_id"]
            ))
            text_parts: list[bytes] = []
            index_rows: list[dict[str, Any]] = []
            cursor = 0
            for position, example in enumerate(selected):
                document = self.document_by_id[example["document_id"]]
                encoded = document["content"].encode("utf-8")
                piece = encoded[example["start_byte"]:example["end_byte"]]
                if position:
                    text_parts.append(b"\n\n")
                    cursor += 2
                start = cursor
                text_parts.append(piece)
                cursor += len(piece)
                index_rows.append({
                    "schema_version": 1,
                    "example_id": example["example_id"],
                    "document_id": example["document_id"],
                    "source_id": example["source_id"],
                    "split": split,
                    "export_start_byte": start,
                    "export_end_byte": cursor,
                    "document_start_byte": example["start_byte"],
                    "document_end_byte": example["end_byte"],
                    "text_sha256": example["text_sha256"],
                })
            outputs[split] = (b"".join(text_parts), _jsonl_dump(index_rows))
        return outputs

    def write_and_check_exports(self, write_exports: bool, manifest: dict[str, Any]) -> None:
        outputs = self.export_payloads()
        eligible_count = sum(len(index.splitlines()) for _, index in outputs.values())
        for split, (text_data, index_data) in outputs.items():
            text_rel = f"exports/byte-v1/{split}.txt"
            index_rel = f"exports/byte-v1/{split}.index.jsonl"
            text_path = self.root / text_rel
            index_path = self.root / index_rel
            if write_exports:
                _safe_write(self.root, text_rel, text_data)
                _safe_write(self.root, index_rel, index_data)
            if text_path.is_symlink() or index_path.is_symlink():
                self.issue("error", "EXPORT_PATH_SYMLINK",
                           "Export and index paths must not be symlinks.", text_rel)
                continue
            if text_path.exists() and index_path.exists():
                try:
                    _safe_path(self.root, text_rel)
                    _safe_path(self.root, index_rel)
                except (OSError, DataFormatError) as exc:
                    self.issue("error", "EXPORT_PATH_INVALID", str(exc), text_rel)
                    continue
                actual_text = text_path.read_bytes()
                actual_index = index_path.read_bytes()
                if actual_text != text_data or actual_index != index_data:
                    self.issue("error", "EXPORT_NOT_REPRODUCIBLE",
                               f"Stored {split} export or index differs from deterministic regeneration.",
                               text_rel)
                else:
                    self.check(f"export:{split}", "pass",
                               f"{split} byte export and sidecar index reproduce exactly.")
                self.export_artifacts.extend([
                    {"path": text_rel, "byte_count": len(actual_text), "sha256": sha256_bytes(actual_text)},
                    {"path": index_rel, "byte_count": len(actual_index), "sha256": sha256_bytes(actual_index)},
                ])
            else:
                status = "error" if manifest.get("status") == "approved" and eligible_count else "warning"
                self.issue(status, "EXPORT_MISSING",
                           f"Expected deterministic {split} export and index are not both present.",
                           text_rel)
                self.check(f"export:{split}", "fail" if status == "error" else "warning",
                           f"{split} export is not present.")
        self.check("export-generation", "pass" if write_exports or not self.errors else "warning",
                   f"Deterministic exports computed from {eligible_count} independently approved example spans.")

    def run(self, write_exports: bool) -> dict[str, Any]:
        self.load_schemas()
        manifest = self.load_and_check_manifest()
        if manifest is None:
            return self.make_report("blocked")
        if manifest.get("status") == "rejected":
            self.issue("error", "MANIFEST_REJECTED",
                       "A rejected foundation manifest cannot be validated for import.",
                       "manifest.json", "manifest")
        shards = manifest.get("shards", {})
        sources = self.load_shard_group(shards.get("source_shards", []), "source", "sources/")
        documents = self.load_shard_group(shards.get("document_shards", []), "document", "documents/")
        examples = self.load_shard_group(shards.get("example_shards", []), "example", "examples/")
        self.check_source_records(sources, manifest)
        self.check_document_records(documents)
        self.check_example_records(examples)
        self.check_exact_duplicate_leakage()
        self.check_reports()
        self.load_unlisted_shards_check()
        expected_counts = manifest.get("counts", {})
        for key, actual in (
            ("sources", len(sources)),
            ("documents", len(documents)),
            ("examples", len(examples)),
            ("normalized_text_bytes", sum(len(str(row.get("content", "")).encode("utf-8")) for row in documents)),
        ):
            if expected_counts.get(key) != actual:
                self.issue("error", "MANIFEST_COUNT_MISMATCH",
                           f"manifest counts.{key}={expected_counts.get(key)!r}, actual={actual}.",
                           "manifest.json", "manifest")
        if not sources or not documents or not examples:
            self.issue("error", "DATASET_EMPTY_OR_INCOMPLETE",
                       "A foundation requires at least one source, document, and example.",
                       "manifest.json", "manifest")
        source_splits = {row.get("split") for row in sources}
        example_splits = {row.get("split") for row in examples}
        missing_splits = [split for split in SPLITS if split not in source_splits or split not in example_splits]
        if missing_splits:
            message = f"Dataset has no source or example coverage for splits: {', '.join(missing_splits)}."
            if manifest.get("status") == "approved":
                self.issue("error", "SPLIT_COVERAGE_MISSING", message, "manifest.json", "manifest")
            else:
                self.issue("warning", "SPLIT_COVERAGE_PENDING", message, "manifest.json", "manifest")
                self.approval_complete = False
                self.pending_reviews = True
        approval = manifest.get("approval", {})
        manifest_approved = (
            manifest.get("status") == "approved"
            and approval.get("status") == "approved"
            and isinstance(approval.get("reviewer_id"), str)
            and "manifest" in self.trusted.get(approval.get("reviewer_id"), set())
        )
        if approval.get("status") == "approved" and not manifest_approved:
            self.issue("error", "UNTRUSTED_MANIFEST_APPROVER",
                       "Manifest approval identity is not trusted for the manifest role.",
                       "manifest.json", "manifest")
            self.approval_complete = False
        elif not manifest_approved:
            self.pending_reviews = True
            self.approval_complete = False
            self.issue("warning", "MANIFEST_APPROVAL_PENDING",
                       "Manifest is not independently approved by a trusted manifest reviewer.",
                       "manifest.json", "manifest")
        can_write_exports = (
            write_exports
            and manifest.get("status") == "approved"
            and self.approval_complete
            and not self.errors
            and bool(sources)
            and bool(documents)
            and bool(examples)
        )
        if write_exports and not can_write_exports:
            self.issue(
                "warning",
                "EXPORT_WRITE_BLOCKED",
                "Exports were not written because the complete dataset has not passed all trusted review and validation gates.",
                "exports/byte-v1/",
            )
        self.write_and_check_exports(can_write_exports, manifest)
        test_split_check = (
            "Dataset source and example partitions are checked for train/validation/test membership. "
            "Historical training consumption cannot be established from corpus files alone; the trainer "
            "must enforce train-only gradient updates and record test isolation."
        )
        self.check("test-split-runtime-isolation", "warning", test_split_check, len(examples))
        self.issue("warning", "RUNTIME_TEST_ISOLATION_EXTERNAL",
                   "Dataset validation cannot prove how a future trainer consumed the test split; runtime enforcement and training-run provenance are separate gates.")
        result = "blocked"
        if not self.errors and sources and documents and examples:
            result = "ready_for_review"
            if manifest_approved and self.approval_complete:
                result = "approved"
        report = self.make_report(result)
        report["foundation_id"] = manifest.get("foundation_id", "unknown")
        self.validate_schema("readiness", report, "generated readiness report", "readiness", None)
        report["counts"]["errors"] = len(self.errors)
        report["counts"]["warnings"] = len(self.warnings)
        report["errors"] = self.errors
        report["warnings"] = self.warnings
        report["result"] = "blocked" if self.errors else result
        return report

    def make_report(self, result: str) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "foundation_id": "unknown",
            "result": result,
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
            "validator": {
                "name": "ethos-foundation-validator",
                "version": VERSION,
                "implementation_commit": None,
            },
            "counts": {
                "sources": self.counts["sources"],
                "documents": self.counts["documents"],
                "examples": self.counts["examples"],
                "errors": len(self.errors),
                "warnings": len(self.warnings),
            },
            "checks": self.checks,
            "errors": self.errors,
            "warnings": self.warnings,
            "artifacts": self.export_artifacts,
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset_root", type=Path,
                        help="path to ethos.brain/foundation/v1/")
    parser.add_argument("--schema-dir", type=Path, default=SCHEMA_DIR)
    parser.add_argument("--trusted-reviewers-file", type=Path,
                        help="maintainer-controlled reviewer allowlist outside the dataset")
    parser.add_argument("--write-exports", action="store_true",
                        help="write deterministic exports for independently approved examples")
    parser.add_argument("--no-write-report", action="store_true",
                        help="do not write reports/readiness.json")
    args = parser.parse_args(argv)

    try:
        dataset_root = args.dataset_root.resolve(strict=True)
        if args.trusted_reviewers_file is not None:
            trusted_path = args.trusted_reviewers_file.resolve(strict=True)
            if args.trusted_reviewers_file.is_symlink():
                raise DataFormatError("trusted-reviewer allowlist must not be a symlink")
            try:
                trusted_path.relative_to(dataset_root)
            except ValueError:
                pass
            else:
                raise DataFormatError("trusted-reviewer allowlist must be stored outside the dataset root")
        else:
            trusted_path = None
        trusted = _trusted_reviewers(trusted_path)
        audit = Audit(dataset_root, args.schema_dir, trusted)
        report = audit.run(write_exports=args.write_exports)
    except (OSError, DataFormatError, SchemaError) as exc:
        print(f"foundation validation setup failed: {exc}", file=sys.stderr)
        return 2

    if not args.no_write_report:
        report_bytes = (json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
        _safe_write(dataset_root, "reports/readiness.json", report_bytes)

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["result"] in ("ready_for_review", "approved") and not report["errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
