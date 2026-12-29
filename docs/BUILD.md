# Build and distribution

## Hosted Windows build

The [Check and build](../.github/workflows/check.yml) workflow builds the Classic
engine and launcher on Windows by default. It tests the launcher, UI and timing
code, verifies pinned runtime files from the upstream release seed, and packages
the supported x86-64-v3 engine. The launcher embeds the SHA-256 of its included
engine archive. The workflow verifies the nested archive and uploads
**larpingbeer-production** containing LarpingBeer-Windows.zip.

The runtime seed is pinned by SHA-256 in tools/build-portable.py. Only the named
SDL, DirectX, AMD and Intel runtime files and their notices are copied.
Visual C++ app-local files come from the hosted Visual Studio redistributable
directory and are checked for Microsoft signatures. Redistribution is subject
to the applicable Visual Studio license terms. See
[Microsoft’s redistribution guidance](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files).
The package excludes proprietary NVIDIA libraries and game files. Optional
features that require NVIDIA SDK files remain dependent on authorized inputs.

The complete portable archive contains the launcher, the verified Classic
archive, checksums and first-run instructions. The engine archive contains the
source-built executable, runtime DLLs, build metadata, license notices and a
link to the matching source commit. It has no development checkout.

## Publishing

Run **Publish verified Windows portable** after successful checks and WebView
smoke on the same current main commit. Supply a new tag matching the packaged
Classic version and the two run IDs. The workflow verifies provenance, checks
the actual downloaded archive and publishes it with a SHA-256 file. The release
is unsigned unless the separate signed release process is configured.

## Source builds

Use Windows x64, Python 3, Node.js, the pinned Rust toolchain and the Visual
Studio C++ build tools. Use a disposable checkout with the submodule initialized.
Preparation changes the submodule in that checkout.

Run python -B tools/prepare.py --check, followed by python -B tools/prepare.py.
The hosted workflow is the reference for building and packaging. A launcher
built without LB_BUNDLED_CLASSIC_SHA256 cannot install a bundled engine.
The hosted build supplies that value after packaging the engine.
