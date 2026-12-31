// SPDX-License-Identifier: MIT
//! Benchmark archive_guard extraction overhead.
//! Run: cargo test --release --locked -p victory-suspect-launcher --test lb_archive -- --ignored --nocapture --test-threads=1
use std::hint::black_box;
use std::time::Instant;

use victory_suspect_launcher::archive_guard;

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

fn make_zip(path: &std::path::Path, entries: &[(&str, &[u8])]) {
    let mut zip = zip::ZipWriter::new(std::fs::File::create(path).unwrap());
    for (name, bytes) in entries {
        zip.start_file(name, zip::write::SimpleFileOptions::default()).unwrap();
        zip.write_all(bytes).unwrap();
    }
    zip.finish().unwrap();
}

#[test]
#[ignore = "Hosted benchmark, run in release mode"]
fn benchmark_archive_extract() {
    let dir = std::env::temp_dir().join("lb-bench-archive");
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();

    let zip = dir.join("input.zip");
    let entries: Vec<(&str, &[u8])] = (0..50).map(|i| {
        (format!("saves/slot{}/data.bin", i), &b"hello world payload"[..])
    }).collect();
    make_zip(&zip, &entries);

    let stage = dir.join("stage");
    let _ = std::fs::remove_dir_all(&stage);
    std::fs::create_dir_all(&stage).unwrap();

    // Warmup
    archive_guard::extract(black_box(&zip), black_box(&stage), black_box(20_000), black_box(1_000_000)).unwrap();
    let _ = std::fs::remove_dir_all(&stage);
    std::fs::create_dir_all(&stage).unwrap();

    measure("archive_extract_50_entries", 100, |_| {
        let _ = std::fs::remove_dir_all(&stage);
        std::fs::create_dir_all(&stage).unwrap();
        archive_guard::extract(black_box(&zip), black_box(&stage), black_box(20_000), black_box(1_000_000)).unwrap();
    });
}
