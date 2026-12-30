# SPDX-License-Identifier: MIT
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

spec = importlib.util.spec_from_file_location("portable", Path(__file__).resolve().parents[1] / "tools/build-portable.py")
portable = importlib.util.module_from_spec(spec)
spec.loader.exec_module(portable)

class PortableTests(unittest.TestCase):
    def make_engine(self, root, bad=False):
        engine = root / "engine.zip"
        exe = b"fixture executable"
        with zipfile.ZipFile(engine, "w") as z:
            z.writestr("suspect-classic.exe", exe)
            z.writestr("build-info.json", json.dumps({
                "project": "larpingbeer", "version": "3.0.0", "cpuTarget": "x86-64-v3",
                "source_commit": "a" * 40, "sha256": hashlib.sha256(exe).hexdigest()
            }))
            for name in ("LICENSE", "NOTICE.md", "SOURCE.txt"):
                z.writestr(name, b"notice")
            for name in portable.CRT:
                z.writestr(name, b"crt")
            for name in portable.LICENSES:
                z.writestr("licenses/" + name, b"license")
            for name, data in self.runtime.items():
                z.writestr(name, data if not bad else b"wrong")
        return engine

    def setUp(self):
        self.original = portable.RUNTIMES
        self.runtime = {name: b"runtime" for name in self.original}
        portable.RUNTIMES = {name: hashlib.sha256(data).hexdigest() for name, data in self.runtime.items()}

    def tearDown(self):
        portable.RUNTIMES = self.original

    def test_complete_portable_and_tampering(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            engine = self.make_engine(root)
            launcher = root / "launcher.exe"
            launcher.write_bytes(b"launcher")
            output = root / "portable.zip"
            portable.portable(launcher, engine, output)
            report = portable.verify_portable(output)
            self.assertEqual(report["engine"]["version"], "3.0.0")
            self.assertEqual(report["archive_bytes"], output.stat().st_size)
        with tempfile.TemporaryDirectory() as temp:
            engine = self.make_engine(Path(temp), bad=True)
            with self.assertRaises(ValueError):
                portable.verify_engine(engine)

    def test_missing_seed_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            seed = Path(temp) / "seed"
            seed.write_bytes(b"untrusted")
            with self.assertRaises(ValueError):
                portable.checked_seed(seed)

    def test_rejects_unsafe_and_unexpected_entries(self):
        for name in ("../escape", "C:/escape", "saves/file:stream", "NUL.txt", "extra.exe", "LICENSE"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                engine = self.make_engine(Path(temp))
                with zipfile.ZipFile(engine, "a") as z:
                    z.writestr(name, b"bad")
                with self.assertRaises(ValueError):
                    portable.verify_engine(engine)

    def test_rejects_symlink_and_case_collision(self):
        for name, mode in (("link.dll", 0o120777), ("license", 0o100644)):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                engine = self.make_engine(Path(temp))
                with zipfile.ZipFile(engine, "a") as z:
                    entry = zipfile.ZipInfo(name)
                    entry.create_system = 3
                    entry.external_attr = mode << 16
                    z.writestr(entry, b"bad")
                with self.assertRaises(ValueError):
                    portable.verify_engine(engine)

    def test_rejects_compressed_and_linked_portable_entries(self):
        for kind in ("compressed", "symlink"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as temp:
                archive = Path(temp) / "portable.zip"
                with zipfile.ZipFile(archive, "w") as z:
                    for name in ("LarpingBeer-Launcher.exe", portable.ENGINE, "SHA256SUMS", "START HERE.txt"):
                        entry = zipfile.ZipInfo(name)
                        if name == "START HERE.txt":
                            if kind == "compressed":
                                entry.compress_type = zipfile.ZIP_DEFLATED
                            else:
                                entry.create_system = 3
                                entry.external_attr = 0o120777 << 16
                        z.writestr(entry, b"fixture")
                with self.assertRaisesRegex(ValueError, "Unsafe portable entry"):
                    portable.verify_portable(archive)

    def test_rejects_duplicate_portable_checksums(self):
        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp) / "portable.zip"
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("LarpingBeer-Launcher.exe", b"fixture")
                z.writestr(portable.ENGINE, b"fixture")
                z.writestr("START HERE.txt", b"fixture")
                line = "a" * 64 + "  LarpingBeer-Launcher.exe\n"
                z.writestr("SHA256SUMS", line + line)
            with self.assertRaisesRegex(ValueError, "Invalid portable checksums"):
                portable.verify_portable(archive)
