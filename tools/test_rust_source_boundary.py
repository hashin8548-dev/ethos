from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from check_rust_source_boundary import inspect_rust_sources


class RustSourceBoundaryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_empty_scaffold_is_allowed_before_model_source_is_published(self) -> None:
        sources, violations = inspect_rust_sources(self.root)
        self.assertEqual(sources, [])
        self.assertEqual(violations, [])

    def test_root_ethos_rs_is_the_only_allowed_source(self) -> None:
        (self.root / "ethos.rs").write_text("fn main() {}\n", encoding="utf-8")
        sources, violations = inspect_rust_sources(self.root)
        self.assertEqual(sources, ["ethos.rs"])
        self.assertEqual(violations, [])

    def test_second_rust_file_is_rejected(self) -> None:
        (self.root / "ethos.rs").write_text("", encoding="utf-8")
        nested = self.root / "src"
        nested.mkdir()
        (nested / "trainer.rs").write_text("", encoding="utf-8")
        sources, violations = inspect_rust_sources(self.root)
        self.assertEqual(sources, ["ethos.rs", "src/trainer.rs"])
        self.assertTrue(any("exactly one" in item for item in violations))

    def test_misplaced_single_rust_file_is_rejected(self) -> None:
        nested = self.root / "src"
        nested.mkdir()
        (nested / "main.rs").write_text("fn main() {}\n", encoding="utf-8")
        sources, violations = inspect_rust_sources(self.root)
        self.assertEqual(sources, ["src/main.rs"])
        self.assertTrue(any("repository-root ethos.rs" in item for item in violations))

    def test_generated_and_vcs_directories_are_ignored(self) -> None:
        for name in (".git", "target", "__pycache__", ".venv", "venv", ".pytest_cache"):
            folder = self.root / name
            folder.mkdir()
            (folder / "generated.rs").write_text("", encoding="utf-8")
        sources, violations = inspect_rust_sources(self.root)
        self.assertEqual(sources, [])
        self.assertEqual(violations, [])

    def test_symlinked_rust_file_is_rejected(self) -> None:
        target = self.root / "actual.txt"
        target.write_text("not Rust source", encoding="utf-8")
        link = self.root / "ethos.rs"
        try:
            link.symlink_to(target)
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation is unavailable on this platform")
        sources, violations = inspect_rust_sources(self.root)
        self.assertEqual(sources, ["ethos.rs"])
        self.assertTrue(any("must not be a symlink" in item for item in violations))


if __name__ == "__main__":
    unittest.main()
