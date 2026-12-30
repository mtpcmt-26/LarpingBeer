# SPDX-License-Identifier: MIT
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("prepare", Path(__file__).resolve().parents[1] / "tools" / "prepare.py")
prepare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)


class PreparationTests(unittest.TestCase):
    def test_once_rejects_missing_and_duplicate_matches(self):
        self.assertEqual(prepare.once("abc", "b", "X"), "aXc")
        for text in ("aa", "cc"):
            with self.assertRaises(ValueError):
                prepare.once(text, "a", "X")

    def test_disable_command_retains_signature(self):
        source = '#[tauri::command]\nasync fn launcher_update(app: AppHandle) -> Answer<()> {\n    old()\n}\n'
        result = prepare.disable_command(source, "launcher_update", "app: AppHandle")
        self.assertIn("async fn launcher_update(app: AppHandle)", result)
        self.assertIn("Err(", result)
        self.assertNotIn("old()", result)

    def test_index_preserves_controller_and_adds_overlay(self):
        source = ('<html class="is-intro"><head><title>Suspect</title></head>'
                  '<button class="vs-mark">old</button>  <script src="crystal.js"></script>\n'
                  '<script src="stage.js"></script><script src="app.js"></script></html>')
        result = prepare.render_index(source)
        self.assertIn("LarpingBeer", result)
        self.assertIn("lb-navigation.js", result)
        self.assertIn("lb-stage.js", result)
        self.assertNotIn("crystal.js", result)

    def test_ui_permission_guard_covers_overlay_scripts(self):
        source = ('const SCRIPTS: [(&str, &str); 7] = ['
                  '("prepare.js", include_str!("../../ui/prepare.js"))];'
                  '    assert!(unknown.is_empty(), "no such command: {unknown:#?}");')
        result = prepare.extend_uiacl(source)
        self.assertIn('; 16]', result)
        self.assertIn('lb-scene.js', result)
        self.assertIn('rest.split(char::from(39))', result)
        self.assertIn('lb-model.js', result)
        self.assertIn('lb-navigation.js', result)
        self.assertIn('lb-stage.js', result)

    def test_ingame_brand_replaces_mark_and_tests(self):
        source = ("/// Cold white: old mark\n"
                  "old constants\n"
                  "/// The most pixels a row may have.\n"
                  "fn draw() {}\n"
                  "#[cfg(test)]\nmod tests { old }\n")
        result = prepare.ingame_brand(source)
        self.assertIn("BAR_A", result)
        self.assertIn("bars_are_inside_the_mark_and_separated", result)
        self.assertIn("fn draw()", result)
        self.assertNotIn("old constants", result)
        with self.assertRaises(ValueError):
            prepare.ingame_brand("unexpected")

    def test_ingame_labels_require_known_source(self):
        result = prepare.ingame_labels('"SUSPECT SETTINGS"\n        None => "Graphics",')
        self.assertIn('"LARPINGBEER / CONTROL"', result)
        self.assertIn("v.tab.short_label()", result)
        with self.assertRaises(ValueError):
            prepare.ingame_labels("unexpected")

    def test_flight_timing_preserves_fallback_and_gates_optional_recording(self):
        source = r"""
pub fn qpc_to_us(delta_ticks: u64, freq: u64) -> u64 {
    let f = u128::from(freq.max(1));
    ((u128::from(delta_ticks) * 1_000_000) / f) as u64
}
pub fn note_submit_end(start_qpc: u64) {
    ACTIVE.submits.fetch_add(1, Ordering::Relaxed);
    if !enabled() || start_qpc == 0 {
        return;
    }
    let end = qpc_now();
    ACTIVE.last_submit_end.fetch_max(end, Ordering::Relaxed);
    let dur_us = qpc_to_us(end.saturating_sub(start_qpc), qpc_freq()).min(u64::from(u32::MAX)) as u32;
    ACTIVE.max_submit_us.fetch_max(dur_us, Ordering::Relaxed);
}
pub fn add_tex_drain_us(us: u64) {
    if us != 0 {
        ACTIVE.tex_drain_us.fetch_add(us, Ordering::Relaxed);
    }
}
pub fn add_bink_us(us: u64) {
    if us != 0 {
        ACTIVE.bink_us.fetch_add(us, Ordering::Relaxed);
    }
}
static MAX_FRAME_GAP_US: AtomicU64 = AtomicU64::new(0);
static MAX_PRE_SUBMIT_US: AtomicU64 = AtomicU64::new(0);
static LAST_CPU_US: AtomicU32 = AtomicU32::new(0);

pub fn last_cpu_ms() -> f32 {
    LAST_CPU_US.load(Ordering::Relaxed) as f32 / 1000.0
}

fn cpu_us(prev: u64, call: u64, freq: u64) -> u32 {
    if prev != 0 && call > prev {
        qpc_to_us(call - prev, freq).min(u64::from(u32::MAX)) as u32
    } else {
        0
    }
}
pub fn on_present_end(now: u64, draws: u64, pso_wait_us: u64, rt_compact_count: u32, fg_state: u32) {
    let freq = qpc_freq();
    let present_id = ACTIVE.present_id.fetch_add(1, Ordering::Relaxed) + 1;
    let prev_present_end = ACTIVE.prev_present_end.swap(now, Ordering::AcqRel);
    let take_before_now = |slot: &AtomicU64| -> u64 {
        let v = slot.swap(0, Ordering::AcqRel);
        if v > now {
            let _ = slot.compare_exchange(0, v, Ordering::AcqRel, Ordering::Relaxed);
            0
        } else {
            v
        }
    };
    let first_submit_begin = take_before_now(&ACTIVE.first_submit_begin);
    let phases_begin = take_before_now(&ACTIVE.phases_begin);
    let first_subrender_task = take_before_now(&ACTIVE.first_subrender_task);
    let last_submit_end = ACTIVE.last_submit_end.swap(0, Ordering::Relaxed);
    let present_call = take_before_now(&ACTIVE.present_call);
    LAST_CPU_US.store(cpu_us(prev_present_end, present_call, freq), Ordering::Relaxed);
    let bink_us = ACTIVE.bink_us.swap(0, Ordering::Relaxed);
    let tex_drain_us = ACTIVE.tex_drain_us.swap(0, Ordering::Relaxed);
    let submits = ACTIVE.submits.swap(0, Ordering::Relaxed);
    let max_submit_us = ACTIVE.max_submit_us.swap(0, Ordering::Relaxed);

    let frame = FlightFrame {
        present_id,
        prev_present_end,
        phases_begin,
        first_subrender_task,
        first_submit_begin,
        last_submit_end,
        present_call,
        present_end: now,
        pso_wait_us,
        bink_us,
        tex_drain_us,
        rt_compact_count,
        draws: draws.min(u64::from(u32::MAX)) as u32,
        fg_state,
        submits,
        max_submit_us,
    };

    if prev_present_end != 0 {
        let gap_us = frame.frame_gap_us(freq);
        let pre_us = frame.pre_submit_gap_us(freq);
        MAX_FRAME_GAP_US.fetch_max(gap_us, Ordering::Relaxed);
        MAX_PRE_SUBMIT_US.fetch_max(pre_us, Ordering::Relaxed);
        if gap_us > FRAME_GAP_TRIGGER_US {
            OVER_33MS.fetch_add(1, Ordering::Relaxed);
        }
        if pre_us > PRE_SUBMIT_TRIGGER_US {
            PRE_SUBMIT_OVER_20MS.fetch_add(1, Ordering::Relaxed);
        }
    }

    if enabled() {
        RING.push(&frame);
        maybe_dispatch_dump(&RING, &frame, freq);
    }
}
pub fn driving_counts() -> [u64; 5] {
    [
        OVER_33MS.load(Ordering::Relaxed),
        PRE_SUBMIT_OVER_20MS.load(Ordering::Relaxed),
        MAX_FRAME_GAP_US.load(Ordering::Relaxed),
        MAX_PRE_SUBMIT_US.load(Ordering::Relaxed),
        COMPLETED_DUMPS.load(Ordering::Relaxed),
    ]
}
"""
        result = prepare.flight_timing(source)
        self.assertIn("if freq == 10_000_000", result)
        self.assertIn("u128::from(freq.max(1))", result)
        self.assertIn("MAX_FRAME_GAP_TICKS", result)
        self.assertIn("LAST_CPU_TICKS", result)
        self.assertIn("ticks_for_us_over", result)
        self.assertIn("recorder_enabled", result)
        self.assertIn("if us != 0 && enabled()", result)
        self.assertIn("tick_thresholds_preserve_strict_microsecond_boundaries", result)
        with self.assertRaises(ValueError):
            prepare.flight_timing("unexpected")


    def test_deferred_command_lists_keep_upstream_opt_in_default(self):
        source = '''        match asked.map(|v| v.trim().to_ascii_lowercase()).as_deref() {
            Some("1" | "on" | "true" | "yes") => Self::On,
            Some("auto") => Self::Auto,
            _ => Self::Off,
        }
        /// Whether list calls are deferred (default OFF).
        #[test]
        fn defer_lists_defaults_off_and_parses_overrides() {
            for off in [None, Some(""), Some("0"), Some("off"), Some("OFF"), Some("false"), Some("no"), Some("bogus")] {
                assert_eq!(DeferMode::parse(off), DeferMode::Off, "{off:?}");
            }
        }'''
        self.assertEqual(prepare.adaptive_deferred_lists(source), source)
        with self.assertRaises(ValueError):
            prepare.adaptive_deferred_lists("unexpected")

    def test_copy_barrier_and_slab_budget_experiments_remain_opt_in(self):
        source = '''pub(crate) fn copy_batch_barriers() -> bool {
    env_bool_default_off(&ON, "SUSPECT_COPY_BATCH_BARRIERS", "copy barriers")
}
pub(crate) fn owned_slab_budget() -> bool {
    env_bool_default_off(&ON, OWNED_SLAB_BUDGET, "slab budget")
}
PerfFlagEntry { name: "SUSPECT_COPY_BATCH_BARRIERS", default_on: false },
PerfFlagEntry { name: OWNED_SLAB_BUDGET, default_on: false },'''
        self.assertEqual(prepare.enable_copy_batch_and_budget_guards(source), source)
        with self.assertRaises(ValueError):
            prepare.enable_copy_batch_and_budget_guards("unexpected")

    def test_zen5_build_profile_is_explicitly_allowed(self):
        source = "[ValidateSet('dist', 'release')][string]$CargoProfile = 'dist',"
        result = prepare.build_engine_script(source)
        self.assertIn("'release-znver5'", result)
        self.assertIn("CargoProfile = 'dist'", result)
        with self.assertRaises(ValueError):
            prepare.build_engine_script("unexpected")

    def test_missing_game_manifest_is_reported_as_unverified(self):
        source = '''                None => say("game_manifest_unknown", "warn", none()),
                _ => {}
            }
        }'''
        result = prepare.manifest_diagnostic(source)
        self.assertIn("else {", result)
        self.assertIn('say("game_manifest_unknown", "warn", none());', result)
        with self.assertRaises(ValueError):
            prepare.manifest_diagnostic("no manifest check here")

    def test_security_lock_patches_require_exact_versions_and_checksums(self):
        registry = 'source = "registry+https://github.com/rust-lang/crates.io-index"\n'
        fixture = (
            'name = "serde_json"\nversion = "1.0.154"\n' + registry
            + 'checksum = "e7e9cc8b1b85264074fbcc02a88680c4096b1e47df8f739dceb03bf482f04bd6"\n'
            + 'name = "curve25519-dalek"\nversion = "4.1.3"\n' + registry
            + 'checksum = "97fb8b7c4503de7d6ae7b42ab72a5a59857b4c937ec27a3d4539dba95b5ab2be"\n'
        )
        updated = prepare.secure_lock(fixture)
        self.assertIn('version = "1.0.157"', updated)
        self.assertIn('version = "4.1.4"', updated)
        with self.assertRaises(ValueError):
            prepare.secure_lock(fixture.replace("1.0.154", "1.0.155"))

    def test_rgb(self):
        self.assertEqual(prepare.rgb("FFBA52"), "[0xFF, 0xBA, 0x52]")


if __name__ == "__main__":
    unittest.main()
