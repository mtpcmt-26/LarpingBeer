<p align="center"><img src="docs/media/banner.svg" width="100%" alt="LarpingBeer"></p>

# LarpingBeer

**LarpingBeer** is a Windows game launcher and Classic compatibility workspace built on a pinned [Suspect](https://github.com/DKSus17/Suspect) engine submodule. LarpingBeer owns the desktop interface and build overlay; the engine remains derived from upstream Suspect.

## Tech stack (honest)

- **Launcher:** Windows Tauri/WebView2 desktop application (HTML/CSS/JavaScript frontend, Rust backend)
- **Engine:** [Suspect](https://github.com/DKSus17/Suspect) pinned at revision `eb76851d91bfe86e76d40ff6b5d48f49f12894e4`, licensed GPL-3.0-or-later
- **Overlay:** LarpingBeer-owned build overlay and transformations, MIT licensed
- **Distribution:** Unsigned portable Windows ZIP; signed online updates require publisher key setup

No game files are included. LarpingBeer-owned launcher and tooling code is MIT licensed. The inherited engine and workspace retain their upstream licenses.

## Windows download â€” install and run

1. Open [the latest release](https://github.com/mtpcmt-26/LarpingBeer/releases/latest).
2. Download **LarpingBeer-Windows.zip**.
3. Extract the entire archive into a folder you control.
4. Open **LarpingBeer-Launcher.exe**. Keep **LarpingBeer-Classic.zip** beside the launcher.
5. Select **Start setup**, choose a detected folder or browse to your game folder, review the folder check, and confirm setup.
6. LarpingBeer verifies the included engine archive and installs it. Select **Launch game** when setup is ready.

The download requires Windows x64, an x86-64-v3 CPU and supported graphics. Classic targets NVIDIA hardware and game version 1.0.2.1. See the [compatibility matrix](docs/COMPATIBILITY.md). Live gameplay and frame rates remain unverified â€” back up saves before changing mods or settings.

Release checksums detect corruption. Unsigned builds do not authenticate the publisher.

## Online updates

Signed online updates require an Ed25519 publisher key:

- The configured public key lives in `distribution/update-keys.txt`.
- The matching private key must be set as the `LB_SIGNING_KEY` repository secret by the publisher.
- Until that setup is complete, online updates are unavailable and the portable download works without an update service.

See [Platform and release process](docs/PLATFORM.md) for the full release workflow.

## Development and verification

The [Check and build](https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/check.yml) workflow builds and verifies the complete portable archive on hosted Windows. The [WebView smoke workflow](https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/webview-smoke.yml) exercises the built launcher. The [Engine CPU baseline](https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/engine-cpu.yml) workflow compares pinned Suspect against the prepared LarpingBeer source on the same hosted runner and publishes raw benchmark reports.

- [Platform and release process](docs/PLATFORM.md)
- [Windows quick start](docs/QUICKSTART-WINDOWS.md)
- [Build instructions](docs/BUILD.md)
- [Runtime architecture](docs/RUNTIME.md)
- [Feature inventory](docs/FEATURES.md)
- [Performance evidence](docs/PERFORMANCE.md)
- [Security](docs/SECURITY.md)
- [Licenses and attribution](NOTICE.md)
