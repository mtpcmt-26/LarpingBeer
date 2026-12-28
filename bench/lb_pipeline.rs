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

use suspect_settings_core::pipeline::resolve_pipeline_intent;
use suspect_settings_core::toml::UnifiedDoc;

const SETTINGS: &str = r#"
[display]
resolution = "2560x1440"
frame_rate = "120"
hdr = "off"
vsync = "off"
[graphics]
upscaler = "dlss"
upscaler_mode = "balanced"
ray_reconstruction = "off"
[suspect]
fps_mode = "on"
draw_scale = "80%"
"#;

#[test]
#[ignore = "Hosted benchmark, run in release mode"]
fn benchmark_pipeline() {
    let (_, issues) = UnifiedDoc::parse_with_issues(SETTINGS);
    assert!(issues.is_empty(), "{issues:?}");
    measure("settings_parse", 2_000, |_| {
        black_box(UnifiedDoc::parse(black_box(SETTINGS)));
    });
    let doc = UnifiedDoc::parse(SETTINGS);
    measure("pipeline_resolve", 1_000, |_| {
        black_box(resolve_pipeline_intent(black_box(&doc), |_| None));
    });
}
