# SPDX-License-Identifier: MIT
import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("checksums", Path(__file__).resolve().parents[1] / "tools" / "checksums.py")
checksums = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checksums)


class ChecksumsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "launcher.exe").write_bytes(b"example")

    def test_round_trip_and_tamper(self):
        checksums.generate(self.root)
        checksums.verify(self.root)
        (self.root / "launcher.exe").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Checksum mismatch"):
            checksums.verify(self.root)

    def test_missing_and_extra_files(self):
        checksums.generate(self.root)
        (self.root / "extra.exe").write_bytes(b"x")
        with self.assertRaisesRegex(ValueError, "differ"):
            checksums.verify(self.root)
        (self.root / "extra.exe").unlink()
        (self.root / "launcher.exe").unlink()
        with self.assertRaises(ValueError):
            checksums.verify(self.root)

    def test_manifest_rejects_paths_and_duplicates(self):
        sha = "a" * 64
        for line in [sha + "  ../x", sha + "  a/b", sha + "  SHA256SUMS",
                     sha + "  a\n" + sha + "  a", "bad"]:
            with self.subTest(line=line), self.assertRaises(ValueError):
                checksums.parse_manifest(line)

    def test_existing_manifest_is_not_overwritten(self):
        checksums.generate(self.root)
        with self.assertRaises(FileExistsError):
            checksums.generate(self.root)

    def test_directories_are_rejected(self):
        (self.root / "nested").mkdir()
        with self.assertRaises(ValueError):
            checksums.generate(self.root)

    def test_links_are_rejected_when_supported(self):
        try:
            (self.root / "link").symlink_to(self.root / "launcher.exe")
        except OSError:
            self.skipTest("Symlink creation unavailable")
        with self.assertRaises(ValueError):
            checksums.generate(self.root)


if __name__ == "__main__":
    unittest.main()
