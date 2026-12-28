# Build and distribution

## Hosted build

Use **Actions → Check and build → Run workflow** on GitHub. Enable
**Also build the Windows Classic engine** for the launcher and Classic
executable. The workflow checks preparation, builds on a hosted Windows runner
and uploads `larpingbeer-windows` with SHA-256 checksums. A push with
`[verify-windows]` in its commit message also builds Classic.
A push with `[smoke-windows]` builds the launcher only. The WebView smoke
workflow follows successful qualifying builds and uploads screenshots.

The hosted Classic build includes an importable
`LarpingBeer-Classic-dev.zip` with the source-built executable, build
information and notices. It excludes third-party runtime binaries. A complete
installation also requires the supported runtimes, obtained under their
applicable terms. Review the launcher's runtime checks before starting.
The upstream `scripts/package-engine.ps1` documents the pinned runtime inputs
and produces a complete package when authorized inputs are available.

## Source build

Use a disposable checkout on a build machine with Git, Python 3, Node.js,
Windows x64, WebView2 build prerequisites and Rust 1.98.1. The upstream engine
also requires its documented compiler and SDK prerequisites. The hosted
workflow is the reference for the commands and toolchain.

```sh
git clone --recurse-submodules https://github.com/mtpcmt-26/LarpingBeer.git
cd LarpingBeer
python -B -m unittest discover -s tests -v
python -B tools/prepare.py --check
```

Preparation writes into the submodule in that checkout.

```sh
python -B tools/prepare.py
```

On Windows, run `vendor/suspect/scripts/build-launcher.ps1`. For Classic,
run `vendor/suspect/scripts/build-engine.ps1 -CargoProfile release -Jobs 2 -AllowDirty`.
The generated submodule modifications are expected. The scripts and
[workflow](../.github/workflows/check.yml) define the output locations.

## Integrity and release review

The workflow writes `SHA256SUMS` after building. To verify a downloaded flat
artifact directory, run `python -B tools/checksums.py DIRECTORY --verify` from
a trusted copy of this source. A matching hash detects corruption relative
to the manifest. It does not establish who published the files.

Before a public release, review the source and third-party notices, produce
corresponding source including the pinned submodule and modifications,
verify all runtime redistribution terms, and test a complete package on
supported hardware. Publish signed artifacts and an authenticated update
channel only after a signing key and release process have been established.
The current workflow does not publish a release or sign binaries.

## Dependencies

The overlay preparation and checksum tools use the Python standard library.
The launcher uses the upstream Tauri and Rust dependencies locked in its
Cargo lockfile. Classic uses the upstream Rust workspace and its locked
dependencies. WebView smoke uses Playwright Core on an ephemeral GitHub
runner. See the upstream manifests and notices for component-specific terms.
