<p align="center"><img src="docs/media/banner.svg" width="100%" alt="LarpingBeer"></p>

# LarpingBeer

LarpingBeer is a Windows game launcher for your own copy of the game. It is free and open source. No game files are included.

This project is a fork of [Suspect](https://github.com/DKSus17/Suspect). LarpingBeer owns the desktop interface and build overlay; the underlying engine remains derived from upstream Suspect.

## Tech stack

- **Launcher:** Windows Tauri/WebView2 desktop application (HTML/CSS/JavaScript frontend, Rust backend)
- **Engine:** Pinned Suspect revision, licensed GPL-3.0-or-later
- **Overlay:** LarpingBeer-owned build overlay and transformations, MIT licensed
- **Distribution:** Unsigned portable Windows ZIP; signed online updates require publisher key setup

Windows x64, an x86-64-v3 CPU and supported graphics are required. Live gameplay and frame rates remain unverified â€” back up saves before changing mods or settings.

## How to install it

1. Open [the latest release](https://github.com/mtpcmt-26/LarpingBeer/releases/latest).
2. Download **LarpingBeer-Windows.zip**.
3. Extract the entire archive into a folder you control. Do not extract the engine ZIP inside it â€” keep `LarpingBeer-Classic.zip` (or the engine archive) beside the launcher, not unpacked.
4. You now have a folder containing `LarpingBeer-Launcher.exe`, the engine archive, `SHA256SUMS` and `START HERE.txt`.
5. (Optional) Verify the download: compare the SHA-256 of `LarpingBeer-Windows.zip` against `LarpingBeer-Windows.zip.sha256` from the release page. Release checksums detect corruption.
6. Unsigned builds do not authenticate the publisher. None of the programs is signed, so SmartScreen or your antivirus may warn about them. You can check the file first.

LarpingBeer needs Windows x64, an x86-64-v3 CPU and supported graphics.

## How to run it

1. Open **LarpingBeer-Launcher.exe**.
2. On the first page, choose Settings â†’ Game folder and select the folder that contains your game executable.
3. The launcher checks the folder and warns you if the game version is not the supported one. Review the folder check and confirm setup.
4. LarpingBeer verifies the included engine archive and installs the engine into its own data directory. Each engine keeps its own files, caches, settings and saved games.
5. Select **Launch game** when setup is ready. The launcher remembers the last engine you used.
6. With Classic, review your profile in Graphics first: its first launch prepares shaders and can take 30 minutes or more. Later launches take seconds once preparation is done.

## Measured performance

The [Engine CPU baseline](https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/engine-cpu.yml) workflow compares the pinned engine against the prepared LarpingBeer source on the same GitHub-hosted Windows runner (Windows Server 2025, AMD EPYC 9V74 80-Core, Rust 1.98.1), running identical workloads sequentially.

| Workload | Engine median ns | LarpingBeer median ns | Change |
|---|---:|---:|---:|
| Timestamp conversion at 10 MHz | 3.020 | 1.097 | **âˆ’63.7%** |
| Frame finalization at 60 Hz | 28.777 | 10.989 | **âˆ’61.8%** |
| Disabled-recorder frame path | 98.419 | 80.944 | **âˆ’17.8%** |
| Settings parsing | 4212.200 | 3617.650 | **âˆ’14.1%** |
| Frame publication | 7.150 | 7.174 | +0.3% (noise) |
| Snapshot of 64 frames | 397.320 | 396.920 | âˆ’0.1% (noise) |
| Pipeline resolution | 20132.500 | 20509.800 | +1.9% (noise) |

CLI `--help` startup: 14.71 ms â†’ 14.54 ms (slightly faster). Median peak working set: 2,584,576 â†’ 2,488,320 bytes (~3.7% less memory).

These are CPU-only microbenchmarks on a hosted runner. They measure launcher-side and engine-side code, not game rendering, GPU work or frame rate. Small differences need repeated runs on controlled hardware before attributing them to a specific change.

## Online updates

Signed online updates require an Ed25519 publisher key:

- The configured public key lives in `distribution/update-keys.txt`.
- The matching private key must be set as the `LB_SIGNING_KEY` repository secret by the publisher.
- Until that setup is complete, online updates are unavailable and the portable download works without an update service.

See [Platform and release process](docs/PLATFORM.md) for the full release workflow.

## Development and verification

The [Check and build](https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/check.yml) workflow builds and verifies the complete portable archive on hosted Windows. The [WebView smoke workflow](https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/webview-smoke.yml) exercises the built launcher.

- [Platform and release process](docs/PLATFORM.md)
- [Windows quick start](docs/QUICKSTART-WINDOWS.md)
- [Build instructions](docs/BUILD.md)
- [Runtime architecture](docs/RUNTIME.md)
- [Feature inventory](docs/FEATURES.md)
- [Performance evidence](docs/PERFORMANCE.md)
- [Security](docs/SECURITY.md)
- [Licenses and attribution](NOTICE.md)

LarpingBeer-owned launcher and tooling code is MIT licensed. The inherited engine and workspace retain their upstream licenses.
