# SPDX-License-Identifier: MIT
"""Compare two hosted benchmark reports without asserting statistical significance."""
import argparse
import json
from pathlib import Path
from statistics import median


def report(a, b):
    if a["schema"] != 1 or b["schema"] != 1:
        raise ValueError("Unsupported benchmark schema")
    for key in ("upstream_revision", "repository_commit", "cpu", "os", "rust"):
        if a[key] != b[key]:
            raise ValueError("Incomparable reports: " + key)
    left = {m["name"]: m for m in a["workloads"]}
    right = {m["name"]: m for m in b["workloads"]}
    if len(left) != len(a["workloads"]) or len(right) != len(b["workloads"]) or not left or set(left) != set(right):
        raise ValueError("Workload names differ")
    lines = ["# Hosted CPU benchmark comparison", "",
             "| Workload | Suspect median ns | LarpingBeer median ns | Change |",
             "| --- | ---: | ---: | ---: |"]
    for name in sorted(left):
        x, y = left[name]["median_ns"], right[name]["median_ns"]
        if x <= 0 or y <= 0 or left[name]["iterations"] != right[name]["iterations"]:
            raise ValueError("Invalid or mismatched workload " + name)
        lines.append(f"| {name} | {x:.3f} | {y:.3f} | {(y / x - 1) * 100:+.1f}% |")
    x = median(r["elapsed_ms"] for r in a["cli_help_startup"])
    y = median(r["elapsed_ms"] for r in b["cli_help_startup"])
    lines += ["", f"CLI --help startup median {x:.2f} ms versus {y:.2f} ms."]
    for key, unit in (("cpu_ms", "ms"), ("peak_working_set_bytes", "bytes")):
        values = [[r[key] for r in item["cli_help_startup"] if r[key] is not None] for item in (a, b)]
        if all(values):
            lines.append(f"Median {key} {median(values[0]):.2f} {unit} versus {median(values[1]):.2f} {unit}.")
        else:
            lines.append(f"{key} unavailable on at least one run.")
    lines += ["",
              "", "Negative change means less time. Runs are sequential on one hosted CPU.",
              "These measurements exclude game rendering, GPU work and VODKA."]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    a, b = [json.loads((args.directory / (n + ".json")).read_text(encoding="utf-8-sig"))
            for n in ("suspect", "larpingbeer")]
    print(report(a, b), end="")


if __name__ == "__main__":
    main()
