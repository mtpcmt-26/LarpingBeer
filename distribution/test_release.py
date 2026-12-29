# SPDX-License-Identifier: MIT
import base64
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from importlib import import_module

release = import_module("make-release")

class ReleaseTests(unittest.TestCase):
    def test_signed_package_and_rejections(self):
        key = Ed25519PrivateKey.generate()
        raw = key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
        pub = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()
        encoded = base64.b64encode(raw).decode()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, output = root / "input", root / "output"
            source.mkdir()
            (source / "LarpingBeer-Launcher.exe").write_bytes(b"launcher")
            exe = b"engine"
            with zipfile.ZipFile(source / "LarpingBeer-Classic-dev.zip", "w") as z:
                z.writestr("build-info.json", json.dumps(dict(version="3.0.1", sha256=release.sha(exe))))
                z.writestr("bin/victory-suspect.exe", exe)
            with self.assertRaises(ValueError):
                release.make(source, output, "v3.0.1", 1, encoded, "")
            with self.assertRaises(ValueError):
                release.make(source, output, "v3.0.2", 1, encoded, pub)
            release.make(source, output, "v3.0.1", 1, encoded, pub)
            payload = (output / "stable.json").read_bytes()
            key.public_key().verify(bytes.fromhex((output / "stable.json.sig").read_text().strip()), payload)
            self.assertEqual(json.loads(payload)["engines"][0]["exe_sha256"], release.sha(exe))
