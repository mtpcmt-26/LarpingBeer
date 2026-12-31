# SPDX-License-Identifier: MIT
"""Performance regression tests for benchmark comparison logic.

These tests verify that compare-bench.py correctly detects performance
regressions and improvements using synthetic benchmark data. They do not
require a Rust toolchain or a GitHub-hosted runner.
"""
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("compare", Path(__file__).resolve().parents[1] / "tools" / "compare-bench.py")
compare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare)


def fixture(label, workload_ns, startup_ms=10.0):
    return {
        "schema": 1, "label": label, "upstream_revision": "pin",
        "repository_commit": "commit", "cpu": "cpu", "os": "windows", "rust": "rust",
        "workloads": [
            {"name": "flight_push", "median_ns": workload_ns, "iterations": 100_000},
            {"name": "qpc_10mhz", "median_ns": workload_ns * 0.7, "iterations": 1_000_000},
        ],
        "cli_help_startup": [{"elapsed_ms": startup_ms, "cpu_ms": 2.0, "peak_working_set_bytes": None}],
    }


class RegressionDetectionTest(unittest.TestCase):
    """Verify that compare-bench.py flags regressions and improvements."""

    def test_improvement_is_negative_change(self):
        """A faster LarpingBeer shows a negative percent change."""
        output = compare.report(fixture("suspect", 100.0), fixture("larpingbeer", 70.0))
        self.assertIn("-30.0%", output)

    def test_regression_is_positive_change(self):
        """A slower LarpingBeer shows a positive percent change."""
        output = compare.report(fixture("suspect", 100.0), fixture("larpingbeer", 150.0))
        self.assertIn("+50.0%", output)

    def test_no_change_shows_zero(self):
        """Identical performance shows 0.0% change."""
        output = compare.report(fixture("suspect", 100.0), fixture("larpingbeer", 100.0))
        self.assertIn("+0.0%", output)

    def test_multiple_workloads_compared(self):
        """All workloads appear in the comparison output."""
        output = compare.report(fixture("suspect", 100.0), fixture("larpingbeer", 70.0))
        self.assertIn("flight_push", output)
        self.assertIn("qpc_10mhz", output)

    def test_cli_startup_comparison(self):
        """CLI startup times are compared."""
        output = compare.report(
            fixture("suspect", 100.0, startup_ms=15.0),
            fixture("larpingbeer", 100.0, startup_ms=12.0),
        )
        self.assertIn("CLI --help startup median 15.00 ms versus 12.00 ms.", output)

    def test_mismatched_machine_rejected(self):
        a, b = fixture("suspect", 100.0), fixture("larpingbeer", 90.0)
        b["cpu"] = "other-cpu"
        with self.assertRaisesRegex(ValueError, "cpu"):
            compare.report(a, b)

    def test_mismatched_workload_rejected(self):
        a, b = fixture("suspect", 100.0), fixture("larpingbeer", 90.0)
        b["workloads"][0]["iterations"] = 5
        with self.assertRaises(ValueError):
            compare.report(a, b)

    def test_median_ns_zero_rejected(self):
        a = fixture("suspect", 0.0)
        b = fixture("larpingbeer", 90.0)
        with self.assertRaises(ValueError):
            compare.report(a, b)

    def test_mismatched_schema_rejected(self):
        a = fixture("suspect", 100.0)
        b = fixture("larpingbeer", 90.0)
        b["schema"] = 2
        with self.assertRaisesRegex(ValueError, "schema"):
            compare.report(a, b)


if __name__ == "__main__":
    unittest.main()
