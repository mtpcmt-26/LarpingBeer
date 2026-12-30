# SPDX-License-Identifier: MIT
import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("audit_deps", Path(__file__).resolve().parents[1] / "tools/audit-deps.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class DependencyAuditTests(unittest.TestCase):
    def test_inventory_deduplicates_and_reports_other_sources(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "Cargo.lock"
            path.write_text('''[[package]]
name = "a"
version = "1.0.0"
source = "registry+https://index.crates.io/"
[[package]]
name = "b"
version = "2.0.0"
source = "git+https://example.invalid/repo#abc"
[[package]]
name = "local"
version = "0.1.0"
''', encoding="utf-8")
            crates, other = audit.inventory([path, path])
            self.assertEqual(crates, [("a", "1.0.0")])
            self.assertEqual(other[0][0], "b")

    def test_scan_batches_and_rejects_incomplete_responses(self):
        crates = [(str(i), "1.0.0") for i in range(101)]
        calls = []
        def query(batch):
            calls.append(len(batch))
            return [{"vulns": [{"id": "RUSTSEC-test"}]}] + [{}] * (len(batch) - 1)
        self.assertEqual(len(audit.scan(crates, query)), 2)
        self.assertEqual(calls, [100, 1])
        with self.assertRaises(ValueError):
            audit.scan(crates, lambda _: [])


if __name__ == "__main__":
    unittest.main()
