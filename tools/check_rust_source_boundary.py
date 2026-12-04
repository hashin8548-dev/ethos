#!/usr/bin/env python3
"""Enforce Ethos's single first-party Rust source-file boundary.

The source file may be absent while the remote repository is still a
specification/tooling scaffold. Once present, it must be the root ethos.rs.
Build output and VCS metadata are excluded from the scan.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

IGNORED_DIRS = {".git", "target", "__pycache__", ".venv", "venv", ".pytest_cache"}


def inspect_rust_sources(root: Path) -> tuple[list[str], list[str]]:
    """Return repository-relative Rust source paths and boundary violations."""
    try:
        root = root.resolve(strict=True)
    except OSError as exc:
        return [], [f"repository root cannot be resolved: {exc}"]
    if not root.is_dir():
        return [], [f"repository root is not a directory: {root}"]

    sources: list[str] = []
    violations: list[str] = []
    for current, directories, files in os.walk(root, followlinks=False):
        current_path = Path(current)
        kept: list[str] = []
        for directory in directories:
            if directory in IGNORED_DIRS:
                continue
            child = current_path / directory
            if child.is_symlink():
                violations.append(
                    f"symlinked directory prevents a complete source audit: "
                    f"{child.relative_to(root).as_posix()}"
                )
                continue
            kept.append(directory)
        directories[:] = sorted(kept)

        for filename in files:
            if not filename.endswith(".rs"):
                continue
            path = current_path / filename
            relative = path.relative_to(root).as_posix()
            sources.append(relative)
            if path.is_symlink():
                violations.append(f"Rust source must not be a symlink: {relative}")
            elif not path.is_file():
                violations.append(f"Rust source is not a regular file: {relative}")

    sources.sort()
    if len(sources) > 1:
        violations.append(
            "Ethos permits exactly one first-party Rust source file; found: "
            + ", ".join(sources)
        )
    elif len(sources) == 1 and sources[0] != "ethos.rs":
        violations.append(
            f"the sole Rust source must be repository-root ethos.rs, found: {sources[0]}"
        )
    return sources, violations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "repository_root",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="repository root (defaults to the parent of tools/)",
    )
    args = parser.parse_args(argv)

    sources, violations = inspect_rust_sources(args.repository_root)
    if violations:
        for violation in violations:
            print(f"ERROR: {violation}", file=sys.stderr)
        return 1
    if not sources:
        print("PASS: no Rust source exists yet; the one-file boundary is armed.")
        return 0
    print("PASS: the sole first-party Rust source is ethos.rs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
