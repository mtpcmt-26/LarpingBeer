<p align="center"><img src="docs/media/banner.svg" width="100%" alt="LarpingBeer"></p>

# LarpingBeer

A Windows launcher and Classic compatibility workspace built on a pinned
[Suspect](https://github.com/DKSus17/Suspect) engine. The primary launcher is
maintained in `launcher/`. The inherited advanced workspace remains accessible
from each section.

## Get started

1. Open [Check and build](https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/check.yml)
   and select a successful full Windows build.
2. Download the `larpingbeer-windows` artifact, extract it and verify
   `SHA256SUMS`. Development builds are unsigned.
3. Open `LarpingBeer-Launcher.exe` and select your game folder.
4. Open Engines to check the signed LarpingBeer release channel. If no publisher
   key or stable release has been configured, automatic installation is
   unavailable. See [platform setup](docs/PLATFORM.md).

Back up saves before changing configuration or mods. The supported game and
hardware requirements are described in the [compatibility matrix](docs/COMPATIBILITY.md).
Classic targets NVIDIA hardware and game version 1.0.2.1. Actual gameplay and
120 FPS at 1440p remain unverified.

## Documentation

- [Platform architecture, installation and release process](docs/PLATFORM.md)
- [Windows quick start](docs/QUICKSTART-WINDOWS.md)
- [Build instructions](docs/BUILD.md)
- [Runtime architecture](docs/RUNTIME.md)
- [Feature inventory](docs/FEATURES.md)
- [Settings index](docs/SETTINGS.md)
- [Performance evidence](docs/PERFORMANCE.md)
- [Security](docs/SECURITY.md)
- [Audit record](docs/AUDIT.md)
- [Licenses and attribution](NOTICE.md)

The Classic engine and inherited workspace retain their upstream licenses.
LarpingBeer-owned launcher and tooling code is MIT licensed. No game files
are included.
