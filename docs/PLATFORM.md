# LarpingBeer platform

## Architecture

The LarpingBeer-owned launcher in launcher/ uses local HTML, CSS and JavaScript
with a Tauri command bridge. It groups navigation by workspace, tuning, library
and system tasks. The first-run flow finds known Steam and Epic locations or
accepts a browsed folder, displays read-only validation, and asks before saving
configuration and installing the included engine.

The full inherited workspace remains accessible for advanced controls and
existing workflows. The engine and Rust backend derive from the pinned Suspect
revision in [NOTICE](../NOTICE.md). Preparation applies checked transformations
in a disposable build checkout. Native remains a separate upstream product.

## Setup and recovery

The complete portable download contains a launcher and Classic archive.
The launcher embeds the archive hash and verifies it before installation.
Installation uses the existing staged engine installer and preserves existing
versions. Configuration is backed up before first-run changes. Keep the
launcher and engine archive together. If verification fails, extract a fresh
copy of the full download.

## Updates

The inherited updater verifies signed manifests, expiry, serial, allowed
repository addresses, file size and SHA-256. It stages engine installs beside
existing versions and retains the launcher replacement recovery mechanism.
A checksum alone does not authenticate a publisher.

Online updates require an owner-provisioned Ed25519 public key in
distribution/update-keys.txt and a matching base64 private key in the protected
release-signing environment secret LB_SIGNING_KEY. Protect the environment and
release tags. Run the signed release workflow using matching successful build
and smoke runs, review the draft, and publish signed stable metadata. Refresh
metadata before its 30-day expiry. Until that setup is complete, online updates
are unavailable. The portable download works without an update service.

## Performance

The launcher uses event-driven state and loads detailed settings on demand.
Status updates do not rebuild the current view. The browser workflow compares
status-update cost against a pinned earlier revision and records timings and
element counts in launcher-performance.json. The WebView smoke workflow records
navigation and idle metrics. These measurements cover the launcher only.
Game FPS, GPU utilization and physical hardware behavior require live testing.

## Release limits

The portable build is unsigned. Visual Studio runtime redistribution is subject
to Microsoft's terms. Optional NVIDIA SDK files are excluded. The game,
publisher signing key and live hardware validation are not supplied by this
repository. Review the [security notes](SECURITY.md) before publishing.

## Hosted verification evidence

The Windows portable build and WebView smoke workflow record the actual
artifact size and checksums in their logs. The browser benchmark measures
120 status updates over seven batches using a fixture. On the verified
9bf7613 build the median was 5.7 ms before and 0.4 ms after, with 5,760 and
zero created elements respectively. This measures DOM updates only.

The same build's WebView smoke recorded 229 ms to DOM interactive and
244.5 ms to load. Automated navigation took 36–48 ms in that run.
These values depend on the hosted machine and do not measure gameplay.
