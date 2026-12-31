# Performance and compatibility evidence

## Hosted CPU baseline

The [Engine CPU baseline](../.github/workflows/engine-cpu.yml) workflow compares
the pinned Suspect source with the prepared LarpingBeer source on the same
GitHub-hosted Windows runner. It builds both in release mode with the same
toolchain and runs identical workloads sequentially.

The workloads cover frame recorder publication and snapshots, timestamp
conversion at two frequencies, per-present frame finalization at a simulated
60 Hz cadence, the disabled-recorder frame path, settings parsing and pipeline
resolution. Each
reports median and p95 time per operation over 21 batches. CLI startup uses
`--help` after two warmups and records 12 process launches, elapsed time, CPU
time and peak working set when Windows exposes those counters. The output
artifact includes raw reports and a comparison table.

The workflow measures CPU-only code. CLI help does not initialize a game
session. The hosted runner has no representative gaming GPU. Sequential runs
can be affected by caching and host load. Small differences need repeated
runs on controlled hardware. The reports do not establish FPS, rendering
latency, game compatibility or stability.

## Comparison status

| Area | Suspect | VODKA | LarpingBeer |
| --- | --- | --- | --- |
| Classic runtime | Pinned source available | Source unavailable | Inherits pinned runtime |
| Frame recorder | Hosted CPU benchmark | Unmeasured | Same benchmark |
| Settings resolution | Hosted CPU benchmark | Unmeasured | Same benchmark |
| CLI startup | Hosted CPU benchmark | Unmeasured | Same benchmark |
| GPU rendering | Requires supported hardware | Unmeasured | Unmeasured |
| Game compatibility | Requires game and hardware | Unverified | Unverified |
| Stability | Requires repeated gameplay | Unverified | Unverified |
| Native engine | Separate upstream product | Unverified | Not rebuilt |

No claim of parity or improvement over VODKA is supported by the available
evidence. The local VODKA binaries were inspected read-only and never executed.
The original repository was restricted.

## Hardware validation

A meaningful rendering comparison needs the same supported machine, driver,
game version, scene, settings, output resolution and measurement interval.
Record rendered FPS, frame-time distribution, CPU and GPU time, peak memory,
crashes and relevant compatibility failures. Repeat runs and retain the raw
results. Frame generation and rendered FPS must be reported separately.
A 1440p 120 FPS target remains unverified until these measurements exist.

## Initial paired run

[Run 52374909482](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52374909482)
completed on one hosted Windows runner. Its artifact contains the raw reports.

| Workload | Suspect median ns | LarpingBeer median ns |
| --- | ---: | ---: |
| Frame publication | 7.179 | 7.135 |
| Snapshot of 64 frames | 397.320 | 397.200 |
| Timestamp at 10 MHz | 3.018 | 3.027 |
| Timestamp at 3.125 MHz | 3.014 | 3.019 |
| Pipeline resolution | 20293.300 | 20336.300 |
| Settings parsing | 3560.150 | 3609.900 |

CLI help startup was 14.76 ms versus 17.58 ms. The reported median CPU
time was 15.62 ms for both. Peak working set was unavailable in that run.
The difference in startup requires repeat measurement before attributing it
to a code change. The next candidate uses a 10 MHz timestamp fast path.


## CPU submission, GPU synchronization and VRAM pressure

The engine already contains adaptive deferred command-list translation, but it
remains opt-in. The upstream merge audit explicitly rejects importing this
multi-threaded path as a default because related implementations caused CPU
regressions and stability concerns on tested hardware. Keep
SUSPECT_DEFER_LISTS=auto or =1 as a controlled experiment only; do not force it
on for all systems without a representative A/B benchmark.

Copy-after/copy-before barrier coalescing and owned-slab budget gating also
remain opt-in in the upstream engine. They are plausible candidates for
targeted testing, not established wins. Do not change their defaults until
the same game scene has been measured repeatedly with each switch independently
enabled and disabled, and correctness / device-removal checks pass.

The age-tiered VRAM trimmer is already enabled by default and avoids candidate
scanning below its pressure target. Asynchronous MakeResident remains opt-in
because its queue and fence behavior needs real-driver validation.

