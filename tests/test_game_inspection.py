# SPDX-License-Identifier: MIT
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("prepare", Path(__file__).resolve().parents[1] / "tools" / "prepare.py")
prepare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)


class GameInspectionRegistration(unittest.TestCase):
    def test_registers_command_and_owned_module(self):
        path = "launcher/src-tauri/src/lib.rs"
        source = ('mod game_defaults;\n#[tauri::command]\nasync fn set_game(path: String) {}\n'
                  '        let mut cfg = Config::load(&home);\n        cfg.game_dir = dir.display().to_string();\n'
                  '            set_game,')
        out = {path: source.encode()}
        prepare.game_inspection(out)
        lib = out[path].decode()
        self.assertIn("mod game_discovery;", lib)
        self.assertIn("mod bundled;", lib)
        self.assertIn("bundled::backup_config(&home)?;\n        let mut cfg", lib)
        self.assertIn("bundled::bundled_install,", lib)
        self.assertIn("async fn inspect_game(", lib)
        self.assertIn("            inspect_game,\n            game_discovery::find_game,", lib)
        self.assertIn("launcher/src-tauri/src/game_discovery.rs", out)

    def test_missing_anchor_is_rejected(self):
        with self.assertRaises(ValueError):
            prepare.game_inspection({"launcher/src-tauri/src/lib.rs": b"unexpected"})
