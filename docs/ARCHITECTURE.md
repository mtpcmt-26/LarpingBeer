# Architecture

## Source boundaries

LarpingBeer is an overlay on a pinned Suspect checkout. The repository contains
the overlay, its deterministic preparation script, tests, documentation and
hosted build workflows. The submodule supplies the launcher and Classic engine.
The engine is a Windows x64 application with a GPU integration and shared Rust
crates. The launcher uses Tauri, Rust commands and a WebView interface.

| Layer | Responsibility |
| --- | --- |
| `overlay/` | Launcher navigation, styling, branding hooks and first-run and metadata logic |
| `tools/prepare.py` | Checks the upstream revision and applies narrowly scoped transformations to a disposable checkout |
| `vendor/suspect/launcher` | Upstream launcher controller, Windows integration and command implementations |
| `vendor/suspect/engine` | Upstream engine, graphics integration, settings registry and in-game rendering |
| `tests/` | Preparation and release-tool tests |
| `.github/workflows/` | Hosted checks, Windows builds and WebView smoke tests |

## Data flow

The WebView invokes Tauri commands. The Rust side validates requests and owns
file operations. Shared engine settings definitions describe values and apply
rules. Configuration changes go through the existing launcher and engine
persistence paths. The navigation layer calls the guarded page transition
function, which handles unsaved changes.

The preparation script reads originals from the pinned submodule with Git.
Each replacement must match exactly once. It fails when the source revision or
expected text changes. The script writes only into the submodule in its build
checkout. The `--check` mode validates the plan without writing.

## Trust boundaries

The launcher can access game, configuration and backup paths when the user
chooses the corresponding operation. It also contains optional Windows
integration. Upstream command restrictions, path validation, archive handling,
and signed manifest validation remain important security boundaries. The
preparation step disables upstream launcher self-replacement. The upstream
engine distribution channel remains separate from LarpingBeer builds.

The hosted build produces unsigned development artifacts. SHA-256 manifests
detect accidental corruption when obtained from a trusted location. They do
not authenticate a publisher. No LarpingBeer signing key or update service is
configured.

## Maintenance

Update the submodule pin and preparation expectations together. Review upstream
changes and licensing before changing the pin. Run the hosted Windows build,
permission and persistence tests, and WebView smoke test. Review changes to
settings, update verification, file writes and external processes explicitly.
