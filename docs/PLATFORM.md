# LarpingBeer platform

## Architecture

The primary desktop interface is the LarpingBeer-owned `launcher/` directory.
Its modules separate the Tauri command bridge, state, views, detail controls and
application actions. It uses local CSS and DOM elements without a frontend
framework or remote resources. The shell reads hardware and installation data
from the existing Rust commands. Writes require an explicit action and
confirmation for settings, installation and launch.

The interface includes a locally generated WebGL instrument with an SVG fallback.
It renders on demand, pauses when hidden, respects reduced motion, and limits
pixel density. Status changes update the relevant elements without rebuilding
the page. The launcher offers direct controls for selected settings, managed
mods, diagnostics, storage measurement and backups.

The full inherited workspace remains available from each section for advanced
controls, backup restoration, mod operations and other existing workflows.
The workspace retains its own upstream controller and applicable licenses.
The Classic engine and Rust backend are based on the pinned Suspect revision
listed in [NOTICE](../NOTICE.md). Native remains a separate upstream product;
this project does not distribute or update it.

The preparation script builds the two entry points in a disposable checkout.
It changes the update endpoint to the LarpingBeer repository, removes embedded
upstream release offers and uses the committed LarpingBeer verification keys.
The engine and launcher still use upstream Rust installation and replacement
mechanisms. See [architecture](ARCHITECTURE.md) and [security](SECURITY.md).

## First run

Open the launcher, select the game folder and review the detected hardware.
Open Engines and check releases. Once a signed stable release is available,
install Classic and select it. The launcher asks before downloading or changing
settings. Use Play when the installation and launch checks pass. Existing
settings remain in the LarpingBeer data directory.

Release checks require a configured publisher key and an unexpired published
manifest. Until the publisher completes setup, checking or installing a
release cannot succeed. No upstream engine download is substituted.

## Release setup and publishing

1. Generate an Ed25519 signing key in a trusted environment. Commit only its
   raw 32-byte public key as 64 hexadecimal characters on a line in
   `distribution/update-keys.txt`. Keep the base64-encoded raw 32-byte private
   key in the protected GitHub environment secret `LB_SIGNING_KEY` for the
   `release-signing` environment. Configure environment reviewers and protect
   the main branch and release tags.
2. Build the exact tagged main commit using the full Windows verification
   workflow. Require a successful WebView smoke run for the same commit.
   The engine build version must match the tag without its leading `v`.
3. Run **Prepare and publish signed release** with the tag and the successful
   build and smoke run IDs. The workflow checks provenance, verifies artifact
   checksums, checks the engine hash, tests signing and creates a draft
   prerelease with signed metadata and assets.
4. Review dependency availability, licenses and actual hardware/game results
   before publishing. Promote the draft to a stable GitHub release only after
   that review. The launcher reads the latest stable release's `stable.json`
   and detached signature. Drafts and prereleases are not the stable channel.

The manifest expires after 30 days. Publish fresh signed metadata before expiry.
The client verifies Ed25519 signatures, expiry, serial, allowed repository
addresses, size and SHA-256 before installing. Downloads use the inherited
resumable staging mechanism. Launcher replacement uses the inherited swap,
restart and rollback mechanism. Interrupted engine extraction uses a separate
staging directory. Checksums alone do not authenticate a publisher.

## Performance and limitations

The shell uses event-driven state and loads settings and diagnostics on demand.
It does not continuously poll hardware. The browser check compares status-update
costs against the previous launcher using the same fixture. It captures layouts
at desktop and smaller window sizes and uploads the measurements and screenshots
as CI artifacts. These checks do not measure gameplay. They cannot establish gameplay FPS,
GPU utilization, frame pacing or 1% lows on a user's machine. See
[performance evidence](PERFORMANCE.md) for measured results and limitations.

No stable release or signing key is provisioned by this repository. Third-party
runtime libraries are excluded from development packages. Verify runtime
requirements in [build instructions](BUILD.md) before attempting a release.
Hardware-specific Zen 5 builds remain optional and must not be selected solely
on a feature flag without validated compatibility.
