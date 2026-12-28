# SPDX-License-Identifier: MIT
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("compare", Path(__file__).resolve().parents[1] / "tools" / "compare-bench.py")
compare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare)


def fixture(label, ns):
    return {
        "schema": 1, "label": label, "upstream_revision": "pin",
        "repository_commit": "commit", "cpu": "cpu", "os": "windows", "rust": "rust",
        "workloads": [{"name": "work", "median_ns": ns, "iterations": 100}],
        "cli_help_startup": [{"elapsed_ms": 10, "cpu_ms": 2, "peak_working_set_bytes": None}],
    }


class ComparisonTest(unittest.TestCase):
    def test_comparison_and_missing_counters(self):
        output = compare.report(fixture("suspect", 100), fixture("larpingbeer", 90))
        self.assertIn("-10.0%", output)
        self.assertIn("unavailable", output)

    def test_mismatched_machine_rejected(self):
        a, b = fixture("suspect", 100), fixture("larpingbeer", 90)
        b["cpu"] = "other"
        with self.assertRaisesRegex(ValueError, "cpu"):
            compare.report(a, b)

    def test_mismatched_workload_rejected(self):
        a, b = fixture("suspect", 100), fixture("larpingbeer", 90)
        b["workloads"][0]["iterations"] = 5
        with self.assertRaises(ValueError):
            compare.report(a, b)


if __name__ == "__main__":
    unittest.main()
