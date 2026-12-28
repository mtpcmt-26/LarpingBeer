# LarpingBeer

A Windows launcher and Classic engine customization for the Suspect project. LarpingBeer uses an amber, flat interface with a section-based sidebar, a custom icon, and matching Classic in-game colors. It retains the upstream launcher controller and engine settings.

## What is included

- A pinned Suspect source submodule at `vendor/suspect`, including its Classic engine and launcher backend.
- A new launcher shell, navigation, theme, and icon under `overlay/` and `branding/`.
- A deterministic preparation script that applies the changes to a disposable checkout. It also isolates launcher data under `%LOCALAPPDATA%\\LarpingBeer` and disables upstream launcher self-replacement.
- Hosted checks and an optional Windows build workflow.

The original VODKA installation was inspected as a binary package. Its source was unavailable locally. Suspect credits VODKA-derived work in its Classic engine, which is the basis used here. This project does not claim to reproduce the exact local VODKA binary or merge its private modifications. The separate upstream Native engine is not rebuilt or visually modified here. Native downloads, where available, remain upstream products.

## Hosted build

Open **Actions → Check and build → Run workflow** on GitHub. Enable **Also build the Windows Classic engine** for an additional engine build and UI tests. The launcher and optional engine are uploaded as a workflow artifact. These are development artifacts and have no LarpingBeer signed update channel. The launcher retains upstream signed engine update support when its upstream manifest is available.

The automatic check runs Python preparation tests, validates the pinned source, applies the overlay in the hosted runner, and syntax-checks the JavaScript. The [Windows launcher and Classic build](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52338426884) and [updated launcher build](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52343479923) succeeded. The updated launcher artifact is named `larpingbeer-windows` on its build run. Its [WebView2 navigation smoke test](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52345758372) passed. [Permission and palette regression results](docs/AUDIT.md) are recorded in the audit. Gameplay and in-game appearance remain unverified.

## Source preparation

The preparation script expects a clean checkout of the pinned submodule. `python -B tools/prepare.py --check` validates the transformation without writing files. Without `--check` it modifies the named files in the submodule checkout. Use a disposable build environment. The hosted workflow performs this automatically.

The pinned upstream revision is `eb76851d91bfe86e76d40ff6b5d48f49f12894e4`. Updating it requires reviewing the transformations and tests. The script deliberately stops if expected source text changes.

## Boundaries

The launcher still uses upstream engine names, settings formats and verified upstream engine manifests. Engine downloads and game configuration can modify files on the machine where the launcher is run. Review prompts and back up saves before importing or restoring them. The Classic source palette changes have not been visually verified in a running game. The optional build does not package GPU runtimes or game files.

## Licensing

Original LarpingBeer overlay and preparation code is MIT licensed. The upstream submodule and modifications to its source retain their upstream licenses, including GPL-3.0-or-later. See [NOTICE.md](NOTICE.md) and the upstream notices. Third-party runtimes have their own terms.
