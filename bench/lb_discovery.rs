// SPDX-License-Identifier: MIT
//! Benchmark game candidate discovery overhead.
//! Run: cargo test --release --locked -p victory-suspect-launcher --test lb_discovery -- --ignored --nocapture --test-threads=1
use std::hint::black_box;
use std::time::Instant;

use victory_suspect_launcher::game_discovery;

fn measure(name: &str, iterations: usize, mut work: impl FnMut(usize)) {
    for i in 0..iterations.min(100) { work(i); }
    let mut ns = Vec::with_capacity(21);
    for _ in 0..21 {
        let start = Instant::now();
        for i in 0..iterations { work(black_box(i)); }
        ns.push(start.elapsed().as_nanos() as f64 / iterations as f64);
    }
    ns.sort_by(f64::total_cmp);
    println!("LB_BENCH {{\"name\":\"{}\",\"iterations\":{},\"samples\":21,\"median_ns\":{:.3},\"p95_ns\":{:.3}}}",
        name, iterations, ns[10], ns[19]);
}

#[test]
#[ignore = "Hosted benchmark, run in release mode"]
fn benchmark_candidates() {
    // First call populates the OnceLock cache; subsequent calls are cache hits.
    measure("candidates_first_call", 1, |_| {
        let _ = black_box(game_discovery::candidates());
    });
    measure("candidates_cached_call", 100, |_| {
        let _ = black_box(game_discovery::candidates());
    });
}
