# SPDX-License-Identifier: MIT
"""Create signed release metadata from a verified hosted build artifact."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import time
import zipfile

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ROOT = "https://github.com/mtpcmt-26/LarpingBeer/releases/download/"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def make(source, dest, tag, serial, key_text, trusted):
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError("Expected a vMAJOR.MINOR.PATCH tag")
    version = tag[1:]
    key = Ed25519PrivateKey.from_private_bytes(base64.b64decode(key_text, validate=True))
    public = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()
    keys = {line.strip().lower() for line in trusted.splitlines() if line.strip() and not line.strip().startswith("#")}
    if public not in keys:
        raise ValueError("Signing key does not match a committed public key")
    source, dest = Path(source), Path(dest)
    launcher = source / "LarpingBeer-Launcher.exe"
    package = source / "LarpingBeer-Classic-dev.zip"
    with zipfile.ZipFile(package) as z:
        info = json.loads(z.read("build-info.json").decode("utf-8-sig"))
        exe = z.read("bin/victory-suspect.exe")
    if info.get("version") != version or info.get("sha256", "").lower() != sha(exe):
        raise ValueError("Engine version or executable checksum mismatch")
    if not re.fullmatch(r"[0-9]+", str(serial)) or int(serial) < 1:
        raise ValueError("Invalid release serial")
    dest.mkdir(parents=True, exist_ok=True)
    engine_name = f"LarpingBeer-Classic-{version}.zip"
    shutil.copyfile(package, dest / engine_name)
    shutil.copyfile(launcher, dest / "LarpingBeer-Launcher.exe")
    def release(name):
        data = (dest / name).read_bytes()
        return dict(version=version, tag=tag, url=ROOT + tag + "/" + name,
                    size=len(data), sha256=sha(data))
    engine = release(engine_name)
    engine.update(exe_sha256=sha(exe))
    manifest = dict(schema=1, project="larpingbeer", channel="stable", serial=int(serial),
                    expires=int(time.time()) + 30 * 86400, launcher=release("LarpingBeer-Launcher.exe"),
                    engines=[engine])
    payload = (json.dumps(manifest, sort_keys=True, separators=(",", ":")) + "\n").encode()
    (dest / "stable.json").write_bytes(payload)
    (dest / "stable.json.sig").write_text(key.sign(payload).hex() + "\n", encoding="ascii")
    (dest / "SHA256SUMS").write_text("".join(
        sha(p.read_bytes()) + "  " + p.name + "\n" for p in sorted(dest.iterdir())
        if p.is_file() and p.name != "SHA256SUMS"), encoding="ascii")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--serial", required=True, type=int)
    args = parser.parse_args()
    make(args.source, args.output, args.tag, args.serial, os.environ["LB_SIGNING_KEY"],
         Path(__file__).with_name("update-keys.txt").read_text(encoding="ascii"))
