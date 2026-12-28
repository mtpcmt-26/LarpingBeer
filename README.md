<p align="center"><img src="docs/media/banner.svg" width="100%" alt="LarpingBeer"></p>

<p align="center"><strong>LarpingBeer</strong><br>Windows x64 launcher and Classic engine customization</p>

<p align="center">
<a href=".github/workflows/check.yml"><img src="https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/check.yml/badge.svg?branch=main" alt="Check and build"></a>
<a href=".github/workflows/audit.yml"><img src="https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/audit.yml/badge.svg?branch=main" alt="Regression tests"></a>
<a href=".github/workflows/webview-smoke.yml"><img src="https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/webview-smoke.yml/badge.svg?branch=main" alt="WebView smoke"></a>
<a href="NOTICE.md"><img src="https://img.shields.io/badge/license-MIT%20%2B%20GPL--3.0-ffba52?labelColor=191b18" alt="Licenses"></a>
</p>

<p align="center">
<a href="#getting-started">Getting started</a> · <a href="docs/FEATURES.md">Features</a> ·
<a href="docs/SETTINGS.md">Settings</a> · <a href="docs/ARCHITECTURE.md">Architecture</a> ·
<a href="docs/BUILD.md">Build</a> · <a href="docs/AUDIT.md">Verification</a> · <a href="NOTICE.md">Credits</a>
</p>

LarpingBeer provides a custom Windows launcher and Classic engine branding
on top of a pinned [Suspect](https://github.com/DKSus17/Suspect) source
revision. Its workspace navigation, three-bar mark and amber palette connect
the launcher and Classic interface. No game files are included.

## Getting started

1. Open [Check and build](https://github.com/mtpcmt-26/LarpingBeer/actions/workflows/check.yml).
   Run the workflow with **Also build the Windows Classic engine** enabled, or
   select a successful run that built it.
2. Download the `larpingbeer-windows` artifact from that run. GitHub may
   require sign-in. Verify its `SHA256SUMS` before use. Builds are unsigned
   development artifacts and checksums alone do not prove publisher identity.
3. Extract into a location you control. Open `LarpingBeer-Launcher.exe`.
4. Select your own supported game installation in **Settings**. Review
   **Versions** to import `LarpingBeer-Classic-dev.zip` or install a compatible
   engine. The development ZIP excludes third-party runtimes. See
   [build instructions](docs/BUILD.md) for requirements.
5. Review graphics and other settings before selecting **Play**.

Back up important saves first. Configuration, restore, mod and system tools
can change files or system settings when used. Review their prompts.

## Features

- Workspace sections for play, graphics, performance, mods, library,
  settings and support, with keyboard navigation.
- Classic settings, profiles, diagnostics, snapshots, save and mod management
  inherited from the pinned source.
- Manifest and executable metadata warnings, plus display-aware first-run
  RTX settings that select a supported resolution for the detected monitor.
- Hosted builds, regression tests, WebView screenshots and artifact checksums.

See the [compatibility matrix](docs/COMPATIBILITY.md), [performance evidence](docs/PERFORMANCE.md) and [runtime architecture](docs/RUNTIME.md). See the [feature inventory](docs/FEATURES.md) for implementation status and
verification limits. The [settings index](docs/SETTINGS.md) lists registered
graphics and engine options.

## Compatibility and performance

The Classic engine targets game version 1.0.2.1 and has upstream hardware
requirements. Native is a separate upstream product and is not rebranded here.
See the [upstream compatibility guide](https://github.com/DKSus17/Suspect/blob/eb76851d91bfe86e76d40ff6b5d48f49f12894e4/docs/COMPATIBILITY.md).

Fresh RTX installations select the largest supported 16:9 resolution that
fits the detected primary display (up to 4K), with DLSS Balanced, frame
generation and ray tracing off, FPS mode on and 80% draw distance. VSync is
off and the frame cap is unlimited. Existing settings are preserved. VSync
off can cause tearing. Actual frame rate depends on hardware and scene complexity.

The Windows development package includes a Zen 5-specialized engine binary
alongside the universal build; the runtime launcher selects it only after
checking CPU feature support. Its real-game performance uplift remains
unmeasured. Game launch, in-game appearance and 120 FPS have not been verified.
No end-to-end game performance advantage over VODKA or Suspect has been measured.
The [CPU benchmark](docs/PERFORMANCE.md) measures a narrower timestamp conversion improvement.

## Verification

The [audit record](docs/AUDIT.md) distinguishes hosted checks from unverified
game behavior. The [WebView smoke workflow](.github/workflows/webview-smoke.yml)
captures interface evidence without launching a game. Builds remain development
artifacts until release and corresponding-source requirements are met.

## Source and licenses

See [build instructions](docs/BUILD.md) for the disposable-checkout workflow.
Original overlay and preparation code is MIT licensed. The pinned upstream
source and modifications retain their applicable licenses, including
GPL-3.0-or-later. See [NOTICE.md](NOTICE.md) for attribution and distribution
requirements. No VODKA binaries or proprietary game files are included.
