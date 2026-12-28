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

    def test_rgb(self):
        self.assertEqual(prepare.rgb("FFBA52"), "[0xFF, 0xBA, 0x52]")


if __name__ == "__main__":
    unittest.main()
