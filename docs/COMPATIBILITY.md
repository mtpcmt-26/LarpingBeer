# Compatibility and feature comparison

The pinned Suspect source is the basis for Classic. The table records known
coverage and its limits. VODKA's local package contained binaries and scripts,
and its source was unavailable. No VODKA binary was executed. Unknown entries
cannot establish feature parity or absence.

| Area | Suspect | VODKA | LarpingBeer |
| --- | --- | --- | --- |
| Launcher startup | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; redesigned shell and brand, hosted smoke tested |
| Navigation | Source inherited or described in [coverage](FEATURES.md) | Unknown | Redesigned; hosted navigation test |
| Game selection | Source inherited or described in [coverage](FEATURES.md) | Unknown | Retained with version and x64 warnings; metadata tests |
| Launch | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; gameplay unverified |
| Display | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; hardware behavior unverified |
| Graphics | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited with new first-run RTX defaults; in-game effect unverified |
| Upscaling | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; hardware dependent |
| Frame generation | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; disabled for fresh RTX defaults |
| Ray tracing | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; off for fresh RTX defaults |
| Performance defaults | Source inherited or described in [coverage](FEATURES.md) | Unknown | Redesigned; unit tested, FPS unmeasured |
| Performance profiles | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; effect depends on hardware |
| Frame timings | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; no live benchmark performed |
| Benchmark | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; end-to-end unverified |
| In-game settings | Source inherited or described in [coverage](FEATURES.md) | Unknown | Rebranded mark, labels and palette; rendering tests cover primitives only |
| Performance HUD | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; live behavior unverified |
| Controls | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; device testing outstanding |
| Settings index | Source inherited or described in [coverage](FEATURES.md) | Unknown | Retained, see [settings index](SETTINGS.md) |
| Configuration import | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; complete user workflow unverified |
| Configuration snapshots | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; copy, restore and tamper tests |
| Save management | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; real save restoration unverified |
| Mod management | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; archive and rollback regression tests |
| Archive validation | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; hosted regression tests |
| Version management | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; signature and installation tests |
| Runtime integrity | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; rejection and reuse tests |
| Launcher updates | Source inherited or described in [coverage](FEATURES.md) | Unknown | Disabled to prevent replacing the branded launcher |
| Hardware detection | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; physical hardware coverage outstanding |
| Diagnostics | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; review reports before sharing |
| Privacy | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; manual review still recommended |
| Storage | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; destructive actions require review |
| Cache tools | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; effects depend on driver |
| System tools | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; privileged operations need explicit review |
| Achievements | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; live operation unverified |
| Audio | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; playback unverified |
| Presence | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; integration unverified |
| Localization | Source inherited or described in [coverage](FEATURES.md) | Unknown | Inherited; navigation uses translated labels |
| Native engine | Source inherited or described in [coverage](FEATURES.md) | Unknown | Not rebuilt or rebranded here |
| VODKA-specific features | Source inherited or described in [coverage](FEATURES.md) | Unknown | No independent implementation or parity claim |

## Hardware and platform

| Configuration | Suspect documentation | LarpingBeer verification |
| --- | --- | --- |
| Classic Windows x64 | Windows 10 or 11, x86-64-v3 CPU | Hosted compile and UI tests |
| Classic NVIDIA | GTX 16 or RTX 20 and newer | No physical GPU test |
| Classic RTX features | Availability varies by GPU and runtime | No live feature test |
| Native | Separate Windows engine, D3D12 capability requirements | Not rebuilt |
| Linux | Experimental upstream launcher and Proton path | Not built or tested |
| Game version 1.0.2.1 | Targeted by upstream | Manifest and x64 header inspected read-only |

The upstream [compatibility guide](https://github.com/DKSus17/Suspect/blob/eb76851d91bfe86e76d40ff6b5d48f49f12894e4/docs/COMPATIBILITY.md)
has further hardware details. A matching manifest does not prove the game
runs. See [performance evidence](PERFORMANCE.md) for the measured CPU scope.
