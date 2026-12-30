# SPDX-License-Identifier: MIT
"""Check public crates.io lockfile versions against OSV without installing packages."""
import argparse
import json
from pathlib import Path
import sys
import tomllib
import urllib.request

ENDPOINT = "https://api.osv.dev/v1/querybatch"
BATCH = 100
REGISTRIES = {
    "registry+https://github.com/rust-lang/crates.io-index",
    "registry+https://index.crates.io/",
}


def inventory(paths):
    crates, other = set(), set()
    for path in paths:
        with Path(path).open("rb") as stream:
            lock = tomllib.load(stream)
        for package in lock.get("package", []):
            source = package.get("source", "")
            if source in REGISTRIES:
                crates.add((package["name"], package["version"]))
            elif source:
                other.add((package["name"], package["version"], source))
    return sorted(crates), sorted(other)


def request_batch(crates):
    data = json.dumps({"queries": [
        {"package": {"ecosystem": "crates.io", "name": name}, "version": version}
        for name, version in crates
    ]}).encode()
    req = urllib.request.Request(ENDPOINT, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as response:
        body = response.read(10 * 1024 * 1024 + 1)
    if len(body) > 10 * 1024 * 1024:
        raise ValueError("OSV response exceeds limit")
    return json.loads(body)["results"]


def scan(crates, query=request_batch):
    findings = []
    for start in range(0, len(crates), BATCH):
        batch = crates[start:start + BATCH]
        results = query(batch)
        if len(results) != len(batch):
            raise ValueError("OSV result count does not match query")
        for (name, version), result in zip(batch, results):
            for item in result.get("vulns", []):
                findings.append({"name": name, "version": version, "id": item["id"]})
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("locks", nargs="+", type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    crates, other = inventory(args.locks)
    if not crates:
        raise ValueError("No crates.io packages found")
    findings = scan(crates)
    report = {"crates_checked": len(crates), "other_sources_not_scanned": other,
              "advisories": findings,
              "scope": "Lockfile versions, including inactive targets and features. Reachability requires triage."}
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Checked {len(crates)} crate versions, found {len(findings)} advisory matches.")
    for item in findings:
        print(f"{item['name']} {item['version']} {item['id']}")
    if other:
        print(f"{len(other)} non-crates.io dependencies require separate review.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
