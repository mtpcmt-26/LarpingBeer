# Audit record

## Scope

The accessible Suspect revision `eb76851d91bfe86e76d40ff6b5d48f49f12894e4` contained 3,880 tree entries. A static pattern scan covered 2,594 files with selected source extensions, including legacy code. It searched for process execution, network access, file operations, unsafe blocks, credential-related terms and dynamic execution. Two initial fetch failures were retried successfully. Pattern matches are review leads and do not establish vulnerabilities.

The local VODKA package was inspected read-only. It contained executables, DLLs, compiled shaders, scripts and configuration, with no engine source available for a source-level audit. The original VODKA GitHub repository returned a DMCA access restriction. No binaries were executed or included. A full manual code audit, binary reverse engineering, build verification and gameplay testing remain incomplete.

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
| UI permission coverage | `launcher/src-tauri/src/uiacl.rs` lists seven scripts for its static permission check. Other scripts in the page are outside that list. | Extend coverage when adding UI scripts and test actual Tauri permissions. |

## Verification limits

The hosted check validates deterministic patch application and JavaScript syntax. Windows compilation and the optional Classic UI tests run only when the build workflow is dispatched. The modified in-game palette has no visual or performance validation yet. Upstream tests and snapshots may require updates for the new palette. No claim of a complete security audit or superior runtime performance is made.
