<p align="center"><img src="docs/media/banner.svg" width="100%" alt="LarpingBeer"></p>

<p align="center"><strong>LarpingBeer</strong><br>
Windows x64 &nbsp; · &nbsp; Amber launcher &nbsp; · &nbsp; Classic engine customization</p>

<p align="center">
  <a href="https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/check.yml"><img src="https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/check.yml/badge.svg?branch=main" alt="Check and build"></a>
  <a href="https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/audit.yml"><img src="https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/audit.yml/badge.svg?branch=main" alt="Audit regression tests"></a>
  <a href="https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/webview-smoke.yml"><img src="https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/webview-smoke.yml/badge.svg?branch=main" alt="WebView smoke test"></a>
  <a href="NOTICE.md"><img src="https://img.shields.io/badge/license-MIT%20%2B%20GPL--3.0-ffba52?labelColor=191b18" alt="MIT and GPL licenses"></a>
</p>

<p align="center">
  <a href="#get-started">Get started</a> &nbsp; · &nbsp;
  <a href="#features">Features</a> &nbsp; · &nbsp;
  <a href="#compatibility">Compatibility</a> &nbsp; · &nbsp;
  <a href="#verification">Verification</a> &nbsp; · &nbsp;
  <a href="#build-from-source">Build</a> &nbsp; · &nbsp;
  <a href="#license-and-notices">Credits</a>
</p>

<p align="center"><strong>
  <a href="https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52357111895">Windows launcher artifact</a> &nbsp; · &nbsp;
  <a href="https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52338426884">Classic engine artifact</a>
</strong><br>
<a href="docs/AUDIT.md">Audit and test results</a> &nbsp; · &nbsp; <a href="NOTICE.md">Attribution</a></p>

LarpingBeer customizes the [Suspect](https://github.com/DKSus17/Suspect) Windows launcher and Classic engine with a new amber interface, section-based navigation and matching in-game colors. It retains the upstream launcher controller and engine settings. No game files are included.

## Get started

1. Open the [launcher build](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52357111895) and download `larpingbeer-windows` from **Artifacts**. GitHub may require sign-in.
2. For the customized Classic engine, download `larpingbeer-windows` from the [Windows launcher and engine build](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52338426884). That artifact contains the launcher and `suspect-classic.exe`.
3. Extract the artifacts in a disposable location. The executables are development builds and are unsigned.
4. Open `LarpingBeer-Launcher.exe`. Select your own game folder in **Settings** and review the options in **Versions** before installing or importing anything.
5. Choose the engine and review your settings before selecting **Play**.

Artifacts can expire. To build fresh copies, use **Actions → Check and build → Run workflow** and enable **Also build the Windows Classic engine**.

**Back up saves first.** Game configuration, imports, restores and mod operations can modify files on the machine where the launcher runs. Review prompts before proceeding.

## Features

| Area | What is included |
| --- | --- |
| **Launcher** | Amber interface, custom icon, grouped sidebar and keyboard-accessible navigation |
| **Graphics** | Upstream Classic graphics settings, presets and hardware information |
| **Library** | Upstream version, save, storage and mod management pages |
| **Classic** | Matching amber colors in the shared UI and GPU overlay |
| **Data** | Separate launcher data under `%LOCALAPPDATA%\LarpingBeer` by default |
| **Updates** | Upstream signed engine manifest support where available. Launcher self-replacement is disabled. |

The upstream Native engine is available through upstream mechanisms where supported. It is not rebuilt or recolored by this project.

### First-run performance defaults

Fresh Classic installations on an RTX card start with 2560 × 1440 output, DLSS Balanced, frame generation off, ray tracing off, FPS mode on and 80% draw distance. VSync is off and the frame cap is unlimited, allowing more than 120 rendered FPS when hardware permits. VSync off can cause tearing. No profile selection is required.

Existing settings and imported configurations are preserved. Other GPUs retain upstream defaults. These settings are a starting point for the 120 FPS goal. Actual frame rates and image quality depend on the scene and hardware. Use the benchmark tools to compare equivalent runs before making performance claims.

## Compatibility

| Component | Status |
| --- | --- |
| **Windows** | Windows x64 launcher compiled and tested in WebView2 on a hosted runner |
| **Classic** | Upstream NVIDIA-focused engine compiled on Windows. In-game operation remains unverified. |
| **Native** | Separate upstream product. Hardware requirements and support follow [Suspect](https://github.com/DKSus17/Suspect/blob/main/docs/COMPATIBILITY.md). |
| **Game** | Upstream targets game version 1.0.2.1. A read-only metadata inspection was performed. No game was launched. |

See the [upstream compatibility guide](https://github.com/DKSus17/Suspect/blob/main/docs/COMPATIBILITY.md) for hardware requirements. No performance improvement is claimed without in-game measurements.

## Verification

| Check | Result |
| --- | --- |
| [Windows launcher and Classic build](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52338426884) | Passed, including 89 Classic UI tests |
| [Updated launcher build](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52357111895) | Passed |
| [WebView2 navigation smoke test](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52358604071) | Passed for play, settings, versions and diagnostics |
| [First-run defaults and permission tests](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52357111975) | Passed on hosted Windows runners |

### Known limitations

- The local VODKA package was available as binaries only. Its private changes were not merged or verified against source.
- Gameplay, in-game appearance and performance have not been verified.
- The launcher and engine builds are unsigned development artifacts. There is no LarpingBeer signed update channel.
- The audit includes automated scanning and selective manual review. A complete security audit remains outstanding.

## Build from source

The repository pins Suspect as a submodule at `vendor/suspect`. The preparation script applies the overlay to a clean, disposable checkout.

```sh
git clone --recurse-submodules https://github.com/mtpcmt-26/LarpingBeer.git
cd LarpingBeer
python -B tools/prepare.py --check
```

The check makes no changes. Running `python -B tools/prepare.py` applies the transformations to the submodule. Use a disposable build environment. The [hosted workflow](.github/workflows/check.yml) handles preparation and Windows builds automatically.

## License and notices

Original LarpingBeer overlay and preparation code is MIT licensed. The pinned Suspect source and modifications retain their applicable upstream licenses, including GPL-3.0-or-later. Suspect credits VODKA-derived work in Classic. Third-party runtimes have separate terms.

[License](LICENSE) &nbsp; · &nbsp; [Attribution and distribution](NOTICE.md) &nbsp; · &nbsp; [Audit report](docs/AUDIT.md) &nbsp; · &nbsp; [Suspect notices](https://github.com/DKSus17/Suspect/blob/eb76851d91bfe86e76d40ff6b5d48f49f12894e4/NOTICE.md)

LarpingBeer is independent of the game publisher and upstream projects.
