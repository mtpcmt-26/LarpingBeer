# SPDX-License-Identifier: MIT
"""Build and verify the Windows portable distribution on a hosted runner."""
import argparse
import hashlib
import json
import re
import stat
from pathlib import Path, PurePosixPath
import shutil
import zipfile

SEED_SHA = "d73799c38733a78cdb1904029cbab50679db32313f56635da717a8e3b1265e13"
SEED_URL = "https://github.com/DKSus17/Suspect/releases/download/v3.1.0/Suspect-Classic-3.1.0.zip"
RUNTIMES = {
    "SDL3.dll": "6cffcf8abea2d0368ac7685e1e9bdf02a4f8d02bc33f623801f5898de70c9aa1",
    "D3D12/D3D12Core.dll": "70a6d47d335b4a15180544c01a35b84474522a369dc582d85fe057313a3aeaa0",
    "fsr/amd_fidelityfx_loader_dx12.dll": "e2191d3c0828be45eb8affd4e3ec0378f2293adc345b772a7170edcf3b021ecb",
    "fsr/amd_fidelityfx_upscaler_dx12.dll": "aad4fccccb29084a655f9a4f9f613bd22c8c03fb4a0f8840148cc6543b4ccace",
    "fsr/amd_fidelityfx_framegeneration_dx12.dll": "e6843252f58b0341a0d80f6a20bc0d840643ee95bc48c22cac08745344577bb6",
    "xess/libxess.dll": "251659dd84a3e84de67c886a4186e01f3eca49b00641906fe38bb6b807e5d5b7",
    "xess/libxess_fg.dll": "ec5e0c65e075570c6ede72618bb666d0be0c2e10b2ea9762c0fe8cb8e375ab27",
    "xess/libxell.dll": "d2030dcd694fda8f2ec7e044b13e6db8f0b56d4ba9113a5efad334e3f3ded8c7",
}
LICENSES = (
    "AMD-FidelityFX-SDK-2.4.0-license.md", "DirectX-Agility-SDK-LICENSE.txt",
    "DirectX-Agility-SDK-distributable-files.txt", "SDL3-LICENSE.txt",
    "Intel-XeSS.txt", "VCRedist-NOTICE.txt", "THIRD-PARTY.txt",
)
CRT = ("msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll")
ENGINE = "LarpingBeer-Classic.zip"
PORTABLE = "LarpingBeer-Windows.zip"

def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def checked_seed(path):
    if digest(path) != SEED_SHA:
        raise ValueError("Runtime seed checksum mismatch")
    with zipfile.ZipFile(path) as z:
        for name, expected in RUNTIMES.items():
            if hashlib.sha256(z.read(name)).hexdigest() != expected:
                raise ValueError("Runtime checksum mismatch: " + name)
        for name in LICENSES:
            z.getinfo("licenses/" + name)

def engine_package(artifact, seed, crt, upstream, output, commit):
    artifact, seed, crt, upstream, output = map(Path, (artifact, seed, crt, upstream, output))
    checked_seed(seed)
    info = json.loads((artifact / "build-info.json").read_text(encoding="utf-8-sig"))
    exe = artifact / "suspect-classic.exe"
    if info.get("project") != "victory-suspect" or digest(exe) != info.get("sha256"):
        raise ValueError("Built engine does not match its metadata")
    if not info.get("cpuTarget") == "x86-64-v3":
        raise ValueError("Expected the portable x86-64-v3 engine")
    for name in CRT:
        if not (crt / name).is_file():
            raise ValueError("Missing Visual C++ runtime: " + name)
    info.update(project="larpingbeer", source_commit=commit)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "x", zipfile.ZIP_DEFLATED, compresslevel=1) as out:
        out.write(exe, "suspect-classic.exe")
        out.writestr("build-info.json", json.dumps(info, indent=2) + "\n")
        out.write(upstream / "engine/LICENSE", "LICENSE")
        out.write(upstream / "engine/NOTICE.md", "NOTICE.md")
        out.writestr("SOURCE.txt", "LarpingBeer source: https://github.com/mtpcmt-26/LarpingBeer/tree/" + commit +
            "\nIncludes the pinned Suspect submodule and tools/prepare.py transformations.\n")
        with zipfile.ZipFile(seed) as z:
            for name in RUNTIMES:
                with z.open(name) as src, out.open(name, "w") as dst:
                    shutil.copyfileobj(src, dst, 1024 * 1024)
            for name in LICENSES:
                out.writestr("licenses/" + name, z.read("licenses/" + name))
        # Only the redistributable CRT directory supplied by Visual Studio is used.
        for path in sorted(crt.glob("*.dll")):
            out.write(path, path.name)
    verify_engine(output)

