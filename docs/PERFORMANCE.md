# Performance and compatibility evidence

## Hosted CPU baseline

The [Engine CPU baseline](../.github/workflows/engine-cpu.yml) workflow compares
the pinned Suspect source with the prepared LarpingBeer source on the same
GitHub-hosted Windows runner. It builds both in release mode with the same
toolchain and runs identical workloads sequentially.

The workloads cover frame recorder publication and snapshots, timestamp
conversion at two frequencies, settings parsing and pipeline resolution. Each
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
