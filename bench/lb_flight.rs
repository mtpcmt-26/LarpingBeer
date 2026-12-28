use std::hint::black_box;
use std::time::Instant;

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

use suspect_core::flight::{add_bink_us, add_tex_drain_us, note_present_call, note_submit_begin, note_submit_end, on_present_end, qpc_freq, qpc_now, FlightFrame, LockFreeFlightRing, RING_LEN, qpc_to_us};

#[test]
#[ignore = "Hosted benchmark, run in release mode"]
fn benchmark_flight() {
    let ring = LockFreeFlightRing::new();
    let mut frame = FlightFrame::default();
    measure("flight_push", 100_000, |i| {
        frame.present_id = i as u64;
        ring.push(black_box(&frame));
    });
    let mut output = [FlightFrame::default(); RING_LEN];
    assert_eq!(ring.snapshot(&mut output), RING_LEN);
    measure("flight_snapshot_64", 5_000, |_| {
        black_box(ring.snapshot(black_box(&mut output)));
    });
    measure("qpc_10mhz", 1_000_000, |i| {
        black_box(qpc_to_us(black_box(170_000 + i as u64), black_box(10_000_000)));
    });
    measure("qpc_other_frequency", 1_000_000, |i| {
        black_box(qpc_to_us(black_box(170_000 + i as u64), black_box(3_125_000)));
    });
    let step = (qpc_freq() / 60).max(1);
    let mut now = step;
    measure("present_end_60hz", 100_000, |_| {
        now = now.wrapping_add(step);
        on_present_end(black_box(now), 6_500, 0, 0, 0);
    });
    measure("disabled_recorder_frame_path", 100_000, |_| {
        let submit = note_submit_begin();
        note_submit_end(submit);
        add_tex_drain_us(8);
        add_bink_us(8);
        note_present_call();
        on_present_end(black_box(qpc_now()), 6_500, 0, 0, 0);
    });
}