def member_digest(archive, name):
    h = hashlib.sha256()
    with archive.open(name) as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def verify_engine(path):
    with zipfile.ZipFile(path) as z:
        entries = z.infolist()
        names = [entry.filename for entry in entries]
        required = set(RUNTIMES) | set(CRT) | {"suspect-classic.exe", "build-info.json", "LICENSE", "NOTICE.md", "SOURCE.txt"}
        required |= {"licenses/" + n for n in LICENSES}
        if len(names) > 200 or len(names) != len({n.casefold() for n in names}) or not required.issubset(names):
            raise ValueError("Incomplete or duplicate engine entries")
        for entry in entries:
            name = entry.filename
            # The only variable members are root-level Visual C++ runtime DLLs.
            crt = re.fullmatch(r"(?:concrt|msvcp|vcruntime|vccorlib|vcamp)140(?:_[A-Za-z0-9_]+)?\.dll", name, re.IGNORECASE)
            if (entry.orig_filename != name or stat.S_ISLNK(entry.external_attr >> 16)
                    or (name not in required and not crt) or entry.is_dir()):
                raise ValueError("Unexpected or unsafe engine entry: " + name)
        if sum(e.file_size for e in entries) > 12 << 30 or any(e.file_size > 4 << 30 for e in entries):
            raise ValueError("Engine archive exceeds size limits")
        if z.getinfo("build-info.json").file_size > 64 << 10:
            raise ValueError("Engine metadata is too large")
        info = json.loads(z.read("build-info.json"))
        if (info.get("project") != "larpingbeer"
                or info.get("cpuTarget") != "x86-64-v3"
                or not re.fullmatch(r"[0-9a-f]{40}", str(info.get("source_commit", "")))
                or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][A-Za-z0-9.-]+)?", str(info.get("version", "")))
                or member_digest(z, "suspect-classic.exe") != info.get("sha256")):
            raise ValueError("Engine metadata mismatch")
        for name, sha in RUNTIMES.items():
            if member_digest(z, name) != sha:
                raise ValueError("Packaged runtime mismatch: " + name)
        if z.testzip():
            raise ValueError("Corrupt engine archive")
        return {"files": len(names), "bytes": Path(path).stat().st_size,
                "version": info["version"], "source_commit": info["source_commit"]}

def portable(launcher, engine, output):
    launcher, engine, output = map(Path, (launcher, engine, output))
    verify_engine(engine)
    files = {"LarpingBeer-Launcher.exe": launcher, ENGINE: engine}
    sums = "".join(digest(path) + "  " + name + "\n" for name, path in files.items())
    with zipfile.ZipFile(output, "x", zipfile.ZIP_STORED) as z:
        for name, path in files.items():
            z.write(path, name)
        z.writestr("SHA256SUMS", sums)
        z.writestr("START HERE.txt", "Extract the entire archive into a folder you control.\n"
            "Open LarpingBeer-Launcher.exe, select your game folder and follow setup.\n"
            "Keep LarpingBeer-Classic.zip beside the launcher. Do not extract it.\n"
            "This build is unsigned. Checksums do not authenticate the publisher.\n")
    verify_portable(output)

def verify_portable(path):
    import tempfile
    with zipfile.ZipFile(path) as z:
        expected = {"LarpingBeer-Launcher.exe", ENGINE, "SHA256SUMS", "START HERE.txt"}
        entries = z.infolist()
        if {entry.filename for entry in entries} != expected or len(entries) != len(expected):
            raise ValueError("Invalid portable archive")
        # Portable archives are written with ZIP_STORED. Check metadata before
        # reading or copying any member, including the nested engine archive.
        limits = {"LarpingBeer-Launcher.exe": 512 << 20, ENGINE: 12 << 30,
                  "SHA256SUMS": 4096, "START HERE.txt": 16 << 10}
        for entry in entries:
            if (entry.orig_filename != entry.filename or entry.is_dir()
                    or stat.S_ISLNK(entry.external_attr >> 16)
                    or entry.flag_bits & 1 or entry.compress_type != zipfile.ZIP_STORED
                    or entry.file_size != entry.compress_size
                    or entry.file_size > limits[entry.filename]):
                raise ValueError("Unsafe portable entry: " + entry.filename)
        sums = {}
        for line in z.read("SHA256SUMS").decode("ascii").splitlines():
            match = re.fullmatch(r"([0-9a-f]{64})  ([A-Za-z0-9._-]+)", line)
            if not match or match[2] in sums:
                raise ValueError("Invalid portable checksums")
            sums[match[2]] = match[1]
        if set(sums) != {"LarpingBeer-Launcher.exe", ENGINE}:
            raise ValueError("Invalid portable checksums")
        for name, sha in sums.items():
            h = hashlib.sha256()
            with z.open(name) as src:
                for block in iter(lambda: src.read(1024 * 1024), b""):
                    h.update(block)
            if h.hexdigest() != sha:
                raise ValueError("Portable checksum mismatch")
        # Verify the actual nested archive, using only the hosted runner's temp storage.
        with tempfile.TemporaryDirectory() as temp:
            nested = Path(temp) / ENGINE
            with z.open(ENGINE) as src, nested.open("wb") as dst:
                shutil.copyfileobj(src, dst, 1024 * 1024)
            report = verify_engine(nested)
    return {"archive_bytes": Path(path).stat().st_size, "engine": report, "sha256": digest(path)}

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    e = sub.add_parser("engine")
    for name in ("artifact", "seed", "crt", "upstream", "output", "commit"):
        e.add_argument("--" + name, required=True)
    b = sub.add_parser("portable")
    for name in ("launcher", "engine", "output"):
        b.add_argument("--" + name, required=True)
    v = sub.add_parser("verify")
    v.add_argument("archive")
    args = vars(p.parse_args())
    command = args.pop("command")
    if command == "engine":
        engine_package(**args)
    elif command == "portable":
        portable(**args)
    else:
        print(json.dumps(verify_portable(args["archive"]), indent=2))

if __name__ == "__main__":
    main()
