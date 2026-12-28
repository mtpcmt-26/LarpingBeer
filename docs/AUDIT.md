# Audit record

## Scope

The accessible Suspect revision `eb76851d91bfe86e76d40ff6b5d48f49f12894e4` contained 3,880 tree entries. A static pattern scan covered 2,594 files with selected source extensions, including legacy code. It searched for process execution, network access, file operations, unsafe blocks, credential-related terms and dynamic execution. Two initial fetch failures were retried successfully. Pattern matches are review leads and do not establish vulnerabilities.

The local VODKA package was inspected read-only. It contained executables, DLLs, compiled shaders, scripts and configuration, with no engine source available for a source-level audit. The original VODKA GitHub repository returned a DMCA access restriction. No binaries were executed or included. The local binary was not reverse engineered. Manual source review was selective, and gameplay testing was not performed.

## Findings and decisions

| Area | Observation | Action |
| --- | --- | --- |
| Local binary provenance | The inspected launcher, engine and trainer DLL lacked Authenticode signatures. This alone does not establish maliciousness. | Do not redistribute local binaries. Obtain trusted release hashes or signed builds before execution. |
| Runtime verification | The local PowerShell installer checks pinned SHA-256 values and checks DLL signer identities where configured. 29 pinned files matched and eight were absent in the inspected installation. | Treat absent components as unavailable until verified. |
| Runtime installation | The local installer verifies staged files before replacing targets, then replaces each target individually. A failure during replacement can leave a partial installation. | Prefer a versioned staging directory and atomic activation with rollback. |
| Executable lookup | The local installer resolves curl from PATH. A compromised PATH could select an unexpected executable. | Prefer a trusted absolute executable path or a managed HTTP client. |
| Upstream updates | `launcher/src-tauri/src/update.rs` verifies Ed25519 manifests and constrains redirects. | Retain verification. Disable upstream launcher replacement for the branded build. |
| Upstream extraction | `launcher/src-tauri/src/mods/add.rs` checks archive paths, symlinks, duplicate names and limits. | Retain checks and run archive regression tests. |
| Upstream privileges | `launcher/src-tauri/src/tools/elevate.rs` requests Windows elevation for selected operations. | Review each elevated worker and require explicit user consent. |
| UI permission coverage | Upstream lists seven scripts for its static permission check. | Preparation adds both LarpingBeer scripts to the list. Seven permission guard tests passed. |

## Display-aware first-run defaults

Fresh RTX setup now reads the primary display mode already collected by the
launcher and selects the largest supported 16:9 output that fits within it:
720p-class displays receive 1280×720, 1080p receives 1920×1080, 1440p
receives 2560×1440, and 4K receives 3840×2160. Wider displays use the largest
supported 16:9 mode that fits their height. If no supported mode fits an unknown or undersized display, the engine's
own default is left untouched. Existing settings are not overwritten.
The selector has unit coverage for common modes and ultrawide displays. This
is a usability/compatibility improvement, not a rendering-performance claim.

## Hosted verification

- [Windows build](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52338426884) compiled the launcher and Classic engine and passed 89 `suspect-ui` tests.
- [Updated launcher build](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52343479923) compiled the launcher with the legacy intro disabled.
- [WebView2 smoke test](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52345758372) launched that executable and rendered settings, versions, diagnostics and play on a hosted Windows runner.
- [Permission regression tests](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52347724491) passed seven tests, with one preview-generation test ignored.
- [Classic GPU palette test](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52346569976) passed its contrast checks.

## Verification limits

These checks do not establish gameplay compatibility, in-game appearance, performance or a complete security audit. The game installation was inspected read-only and was never executed or modified. The local VODKA package has no available source for a source-level comparison, and its binaries were not executed. The upstream Native engine was not rebuilt or recolored. The launcher can modify files when its game configuration or mod features are used. Review prompts and back up important data before using those features.

## Read-only game metadata review

The inspected manifest reported version 1.0.2.1 and named `game_scarlett_master.exe` with the Scarlett target. The executable had an x64 PE header. The files in the launcher's existing required-file list were present, and the graphics metadata file matched the expected byte count.

A bounded review of the executable's standard import names found several Xbox-specific libraries absent from the game root and Windows system directory. Runtime resolution may involve other locations or the engine. This inspection cannot establish that the game will run. No game executable or installed third-party engine was launched. The full game asset set was not hashed or validated.

LarpingBeer now checks the manifest version and x64 executable header read-only. A mismatch produces a warning; a missing, unreadable or malformed manifest is explicitly reported as unverifiable instead of silently skipping the version check. Header and version matches do not prove compatibility.

## First-run performance defaults

Fresh RTX installations receive 1440p output, DLSS Balanced, an uncapped frame rate, frame generation and ray tracing off, FPS mode on, and 80% draw distance. Existing and imported settings are preserved. The engine's rendering code is unchanged by these defaults.

[Windows regression tests](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52357111975) passed the first-run settings, metadata, permission and carry-over tests. The [updated launcher build](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52357111895) and [WebView smoke test](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52358604071) passed.

The 120 FPS goal and performance relative to VODKA or Suspect remain unmeasured. Equivalent in-game benchmark runs are required to establish either result.

## Workspace and Classic identity verification

The [Windows build](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52364797440)
built the launcher and Classic and verified artifact checksums. It passed
89 shared UI tests and 195 in-game UI tests. The [regression run](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52364797552)
passed snapshot, archive, runtime, signature and permission checks.
The [WebView smoke run](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52374150659)
passed navigation and captured hosted screenshots after fixing active-page
state. These checks do not verify gameplay or GPU performance.

## Runtime and final Windows verification

The [Windows build](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52390382146)
passed the launcher and Classic builds, UI tests and artifact checksum verification.
The [WebView smoke test](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52393830210)
passed navigation and page visibility checks without starting a game.
The [regression suite](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52383152162)
passed on the runtime change. The [interleaved benchmark](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52382370013)
measured the exact 10 MHz timestamp fast path. See [performance evidence](PERFORMANCE.md)
for results and limitations, including the unresolved memory measurement.

[Runtime architecture](RUNTIME.md) describes how the pinned Suspect launcher,
Classic engine, host compatibility and graphics components interact.

The [latest Windows build](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52394469812)
includes the Classic display label and completed successfully. The
[corresponding WebView smoke test](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52398756508)
verified visible pages and Classic branding while retaining Native attribution.

The [final regression run](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52402001751)
passed after updating the preview assertions for the Classic display label.
The final source changes after the Windows package build were limited to those
preview test expectations and documentation.
