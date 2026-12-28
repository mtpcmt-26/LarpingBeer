// SPDX-License-Identifier: GPL-3.0-or-later
// Compare the original wide arithmetic and the prepared implementation
// in one process. This is a CPU microbenchmark, not a game benchmark.
use std::hint::black_box;
use std::time::Instant;
use suspect_core::flight::qpc_to_us;

#[inline]
fn reference(ticks: u64, freq: u64) -> u64 {
    ((u128::from(ticks) * 1_000_000) / u128::from(freq.max(1))) as u64
}

fn batch(freq: u64, candidate: bool) -> f64 {
    let start = Instant::now();
    if candidate {
        for i in 0..500_000u64 {
            black_box(qpc_to_us(black_box(i + 170_000), black_box(freq)));
        }
    } else {
        for i in 0..500_000u64 {
            black_box(reference(black_box(i + 170_000), black_box(freq)));
        }
    }
    start.elapsed().as_nanos() as f64 / 500_000.0
}

fn summarize(mut samples: Vec<f64>) -> (f64, f64) {
    samples.sort_by(f64::total_cmp);
    (samples[samples.len() / 2], samples[(samples.len() * 95).div_ceil(100) - 1])
}

#[test]
#[ignore = "Hosted release-mode benchmark"]
fn compare_interleaved() {
    for freq in [10_000_000u64, 3_125_000, 24_000_000] {
        for _ in 0..3 {
            black_box(batch(freq, false));
            black_box(batch(freq, true));
        }
        let (mut old, mut new) = (Vec::new(), Vec::new());
        for sample in 0..31 {
            if sample % 2 == 0 {
                old.push(batch(freq, false));
                new.push(batch(freq, true));
            } else {
                new.push(batch(freq, true));
                old.push(batch(freq, false));
            }
        }
        let ((a, ap), (b, bp)) = (summarize(old), summarize(new));
        println!("LB_QPC {{\"frequency\":{},\"reference_median_ns\":{:.3},\"candidate_median_ns\":{:.3},\"reference_p95_ns\":{:.3},\"candidate_p95_ns\":{:.3}}}",
            freq, a, b, ap, bp);
    }
}
