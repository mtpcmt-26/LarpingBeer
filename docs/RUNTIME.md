# Runtime architecture

The pinned Suspect source provides the implementation underneath LarpingBeer.
The launcher is a separate Windows Tauri process. It selects an engine and
stages settings through Rust commands. The Classic executable owns runtime
initialization and the game session.

## Execution boundaries

| Component | Responsibility | Source |
| --- | --- | --- |
| Launcher | Selection, settings, diagnostics, version management and launch planning | `launcher/src-tauri/src` |
| CLI and startup | Parses commands and initializes the engine process | `engine/apps/suspect/src/main.rs` |
| Session | Coordinates a compatible game session | `engine/apps/suspect/src/run.rs` |
| Host compatibility | Provides the supported console API surface and routes supported host calls | `engine/crates/suspect-hle` |
| Graphics | Maps graphics resources and submission to host Direct3D 12 | `engine/crates/suspect-gpu` |
| Settings | Shared option definitions, parsing and pipeline decisions | `engine/crates/suspect-settings-core` |
| Telemetry | Frame timing, a bounded flight recorder and optional phase diagnostics | `engine/crates/suspect-core/src/flight.rs`, `phase.rs` |
| In-game UI | Builds overlay frames and routes input | `engine/crates/suspect-ingame-ui` |

The paths above are relative to the pinned [Suspect source](https://github.com/DKSus17/Suspect/tree/eb76851d91bfe86e76d40ff6b5d48f49f12894e4).
The overlay changes presentation, initial settings and metadata checks.
It also adds an exact 10 MHz timestamp conversion fast path with the
upstream wide-integer fallback, and keeps per-present CPU/hitch durations in
raw QPC ticks until telemetry is read. Hitch thresholds are evaluated in
precomputed ticks with the original microsecond boundaries. Detailed submit,
Bink, texture and frame-snapshot collection is gated behind the opt-in flight
recorder; always-on CPU and hitch counters remain active. The remaining
rendering and host algorithms are inherited. Native is a separate
upstream engine and is outside the Classic source build.

## Constraints

Compatibility depends on the game revision, OS, CPU, GPU, driver and runtime
libraries. The source contains hardware-dependent paths and optional features.
A passing unit test does not demonstrate game compatibility. No VODKA source
was available for a source-level comparison, and its binaries were not run.

The runtime has a hot path that records frame data into a fixed-size atomic
ring. Optional diagnostics can write data asynchronously. The settings layer
resolves configuration before runtime use. Changes to either path need
correctness tests and measurements before adoption.
