<p align="center"><img src="docs/media/banner.svg" width="100%" alt="LarpingBeer"></p>

# LarpingBeer

A Windows game launcher and Classic compatibility workspace built on a pinned
[Suspect](https://github.com/DKSus17/Suspect) engine. LarpingBeer owns the desktop
interface and build overlay. The engine remains derived from Suspect.

## Windows download

Open [the latest release](https://github.com/mtpcmt-26/LarpingBeer/releases/latest)
and download **LarpingBeer-Windows.zip**. Extract the entire archive, open
**LarpingBeer-Launcher.exe** and follow the setup screen. Keep
LarpingBeer-Classic.zip beside the launcher. Setup verifies and installs the
included engine after you confirm your game folder.

The download requires Windows x64, an x86-64-v3 CPU and supported graphics.
Classic targets NVIDIA hardware and game version 1.0.2.1. See the
[compatibility matrix](docs/COMPATIBILITY.md). Live gameplay and frame rates
remain unverified. Back up saves before changing mods or settings.

Release checksums detect corruption. Unsigned builds do not authenticate the
publisher. Signed online updates require the publisher setup described in
[platform setup](docs/PLATFORM.md).

## Development and verification

The [Check and build](https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/check.yml)
workflow builds and verifies the complete portable archive on hosted Windows.
The [WebView smoke workflow](https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/webview-smoke.yml)
exercises the built launcher. Development artifacts are available from the
workflow run. The portable release workflow checks both runs before publishing.

- [Platform and release process](docs/PLATFORM.md)
- [Windows quick start](docs/QUICKSTART-WINDOWS.md)
- [Build instructions](docs/BUILD.md)
- [Runtime architecture](docs/RUNTIME.md)
- [Feature inventory](docs/FEATURES.md)
- [Performance evidence](docs/PERFORMANCE.md)
- [Security](docs/SECURITY.md)
- [Licenses and attribution](NOTICE.md)

No game files are included. LarpingBeer-owned launcher and tooling code is MIT
licensed. The inherited engine and workspace retain their upstream licenses.
