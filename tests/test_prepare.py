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
                  '("prepare.js", include_str!("../../ui/prepare.js"))];')
        result = prepare.extend_uiacl(source)
        self.assertIn('; 9]', result)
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

    def test_flight_timing_preserves_fallback(self):
        source = ("pub fn qpc_to_us(delta_ticks: u64, freq: u64) -> u64 {\n"
                  "    let f = u128::from(freq.max(1));\n"
                  "    ((u128::from(delta_ticks) * 1_000_000) / f) as u64\n}\n")
        result = prepare.flight_timing(source)
        self.assertIn("if freq == 10_000_000", result)
        self.assertIn("u128::from(freq.max(1))", result)
        self.assertIn("agrees_with_wide_reference", result)
        with self.assertRaises(ValueError):
            prepare.flight_timing("unexpected")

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

    def test_save_copy_text_uses_the_new_classic_brand(self):
        source = "  const text = (key) => w.words[key][0].replaceAll(\'{0}\', `SUSPECT ${there}`).replaceAll(\'{1}\', `SUSPECT ${here}`);\\n  const NAMES = [\'SUSPECT NATIVE\', \'SUSPECT CLASSIC\'];"
        result = prepare.brand_preview_labels(source)
        self.assertIn("LARPINGBEER CLASSIC", result)
        self.assertIn("SUSPECT NATIVE", result)
        self.assertIn("engineName(there)", result)
        with self.assertRaises(ValueError):
            prepare.brand_preview_labels("no engine labels here")

    def test_rgb(self):
        self.assertEqual(prepare.rgb("FFBA52"), "[0xFF, 0xBA, 0x52]")


if __name__ == "__main__":
    unittest.main()