For future profiling, prioritize pipeline-cache hit/miss and pipeline creation
waits, descriptor-heap pressure, texture streaming stalls, and GPU/CPU frame
time attribution. Shader/pipeline precompilation can reduce first-run and
cache-cold stutter, but does not inherently raise steady-state average FPS.
Keep rendering changes separate from cache-warming improvements.

## CPU-specialized builds

The Windows development package now contains the universal x86-64-v3 engine
and a separate Zen 5 build compiled with `target-cpu=znver5`, Fat LTO and
one codegen unit. The pinned runtime launcher already detects Zen 5 feature
support and selects `bin/victory-suspect-znver5.exe`; the universal binary
remains available as the fallback and for other processors. The specialized
binary is never selected solely from a user-supplied CPU name without the
runtime feature check.

This can improve CPU-bound work on compatible Zen 5 processors, but the
magnitude is workload-dependent. The GitHub Windows runner does not represent
a Ryzen 9800X3D, and the specialized binary is compile-validated only until
it is benchmarked and run on Zen 5 hardware. No FPS uplift is claimed.

## Per-frame timing path

The Classic overlay now keeps CPU, frame-gap and pre-submit durations in raw
QPC ticks on the per-present path. It converts those values to microseconds
only when telemetry is read. Hitch thresholds are precomputed in ticks and
preserve the previous strict microsecond boundaries. When the flight recorder
is off, detailed submit/Bink/texture counters and frame snapshots are skipped;
the always-on CPU and hitch counters remain active. Regression tests cover
multiple QPC frequencies, exact threshold edges and maximum-duration
conversion. Hosted benchmarks cover both per-present finalization and the
disabled-recorder frame path; results are required before claiming a speedup.

## Launcher-side CPU optimizations

Two overlay functions were changed to avoid repeated work on every call:

**bundled.rs — cached CPUID detection.** `cpu_supported()` runs `__cpuid`
on every `requirements()` call. `bundled_status()` and `bundled_install()`
both call `requirements()`, so CPUID detection ran twice per install flow.
The result is now cached in a `OnceLock` since CPUID features never change
during a process lifetime. The first call pays the CPUID cost; subsequent
calls are a single atomic load.

**game_discovery.rs — cached candidate discovery.** `candidates()` reads
the Steam `libraryfolders.vdf` and Epic item manifests on every
`find_game()` call. Installed game locations do not change during a
launcher session, so the result is now cached in a `OnceLock`. Repeated
`find_game()` invocations (status check, then install) skip the filesystem
scan entirely after the first.

These are source-level optimizations. The benchmark harness has been
extended with `bench/lb_archive.rs`, `bench/lb_discovery.rs` and
`bench/lb_bundled.rs` to measure them on the hosted runner; results are
required before claiming a speedup.

## Candidate validation

[Paired run 52379039117](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52379039117)
used an Intel Xeon Platinum 8573C on Windows Server 2025 with Rust 1.98.1.
The candidate adds an exact 10 MHz conversion path and retains the wide
integer fallback for other frequencies.

[Interleaved validation](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52382370013)
compared the reference and candidate in the same process, alternating order
over 31 batches. The equivalence test covered 60,000 generated cases and
boundary values.

| Frequency | Reference median ns | Candidate median ns | Reference p95 ns | Candidate p95 ns |
| --- | ---: | ---: | ---: | ---: |
| 10 MHz | 2.747 | 0.786 | 2.765 | 0.833 |
| 3.125 MHz | 2.747 | 2.748 | 2.779 | 2.761 |
| 24 MHz | 2.748 | 2.747 | 2.793 | 2.762 |

The 10 MHz microbenchmark improved by about 71% in this run. This does not
measure frame rate. The other tested frequencies were effectively unchanged
in this measurement.

The paired run reported CLI help medians of 16.19 ms and 15.21 ms and median
CPU time of 15.62 ms for both. Sampled peak working set was 2,234,368 bytes
and 2,828,288 bytes respectively. This memory difference needs further
controlled investigation. Sampling short-lived processes can miss peaks.
Other workload variations in that run cannot be attributed to the timestamp
change. The full reports include p95 values.

