# Feature coverage

This inventory maps the available pinned Suspect source to LarpingBeer.
**Inherited** means the implementation is retained from that source.
**Verified** refers only to the specific automated checks listed in
[the audit record](AUDIT.md). A source definition or successful compilation
does not prove an in-game effect.

The local VODKA distribution was available as binaries and scripts. Its
private engine source was unavailable and its original repository was
restricted. We did not execute or redistribute those binaries. A complete
source-level VODKA feature comparison is therefore unavailable.

| Feature | Purpose and implementation | Dependencies | Status and decision |
| --- | --- | --- | --- |
| Launcher startup | Tauri bootstraps the WebView and reads launcher state in `startup.rs` and `lib.rs` | Windows, WebView2 | Inherited; redesigned shell and brand, hosted smoke tested |
| Navigation | Workspace sections and page selectors call guarded `go()` transitions | WebView | Redesigned; hosted navigation test |
| Game selection | Launcher checks the selected directory and reads manifest and PE metadata | Windows filesystem | Retained with version and x64 warnings; metadata tests |
| Launch | `engine.rs` and startup modules coordinate selected engine and game | Supported engine, installed game | Inherited; gameplay unverified |
| Display | `screen.rs` and settings modules expose display information and options | Windows display APIs | Inherited; hardware behavior unverified |
| Graphics | Shared settings registry supplies graphics controls and value rules | Classic, compatible game | Inherited with new first-run RTX defaults; in-game effect unverified |
| Upscaling | Engine options configure supported upscalers and quality levels | Compatible GPU and runtime | Inherited; hardware dependent |
| Frame generation | Engine settings select supported frame-generation modes | Compatible GPU and runtime | Inherited; disabled for fresh RTX defaults |
| Ray tracing | Shared options and presets control supported rendering modes | Compatible GPU and driver | Inherited; off for fresh RTX defaults |
| Performance defaults | `game_defaults.rs` and `carry.rs` preserve existing choices and set fresh RTX defaults, selecting a supported resolution that fits the detected desktop mode | NVIDIA and primary-display detection | Redesigned; resolution selection unit tested, FPS unmeasured |
| Performance profiles | `settings.rs`, `presets.rs` and tuning controls stage and apply settings | Selected engine | Inherited; effect depends on hardware |
| Frame timings | `frametimes.rs` reads recorded timing data for analysis | Engine timing output | Inherited; no live benchmark performed |
| Benchmark | `bench.rs` manages benchmark workflow and results | Running compatible game | Inherited; end-to-end unverified |
| In-game settings | Shared UI and engine render settings and route interaction | Classic graphics integration | Rebranded mark, labels and palette; rendering tests cover primitives only |
| Performance HUD | Engine telemetry supplies compact and detailed readouts | Supported engine, GPU telemetry | Inherited; live behavior unverified |
| Controls | Shared definitions describe input settings and controller mappings | Supported input devices | Inherited; device testing outstanding |
| Settings index | `registry.rs` and `own.rs` define options and apply behavior | Selected engine | Retained, see [settings index](SETTINGS.md) |
| Configuration import | Settings sharing and import code interpret supported formats | Compatible configuration | Inherited; complete user workflow unverified |
| Configuration snapshots | `tools/snapshots.rs` copies settings and checks hashes before restore | Writable launcher data directory | Inherited; copy, restore and tamper tests |
| Save management | `saves.rs` and `saves/` identify and manage save data | Installed game data | Inherited; real save restoration unverified |
| Mod management | `mods.rs` and `mods/add.rs` stage changes and track managed files | User-provided archives or folders | Inherited; archive and rollback regression tests |
| Archive validation | Import code checks paths, sizes, duplicates and links | Local archive reader | Inherited; hosted regression tests |
| Version management | `update.rs` stages engine versions separately | Upstream signed manifest or local package | Inherited; signature and installation tests |
| Runtime integrity | `component_runtime.rs` checks pinned runtime contents and hashes | Upstream signed metadata | Inherited; rejection and reuse tests |
| Launcher updates | Upstream self-replacement commands | None in LarpingBeer | Disabled to prevent replacing the branded launcher |
| Hardware detection | `gpu.rs`, `vram.rs` and `screen.rs` collect system information | Windows and available drivers | Inherited; physical hardware coverage outstanding |
| Diagnostics | `checks.rs`, `report.rs`, `logscan.rs` inspect state and prepare reports | Local logs and metadata | Inherited; review reports before sharing |
| Privacy | `redact.rs` removes selected identifying details from reports | Report format | Inherited; manual review still recommended |
| Storage | `storage.rs` and `cachesize.rs` inspect managed data | Filesystem | Inherited; destructive actions require review |
| Cache tools | `tools/shader_cache.rs` handles supported cache operations | Windows permissions | Inherited; effects depend on driver |
| System tools | `tools/` includes selected system checks and elevated workers | Windows, user consent | Inherited; privileged operations need explicit review |
| Achievements | `tools/achievements.rs` manages supported achievement data | Compatible engine and local state | Inherited; live operation unverified |
| Audio | `music.rs` and WebView audio support user-selected local music | User-provided audio | Inherited; playback unverified |
| Presence | `discord.rs` integrates optional local presence | Supported local applications | Inherited; integration unverified |
| Localization | WebView translation tables supply interface strings | Available translations | Inherited; navigation uses translated labels |
| Native engine | Launcher can expose upstream Native support | Separate upstream product | Not rebuilt or rebranded here |
| VODKA-specific features | Binary-only local package and installer observations | Unavailable source | No independent implementation or parity claim |
