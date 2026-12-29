# SPDX-License-Identifier: MIT
"""Check the owned launcher against the pinned Tauri command handler."""
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LauncherContracts(unittest.TestCase):
    def test_invoked_commands_exist_in_pinned_handler(self):
        source = subprocess.check_output(
            ["git", "-C", str(ROOT / "vendor/suspect"), "show",
             "HEAD:launcher/src-tauri/src/lib.rs"], text=True, encoding="utf-8")
        handler = source.split("tauri::generate_handler![", 1)[1].split("]", 1)[0]
        commands = {item.strip().rsplit("::", 1)[-1] for item in handler.split(",")}
        # This command is registered by the LarpingBeer preparation step.
        commands.update({"inspect_game", "find_game", "bundled_status", "bundled_install"})
        app = (ROOT / "launcher/lb-app.js").read_text(encoding="utf-8")
        invoked = set(re.findall(r"invoke\('([a-z_]+)'", app))
        self.assertTrue(invoked)
        self.assertFalse(invoked - commands, invoked - commands)

    def test_launcher_has_no_remote_assets_or_browser_dialogs(self):
        for path in (ROOT / "launcher").glob("*.js"):
            source = path.read_text(encoding="utf-8")
            with self.subTest(path=path.name):
                self.assertNotRegex(source, r"\b(?:fetch|alert|confirm|prompt)\s*\(")
                self.assertNotRegex(source, r"https?://(?!www\.w3\.org/2000/svg)")
