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
