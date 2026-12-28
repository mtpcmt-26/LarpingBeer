# SPDX-License-Identifier: MIT
"""Create or verify a flat SHA256SUMS file for hosted release artifacts.

Checksums detect corruption. They do not authenticate an unsigned publisher.
"""
import argparse
import hashlib
import hmac
import re
import sys
from pathlib import Path

MANIFEST = "SHA256SUMS"
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
LINE = re.compile(r"([0-9a-f]{64})  ([A-Za-z0-9][A-Za-z0-9._-]*)")


def files_in(directory):
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("Release directory must be a real directory")
    files = {}
    for item in directory.iterdir():
        if item.is_symlink() or not item.is_file() or not NAME.fullmatch(item.name):
            raise ValueError("Unexpected release entry: " + item.name)
        if item.name != MANIFEST:
            files[item.name] = item
    if not files:
        raise ValueError("Release directory is empty")
    return files


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def parse_manifest(text):
    entries = {}
    for line in text.splitlines():
        match = LINE.fullmatch(line)
        if not match or match[2] == MANIFEST or match[2] in entries:
            raise ValueError("Invalid or duplicate checksum entry")
        entries[match[2]] = match[1]
    if not entries:
        raise ValueError("Checksum manifest is empty")
    return entries


def generate(directory):
    files = files_in(directory)
    lines = [digest(files[name]) + "  " + name for name in sorted(files)]
    # Exclusive creation avoids overwriting an existing manifest or following a link.
    with (directory / MANIFEST).open("x", encoding="ascii", newline="\n") as output:
        output.write("\n".join(lines) + "\n")


def verify(directory):
    files = files_in(directory)
    manifest = directory / MANIFEST
    if manifest.is_symlink() or not manifest.is_file():
        raise ValueError("Checksum manifest is missing or unsafe")
    entries = parse_manifest(manifest.read_text(encoding="ascii"))
    if set(entries) != set(files):
        raise ValueError("Release files differ from the checksum manifest")
    for name, path in files.items():
        if not hmac.compare_digest(entries[name], digest(path)):
            raise ValueError("Checksum mismatch: " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    try:
        (verify if args.verify else generate)(args.directory)
    except (OSError, ValueError, UnicodeError) as error:
        print(error, file=sys.stderr)
        return 1
    print("Checksums verified" if args.verify else "Checksums created")
    return 0


if __name__ == "__main__":
    sys.exit(main())
