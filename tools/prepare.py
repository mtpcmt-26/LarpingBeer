# SPDX-License-Identifier: MIT
"""Prepare a pinned Suspect checkout for LarpingBeer builds.

Only the named files in vendor/suspect are changed. Read originals from Git
so repeated runs are deterministic. Use a clean, disposable checkout.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UP = ROOT / "vendor" / "suspect"
PIN = "4239c23e2f4e8da40cb08b35f09a81b52697def1"
OVERLAY = ROOT / "overlay"


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Expected exactly one occurrence of " + repr(old))
    return text.replace(old, new, 1)


def substitute(text, pattern, replacement):
    result, count = re.subn(pattern, lambda _: replacement, text, flags=re.M | re.S)
    if count != 1:
        raise ValueError("Expected exactly one match for " + pattern)
    return result


def original(path):
    return subprocess.check_output(
        ["git", "-C", str(UP), "show", "HEAD:" + path]
    ).decode("utf-8")


def disable_command(text, name, args):
    pattern = r"^async fn " + name + r"\(" + re.escape(args) + r"\) -> Answer<\(\)> \{.*?^\}"
    body = "async fn " + name + "(" + args + ") -> Answer<()> {\n"
    if args:
        body += "    let _ = app;\n"
    body += '    Err("LarpingBeer launcher replacement is disabled".into())\n}'
    return substitute(text, pattern, body)


def rgb(hex_value):
    return "[" + ", ".join("0x" + hex_value[i:i+2] for i in (0, 2, 4)) + "]"


def shared_theme(text):
    colors = {
        "SURFACE_VOID": "111210", "SURFACE_BASE": "191B18",
        "SURFACE_RAISED": "20211C", "SURFACE_OVERLAY": "292C25",
        "SURFACE_HOVER": "393426", "TEXT_PRIMARY": "F8FAF5",
        "TEXT_SECONDARY": "D2CBBD", "TEXT_TERTIARY": "AAA397",
        "TEXT_DISABLED": "929084", "BORDER_HAIRLINE": "34352E",
        "BORDER_STRONG": "585246", "BORDER_CONTROL": "A18D68",
        "BORDER_CONTROL_GLASS": "B2A181", "ACCENT_MAGENTA": "E3982C",
        "ACCENT_CYAN": "FFBA52", "GLASS_WORST_CASE": "2C281F",
        "STATUS_EXPERIMENTAL": "DCD0B9",
    }
    for name, value in colors.items():
        pattern = r"(\bpub const " + name + r": Rgba = Rgba::hex\()0x[0-9A-Fa-f]+(\);)"
        text, n = re.subn(pattern, lambda m: m[1] + "0x" + value + m[2], text)
        if n != 1:
            raise ValueError("Missing shared theme token " + name)
    text = once(text, "[ACCENT_CYAN, Rgba::hex(0x7DC6EB), ACCENT_MAGENTA]",
                "[ACCENT_CYAN, Rgba::hex(0xFFD18B), ACCENT_MAGENTA]")
    for name, value in {"RADIUS_XS": "3.0", "RADIUS_S": "5.0", "RADIUS_M": "8.0",
                        "RADIUS_L": "12.0", "RADIUS_PILL": "8.0"}.items():
        text, n = re.subn(r"(\bpub const " + name + r": f32 = )[\d.]+;",
                          lambda m: m[1] + value + ";", text)
        if n != 1:
            raise ValueError("Missing radius " + name)
    tests = r'''#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tokens_match_the_larpingbeer_palette() {
        assert_eq!(vd::SURFACE_VOID, Rgba::hex(0x111210));
        assert_eq!(vd::SURFACE_BASE, Rgba::hex(0x191B18));
        assert_eq!(vd::SURFACE_RAISED, Rgba::hex(0x20211C));
        assert_eq!(vd::SURFACE_OVERLAY, Rgba::hex(0x292C25));
        assert_eq!(vd::SURFACE_HOVER, Rgba::hex(0x393426));
        assert_eq!(vd::TEXT_PRIMARY, Rgba::hex(0xF8FAF5));
        assert_eq!(vd::TEXT_SECONDARY, Rgba::hex(0xD2CBBD));
        assert_eq!(vd::TEXT_TERTIARY, Rgba::hex(0xAAA397));
        assert_eq!(vd::BORDER_HAIRLINE, Rgba::hex(0x34352E));
        assert_eq!(vd::BORDER_CONTROL, Rgba::hex(0xA18D68));
        assert_eq!(vd::ACCENT_CYAN, Rgba::hex(0xFFBA52));
        assert_eq!(vd::ACCENT_MAGENTA, Rgba::hex(0xE3982C));
    }

    #[test]
    fn glass_alpha_and_luminance_remain_bounded() {
        assert_eq!((vd::GLASS_TINT_ALPHA * 255.0).round() as u8, vd::GLASS_TINT_SHEET.a);
        assert!((vd::GLASS_WORST_CASE.relative_luminance() - 0.0215).abs() < 0.0005);
    }

    #[test]
    fn spring_tokens_match_the_reported_table() {
        let table: Vec<(f64, f64)> = SPRINGS.iter().map(|s| (s.k, s.zeta)).collect();
        assert_eq!(table, vec![
            (1400.0, 1.0), (900.0, 0.82), (1000.0, 0.70),
            (380.0, 0.90), (520.0, 0.72), (260.0, 1.0), (170.0, 1.0),
        ]);
    }

    #[test]
    fn text_and_accent_contrast_remain_readable() {
        let raised = vd::SURFACE_RAISED;
        assert!((contrast_ratio(vd::TEXT_PRIMARY, raised) - 15.42).abs() < 0.10);
        assert!((contrast_ratio(vd::TEXT_SECONDARY, raised) - 10.05).abs() < 0.10);
        assert!((contrast_ratio(vd::TEXT_TERTIARY, raised) - 6.48).abs() < 0.10);
        for stop in vd::SUNSET_STOPS {
            assert!(contrast_ratio(vd::ON_ACCENT, stop) >= 4.5);
        }
    }

    #[test]
    fn packed_rgba_round_trips() {
        let color = Rgba { r: 1, g: 2, b: 3, a: 4 };
        assert_eq!(Rgba::unpack(color.pack()), color);
        assert_eq!(color.pack(), 0x04030201);
    }
}
'''
    return once(text[:text.index("#[cfg(test)]\nmod tests")], "pub mod vd {", "pub mod vd {") + tests


def gpu_theme(text):
    colors = {
        "SCRIM": "111210", "GROUND": "20211C", "GROUND_TOP": "292C25",
        "EDGE": "191B18", "LIFT": "393426", "TRACK": "4A4438",
        "SHEET": "24231D", "LINE": "34352E", "RIM": "A18D68",
        "BORDER": "FFBA52", "BORDER_HI": "F4F1E8", "ACCENT": "FFBA52",
        "ACCENT_DEEP": "E3982C", "SILVER_TOP": "FFCA76", "SILVER_BOT": "E3982C",
        "INK": "111210", "KNOB_RING": "393426", "WHITE": "F4F1E8",
        "TEXT": "D2CBBD", "DIM": "AAA397",
    }
    for name, value in colors.items():
        pattern = r"(\bpub const " + name + r": Rgb = )\[[^\]]+\];"
        text, n = re.subn(pattern, lambda m: m[1] + rgb(value) + ";", text)
        if n != 1:
            raise ValueError("Missing GPU theme token " + name)
    tests = r'''#[cfg(test)]
mod tests {
    use super::*;

    fn luminance(c: Rgb) -> f64 {
        let lin = |v: u8| {
            let x = f64::from(v) / 255.0;
            if x <= 0.04045 { x / 12.92 } else { ((x + 0.055) / 1.055).powf(2.4) }
        };
        0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2])
    }
    fn contrast(a: Rgb, b: Rgb) -> f64 {
        let (a, b) = (luminance(a), luminance(b));
        (a.max(b) + 0.05) / (a.min(b) + 0.05)
    }

    #[test]
    fn palette_matches_larpingbeer_identity() {
        assert_eq!([GROUND, GROUND_TOP, EDGE, LIFT], [[0x20, 0x21, 0x1C], [0x29, 0x2C, 0x25], [0x19, 0x1B, 0x18], [0x39, 0x34, 0x26]]);
        assert_eq!([LINE, TRACK, RIM], [[0x34, 0x35, 0x2E], [0x4A, 0x44, 0x38], [0xA1, 0x8D, 0x68]]);
        assert_eq!([ACCENT, ACCENT_DEEP, BORDER], [[0xFF, 0xBA, 0x52], [0xE3, 0x98, 0x2C], [0xFF, 0xBA, 0x52]]);
        assert_eq!([WHITE, TEXT, DIM, INK], [[0xF4, 0xF1, 0xE8], [0xD2, 0xCB, 0xBD], [0xAA, 0xA3, 0x97], [0x11, 0x12, 0x10]]);
        assert_eq!((MARK, KNOB), (WHITE, WHITE));
    }

    #[test]
    fn only_background_tokens_are_classified_as_grounds() {
        for ground in [GROUND, GROUND_TOP, EDGE, LIFT, TRACK] {
            assert!(is_ground(ground));
        }
        for color in [SHEET, LINE, RIM, BORDER, ACCENT, ACCENT_DEEP, WHITE, TEXT, DIM, INK, SILVER_BOT, WARN, ERROR, SCRIM] {
            assert!(!is_ground(color));
        }
    }

    #[test]
    fn text_and_control_contrast_hold_on_every_ground() {
        for ground in [GROUND, GROUND_TOP, EDGE, LIFT, SHEET] {
            for text in [WHITE, TEXT, DIM] {
                assert!(contrast(text, ground) >= 4.5, "{text:?} on {ground:?}");
            }
            assert!(contrast(ACCENT, ground) >= 3.0, "accent on {ground:?}");
            assert!(contrast(RIM, ground) >= 3.0, "control rim on {ground:?}");
        }
        for field in [ACCENT, ACCENT_DEEP, SILVER_TOP, SILVER_BOT, WHITE] {
            assert!(contrast(INK, field) >= 7.0, "ink on {field:?}");
        }
    }

    #[test]
    fn hairlines_are_visible_without_becoming_control_borders() {
        for ground in [GROUND, GROUND_TOP, EDGE] {
            let ratio = contrast(LINE, ground);
            assert!((1.1..3.0).contains(&ratio), "{ground:?}: {ratio:.2}");
        }
    }
}
'''
    return text[:text.index("#[cfg(test)]\nmod tests")] + tests


def render_index(text):
    text = once(text, 'class="is-intro"', 'class=""')
    text = once(text, "<title>Suspect</title>", "<title>LarpingBeer</title>")
    brand = '''<button class="vs-mark" type="button" aria-label="LarpingBeer home"><svg viewBox="0 0 32 32" aria-hidden="true"><path fill="#ffba52" d="M4 5h6v22H4zM13 5h6v22h-6zM22 5h6v22h-6z"/></svg><span>LarpingBeer</span></button><span class="lb-preview">Preview</span>'''
    text = substitute(text, r'<button class="vs-mark".*?</button>', brand)
    text = once(text, '  <script src="crystal.js"></script>\n', "")
    text = once(text, 'src="stage.js"', 'src="lb-stage.js"')
    text = once(text, "</head>", '  <link rel="stylesheet" href="lb-theme.css">\n</head>')
    text = once(text, '<script src="app.js"></script>',
                '<script src="app.js"></script>\n  <script src="lb-navigation.js"></script>')
    return text


BUILD_RS = r'''// SPDX-License-Identifier: MIT
fn main() {
    let icon = std::path::Path::new("icons").join("icon.ico");
    let bytes = std::fs::read("larpingbeer.ico").expect("LarpingBeer icon");
    assert!(bytes.starts_with(&[0, 0, 1, 0]), "Invalid ICO");
    std::fs::create_dir_all("icons").expect("create icon folder");
    std::fs::write(icon, bytes).expect("write icon");
    println!("cargo:rerun-if-env-changed=LB_BUNDLED_CLASSIC_SHA256");
    println!("cargo:rerun-if-changed=larpingbeer.ico");
    println!("cargo:rerun-if-changed=../ui");
    let windows = tauri_build::WindowsAttributes::new()
        .app_manifest(include_str!("windows-app-manifest.xml"));
    tauri_build::try_build(tauri_build::Attributes::new().windows_attributes(windows))
        .expect("tauri-build");
}
'''


def extend_uiacl(text):
    text = once(text, 'const SCRIPTS: [(&str, &str); 9]', 'const SCRIPTS: [(&str, &str); 18]')
    names = ("lb-navigation.js", "lb-stage.js", "lb-api.js", "lb-state.js",
             "lb-details.js", "lb-views.js", "lb-app.js", "lb-scene.js", "lb-model.js")
    entries = "".join(f', ("{name}", include_str!("../../ui/{name}"))' for name in names)
    text = once(text, '("prepare.js", include_str!("../../ui/prepare.js"))];',
                '("prepare.js", include_str!("../../ui/prepare.js"))' + entries + '];')
    # The owned shell invokes commands through its own bridge. Check those
    # names against the same handler list as the inherited workspace.
    check = '''    for (n, line) in code_lines(include_str!("../../ui/lb-app.js")) {
        for name in line.split("invoke('").skip(1).filter_map(|rest| rest.split(char::from(39)).next()) {
            if commands.contains(name) {
                asked.insert(name);
            } else {
                unknown.push(format!("lb-app.js:{n}: {name}"));
            }
        }
    }
'''
    anchor = '    assert!(unknown.is_empty(), "no such command: {unknown:#?}");'
    return once(text, anchor, check + anchor)


def build_engine_script(text):
    return once(text, "[ValidateSet('dist', 'release')][string]$CargoProfile = 'dist',",
                "[ValidateSet('dist', 'release', 'release-znver5')][string]$CargoProfile = 'dist',")


def manifest_diagnostic(text):
    old = '''                None => say("game_manifest_unknown", "warn", none()),
                _ => {}
            }
        }'''
    new = '''                None => say("game_manifest_unknown", "warn", none()),
                _ => {}
            }
        } else {
            // A missing manifest is unverifiable, not implicitly compatible.
            say("game_manifest_unknown", "warn", none());
        }'''
    return once(text, old, new)

def game_metadata(out):
    cargo_path = "launcher/src-tauri/Cargo.toml"
    cargo = once(original(cargo_path), 'serde_json = "1"\n', 'serde_json = "1"\nquick-xml = "=0.42.0"\n')
    out[cargo_path] = cargo.encode()
    lock_path = "launcher/src-tauri/Cargo.lock"
    lock = once(original(lock_path), 'name = "victory-suspect-launcher"\nversion = "3.1.0"\ndependencies = [\n',
                'name = "victory-suspect-launcher"\nversion = "3.1.0"\ndependencies = [\n "quick-xml",\n')
    out[lock_path] = secure_lock(lock).encode()
    lib_path = "launcher/src-tauri/src/lib.rs"
    out[lib_path] = once(out[lib_path].decode(), "mod checks;", "mod checks;\nmod game_manifest;").encode()
    out[lib_path] = once(out[lib_path].decode(), "mod game_manifest;",
                         "mod game_manifest;\nmod game_defaults;").encode()
    carry_path = "launcher/src-tauri/src/carry.rs"
    carry = original(carry_path)
    carry = once(carry, "        r.pc_keys = new_here(home);", """        if arch.rtx() && new_here(home) && ini.trim().is_empty()
            && cfg.options.is_empty() && cfg.picture.is_empty() && cfg.experiments.is_empty()
        {
            crate::game_defaults::apply(home, &mut doc)?;
        }
        r.pc_keys = new_here(home);""")
    carry = once(carry, "fn a_new_install_on_an_rtx_card_has_ray_reconstruction_on_and_who_turns_it_off_keeps_it_off()",
                 "fn a_new_install_uses_the_performance_defaults_and_keeps_later_choices()")
    carry = once(carry, '[(Arch::Turing, "on"), (Arch::Blackwell, "on"), (Arch::TuringGtx, "off"), (Arch::Unknown, "off")]',
                 '[(Arch::Turing, "off"), (Arch::Blackwell, "off"), (Arch::TuringGtx, "off"), (Arch::Unknown, "off")]')
    out[carry_path] = carry.encode()
    out["launcher/src-tauri/src/game_defaults.rs"] = (OVERLAY / "game_defaults.rs").read_bytes()
    checks_path = "launcher/src-tauri/src/checks.rs"
    checks = once(original(checks_path), "    if crate::home::game_folder_ok(dir) {", """    if crate::home::game_folder_ok(dir) {
        if !crate::game_manifest::executable_is_x64(dir) {
            say("game_exe_format", "warn", none());
        }
        if dir.join("MicrosoftGame.Config").is_file() {
            match crate::game_manifest::read_version(dir) {
                Some(v) if v != crate::game_manifest::EXPECTED_VERSION => {
                    say("game_manifest", "warn", format!("{}.{}.{}.{}", v[0], v[1], v[2], v[3]));
                }
                None => say("game_manifest_unknown", "warn", none()),
                _ => {}
            }
        }""")
    checks = manifest_diagnostic(checks)
    out[checks_path] = checks.encode()
    words_path = "launcher/ui/i18n.js"
    words = once(original(words_path), "  c_game_build:", """  c_game_exe_format: ['The game executable could not be verified as an x64 Windows executable.', 'No se pudo verificar que el ejecutable sea un programa Windows x64.'],
  c_game_manifest: ['The manifest reports version {0}. This engine targets 1.0.2.1.', 'El manifiesto indica la versión {0}. Este motor está diseñado para 1.0.2.1.'],
  c_game_manifest_unknown: ['The game manifest version could not be read.', 'No se pudo leer la versión del manifiesto del juego.'],
  c_game_build:""")
    out[words_path] = words.encode()
    out["launcher/src-tauri/src/game_manifest.rs"] = (OVERLAY / "game_manifest.rs").read_bytes()


def game_inspection(out):
    """Register the independently owned, read-only game inspection command."""
    path = "launcher/src-tauri/src/lib.rs"
    lib = out[path].decode()
    lib = once(lib, "mod game_defaults;", "mod game_defaults;\npub mod game_discovery;\npub mod bundled;")
    lib = once(lib, "#[tauri::command]\nasync fn set_game(", """#[tauri::command]
async fn inspect_game(path: String) -> Answer<game_discovery::Inspection> {
    off(move || game_discovery::inspect(Path::new(&path))).await
}

#[tauri::command]
async fn set_game(""")
    lib = once(lib, "            set_game,", "            inspect_game,\n            game_discovery::find_game,\n            bundled::bundled_status,\n            bundled::bundled_install,\n            set_game,")
    lib = once(lib, "        let mut cfg = Config::load(&home);\n        cfg.game_dir = dir.display().to_string();",
               "        bundled::backup_config(&home)?;\n        let mut cfg = Config::load(&home);\n        cfg.game_dir = dir.display().to_string();")
    out[path] = lib.encode()
    out["launcher/src-tauri/src/game_discovery.rs"] = (OVERLAY / "game_discovery.rs").read_bytes()
    out["launcher/src-tauri/src/bundled.rs"] = (OVERLAY / "bundled.rs").read_bytes()


def ingame_brand(text):
    # Preserve the renderer API while replacing the upstream mark with the
    # three-bar LarpingBeer symbol shared by the launcher.
    constants = '''pub const INK: Rgba = Rgba::hex(0xFFF8EB);
pub const SILVER: [Rgba; 3] = [Rgba::hex(0xFFCA76), INK, Rgba::hex(0xE3982C)];
pub const WIDE: f32 = 32.0;
pub const HIGH: f32 = 32.0;
const BAR_A: [(f32, f32); 4] = [(4.0, 5.0), (10.0, 5.0), (10.0, 27.0), (4.0, 27.0)];
const BAR_B: [(f32, f32); 4] = [(13.0, 5.0), (19.0, 5.0), (19.0, 27.0), (13.0, 27.0)];
const BAR_C: [(f32, f32); 4] = [(22.0, 5.0), (28.0, 5.0), (28.0, 27.0), (22.0, 27.0)];
pub const OUTLINES: [&[(f32, f32)]; 3] = [&BAR_A, &BAR_B, &BAR_C];

'''
    text = substitute(text, r"^/// Cold white:.*?(?=^/// The most pixels a row may have\.)", constants)
    tests = '''#[cfg(test)]
mod tests {
    use super::*;

    fn area(outline: &[(f32, f32)]) -> f32 {
        let twice: f32 = (0..outline.len()).map(|i| {
            let ((x0, y0), (x1, y1)) = (outline[i], outline[(i + 1) % outline.len()]);
            x0 * y1 - x1 * y0
        }).sum();
        twice.abs() * 0.5
    }

    #[test]
    fn rasterized_rows_cover_the_area_of_each_bar() {
        for outline in OUTLINES {
            let (scale, mut sum) = (2.0, 0.0);
            for line in 0..(HIGH * scale).ceil() as usize {
                let mut row = [0.0f32; MOST];
                for k in 0..LINES {
                    let y = (line as f32 + (k as f32 + 0.5) / LINES as f32) / scale;
                    spans(outline, y, |a, b| cover(&mut row, a * scale, b * scale, 1.0 / LINES as f32));
                }
                assert!(row.iter().all(|&c| c <= 1.001));
                sum += row.iter().sum::<f32>() / (scale * scale);
            }
            assert!((sum - area(outline)).abs() < area(outline) * 0.01);
        }
    }

    #[test]
    fn bars_are_inside_the_mark_and_separated() {
        assert_eq!(OUTLINES.len(), 3);
        let mut previous = 0.0;
        for outline in OUTLINES {
            let left = outline.iter().map(|p| p.0).fold(f32::INFINITY, f32::min);
            let right = outline.iter().map(|p| p.0).fold(0.0, f32::max);
            assert!(left > previous && right <= WIDE);
            for &(x, y) in outline {
                assert!((0.0..=WIDE).contains(&x) && (0.0..=HIGH).contains(&y));
            }
            previous = right;
        }
        assert_eq!(along(SILVER, 0.0), SILVER[0]);
        assert_eq!(along(SILVER, 0.5), SILVER[1]);
        assert_eq!(along(SILVER, 1.0), SILVER[2]);
    }

    #[test]
    fn bar_geometry_matches_the_three_bar_mark() {
        assert_eq!((WIDE, HIGH), (32.0, 32.0));
        for outline in OUTLINES {
            assert!((area(outline) - 132.0).abs() < 0.01);
        }
    }
}
'''
    return substitute(text, r"^#\[cfg\(test\)\]\nmod tests \{.*\Z", tests)


def ingame_labels(text):
    text = once(text, '"SUSPECT SETTINGS"', '"LARPINGBEER / CONTROL"')
    return once(text, '        None => "Graphics",', '        None => v.tab.short_label(),')


def flight_timing(text):
    # QPC commonly runs at 10 MHz. This exact integer reduction avoids a
    # wide division on that path. All other frequencies retain upstream math.
    text = once(text,
        "    let f = u128::from(freq.max(1));\n    ((u128::from(delta_ticks) * 1_000_000) / f) as u64",
        "    if freq == 10_000_000 { return delta_ticks / 10; }\n"
        "    let f = u128::from(freq.max(1));\n"
        "    ((u128::from(delta_ticks) * 1_000_000) / f) as u64")
    text = once(text,
        "pub fn note_submit_end(start_qpc: u64) {\n"
        "    ACTIVE.submits.fetch_add(1, Ordering::Relaxed);\n"
        "    if !enabled() || start_qpc == 0 {\n"
        "        return;\n"
        "    }",
        "pub fn note_submit_end(start_qpc: u64) {\n"
        "    if !enabled() {\n"
        "        return;\n"
        "    }\n"
        "    ACTIVE.submits.fetch_add(1, Ordering::Relaxed);\n"
        "    if start_qpc == 0 {\n"
        "        return;\n"
        "    }")
    text = once(text,
        "pub fn add_tex_drain_us(us: u64) {\n"
        "    if us != 0 {\n"
        "        ACTIVE.tex_drain_us.fetch_add(us, Ordering::Relaxed);\n"
        "    }\n"
        "}",
        "pub fn add_tex_drain_us(us: u64) {\n"
        "    if us != 0 && enabled() {\n"
        "        ACTIVE.tex_drain_us.fetch_add(us, Ordering::Relaxed);\n"
        "    }\n"
        "}")
    text = once(text,
        "pub fn add_bink_us(us: u64) {\n"
        "    if us != 0 {\n"
        "        ACTIVE.bink_us.fetch_add(us, Ordering::Relaxed);\n"
        "    }\n"
        "}",
        "pub fn add_bink_us(us: u64) {\n"
        "    if us != 0 && enabled() {\n"
        "        ACTIVE.bink_us.fetch_add(us, Ordering::Relaxed);\n"
        "    }\n"
        "}")
    text = once(text,
        "static MAX_FRAME_GAP_US: AtomicU64 = AtomicU64::new(0);\nstatic MAX_PRE_SUBMIT_US: AtomicU64 = AtomicU64::new(0);",
        "static MAX_FRAME_GAP_TICKS: AtomicU64 = AtomicU64::new(0);\n"
        "static MAX_PRE_SUBMIT_TICKS: AtomicU64 = AtomicU64::new(0);\n"
        "static HITCH_THRESHOLD_TICKS: OnceLock<(u64, u64)> = OnceLock::new();")
    text = once(text,
        "static LAST_CPU_US: AtomicU32 = AtomicU32::new(0);\n\n"
        "pub fn last_cpu_ms() -> f32 {\n"
        "    LAST_CPU_US.load(Ordering::Relaxed) as f32 / 1000.0\n"
        "}\n\n"
        "fn cpu_us(prev: u64, call: u64, freq: u64) -> u32 {\n"
        "    if prev != 0 && call > prev {\n"
        "        qpc_to_us(call - prev, freq).min(u64::from(u32::MAX)) as u32\n"
        "    } else {\n"
        "        0\n"
        "    }\n"
        "}",
        "static LAST_CPU_TICKS: AtomicU64 = AtomicU64::new(0);\n\n"
        "pub fn last_cpu_ms() -> f32 {\n"
        "    ticks_to_cpu_us(LAST_CPU_TICKS.load(Ordering::Relaxed), qpc_freq()) as f32 / 1000.0\n"
        "}\n\n"
        "fn cpu_delta_ticks(prev: u64, call: u64) -> u64 {\n"
        "    if prev != 0 && call > prev { call - prev } else { 0 }\n"
        "}\n\n"
        "fn ticks_to_cpu_us(ticks: u64, freq: u64) -> u32 {\n"
        "    ((u128::from(ticks) * 1_000_000) / u128::from(freq.max(1))).min(u128::from(u32::MAX)) as u32\n"
        "}\n\n"
        "#[cfg(test)]\n"
        "fn cpu_us(prev: u64, call: u64, freq: u64) -> u32 {\n"
        "    ticks_to_cpu_us(cpu_delta_ticks(prev, call), freq)\n"
        "}")
    text = once(text,
        "let present_id = ACTIVE.present_id.fetch_add(1, Ordering::Relaxed) + 1;",
        "let recorder_enabled = enabled();\n"
        "    let present_id = if recorder_enabled {\n"
        "        ACTIVE.present_id.fetch_add(1, Ordering::Relaxed) + 1\n"
        "    } else {\n"
        "        0\n"
        "    };")
    old_block = (
        "    let first_submit_begin = take_before_now(&ACTIVE.first_submit_begin);\n"
        "    let phases_begin = take_before_now(&ACTIVE.phases_begin);\n"
        "    let first_subrender_task = take_before_now(&ACTIVE.first_subrender_task);\n"
        "    let last_submit_end = ACTIVE.last_submit_end.swap(0, Ordering::Relaxed);\n"
        "    let present_call = take_before_now(&ACTIVE.present_call);\n"
        "    LAST_CPU_US.store(cpu_us(prev_present_end, present_call, freq), Ordering::Relaxed);\n"
        "    let bink_us = ACTIVE.bink_us.swap(0, Ordering::Relaxed);\n"
        "    let tex_drain_us = ACTIVE.tex_drain_us.swap(0, Ordering::Relaxed);\n"
        "    let submits = ACTIVE.submits.swap(0, Ordering::Relaxed);\n"
        "    let max_submit_us = ACTIVE.max_submit_us.swap(0, Ordering::Relaxed);\n\n"
        "    let frame = FlightFrame {\n"
        "        present_id,\n"
        "        prev_present_end,\n"
        "        phases_begin,\n"
        "        first_subrender_task,\n"
        "        first_submit_begin,\n"
        "        last_submit_end,\n"
        "        present_call,\n"
        "        present_end: now,\n"
        "        pso_wait_us,\n"
        "        bink_us,\n"
        "        tex_drain_us,\n"
        "        rt_compact_count,\n"
        "        draws: draws.min(u64::from(u32::MAX)) as u32,\n"
        "        fg_state,\n"
        "        submits,\n"
        "        max_submit_us,\n"
        "    };\n\n"
        "    if prev_present_end != 0 {\n"
        "        let gap_us = frame.frame_gap_us(freq);\n"
        "        let pre_us = frame.pre_submit_gap_us(freq);\n"
        "        MAX_FRAME_GAP_US.fetch_max(gap_us, Ordering::Relaxed);\n"
        "        MAX_PRE_SUBMIT_US.fetch_max(pre_us, Ordering::Relaxed);\n"
        "        if gap_us > FRAME_GAP_TRIGGER_US {\n"
        "            OVER_33MS.fetch_add(1, Ordering::Relaxed);\n"
        "        }\n"
        "        if pre_us > PRE_SUBMIT_TRIGGER_US {\n"
        "            PRE_SUBMIT_OVER_20MS.fetch_add(1, Ordering::Relaxed);\n"
        "        }\n"
        "    }\n\n"
        "    if enabled() {\n"
        "        RING.push(&frame);\n"
        "        maybe_dispatch_dump(&RING, &frame, freq);\n"
        "    }"
    )
    new_block = (
        "    let first_submit_begin = take_before_now(&ACTIVE.first_submit_begin);\n"
        "    let present_call = take_before_now(&ACTIVE.present_call);\n"
        "    LAST_CPU_TICKS.store(cpu_delta_ticks(prev_present_end, present_call), Ordering::Relaxed);\n\n"
        "    if prev_present_end != 0 {\n"
        "        // Keep always-on hitch telemetry in raw QPC ticks; convert only on read.\n"
        "        let gap_ticks = now.saturating_sub(prev_present_end);\n"
        "        let pre_ticks = first_submit_begin.saturating_sub(prev_present_end);\n"
        "        MAX_FRAME_GAP_TICKS.fetch_max(gap_ticks, Ordering::Relaxed);\n"
        "        MAX_PRE_SUBMIT_TICKS.fetch_max(pre_ticks, Ordering::Relaxed);\n"
        "        let (frame_threshold, pre_threshold) = *HITCH_THRESHOLD_TICKS.get_or_init(|| (\n"
        "            ticks_for_us_over(freq, FRAME_GAP_TRIGGER_US),\n"
        "            ticks_for_us_over(freq, PRE_SUBMIT_TRIGGER_US),\n"
        "        ));\n"
        "        if gap_ticks >= frame_threshold {\n"
        "            OVER_33MS.fetch_add(1, Ordering::Relaxed);\n"
        "        }\n"
        "        if pre_ticks >= pre_threshold {\n"
        "            PRE_SUBMIT_OVER_20MS.fetch_add(1, Ordering::Relaxed);\n"
        "        }\n"
        "    }\n\n"
        "    // Detailed per-frame collection is strictly opt-in. The always-on\n"
        "    // CPU and hitch telemetry above does not depend on the flight recorder.\n"
        "    if recorder_enabled {\n"
        "        let phases_begin = take_before_now(&ACTIVE.phases_begin);\n"
        "        let first_subrender_task = take_before_now(&ACTIVE.first_subrender_task);\n"
        "        let last_submit_end = ACTIVE.last_submit_end.swap(0, Ordering::Relaxed);\n"
        "        let bink_us = ACTIVE.bink_us.swap(0, Ordering::Relaxed);\n"
        "        let tex_drain_us = ACTIVE.tex_drain_us.swap(0, Ordering::Relaxed);\n"
        "        let submits = ACTIVE.submits.swap(0, Ordering::Relaxed);\n"
        "        let max_submit_us = ACTIVE.max_submit_us.swap(0, Ordering::Relaxed);\n"
        "        let frame = FlightFrame {\n"
        "            present_id,\n"
        "            prev_present_end,\n"
        "            phases_begin,\n"
        "            first_subrender_task,\n"
        "            first_submit_begin,\n"
        "            last_submit_end,\n"
        "            present_call,\n"
        "            present_end: now,\n"
        "            pso_wait_us,\n"
        "            bink_us,\n"
        "            tex_drain_us,\n"
        "            rt_compact_count,\n"
        "            draws: draws.min(u64::from(u32::MAX)) as u32,\n"
        "            fg_state,\n"
        "            submits,\n"
        "            max_submit_us,\n"
        "        };\n"
        "        RING.push(&frame);\n"
        "        maybe_dispatch_dump(&RING, &frame, freq);\n"
        "    }"
    )
    text = once(text, old_block, new_block)
    text = once(text,
        "pub fn driving_counts() -> [u64; 5] {\n"
        "    [\n"
        "        OVER_33MS.load(Ordering::Relaxed),\n"
        "        PRE_SUBMIT_OVER_20MS.load(Ordering::Relaxed),\n"
        "        MAX_FRAME_GAP_US.load(Ordering::Relaxed),\n"
        "        MAX_PRE_SUBMIT_US.load(Ordering::Relaxed),\n"
        "        COMPLETED_DUMPS.load(Ordering::Relaxed),\n"
        "    ]\n"
        "}",
        "pub fn driving_counts() -> [u64; 5] {\n"
        "    let freq = qpc_freq();\n"
        "    [\n"
        "        OVER_33MS.load(Ordering::Relaxed),\n"
        "        PRE_SUBMIT_OVER_20MS.load(Ordering::Relaxed),\n"
        "        qpc_to_us(MAX_FRAME_GAP_TICKS.load(Ordering::Relaxed), freq),\n"
        "        qpc_to_us(MAX_PRE_SUBMIT_TICKS.load(Ordering::Relaxed), freq),\n"
        "        COMPLETED_DUMPS.load(Ordering::Relaxed),\n"
        "    ]\n"
        "}")
    helper = r'''
/// First tick count whose converted duration is strictly greater than the threshold.
#[inline]
fn ticks_for_us_over(freq: u64, us: u64) -> u64 {
    let numerator = (u128::from(us) + 1) * u128::from(freq.max(1));
    ((numerator + 999_999) / 1_000_000) as u64
}
'''
    text = once(text, "pub fn on_present_end(",
                helper + "\npub fn on_present_end(")
    return text + r'''

#[cfg(test)]
mod lb_qpc_tests {
    use super::*;

    #[test]
    fn agrees_with_wide_reference() {
        let reference = |ticks: u64, freq: u64| {
            ((u128::from(ticks) * 1_000_000) / u128::from(freq.max(1))) as u64
        };
        let mut ticks = 0x9e3779b97f4a7c15u64;
        for _ in 0..10_000 {
            ticks = ticks.wrapping_mul(6364136223846793005).wrapping_add(1);
            for freq in [0, 1, 1_000_000, 3_125_000, 10_000_000, 24_000_000, u64::MAX] {
                assert_eq!(qpc_to_us(ticks, freq), reference(ticks, freq));
            }
        }
        for ticks in [0, 1, 9, 10, 11, u64::MAX] {
            assert_eq!(qpc_to_us(ticks, 10_000_000), reference(ticks, 10_000_000));
        }
    }

    #[test]
    fn tick_thresholds_preserve_strict_microsecond_boundaries() {
        for freq in [1, 1_000_000, 3_125_000, 10_000_000, 24_000_000, u64::MAX] {
            for threshold in [FRAME_GAP_TRIGGER_US, PRE_SUBMIT_TRIGGER_US] {
                let first_over = ticks_for_us_over(freq, threshold);
                assert!(first_over > 0);
                assert!(qpc_to_us(first_over - 1, freq) <= threshold,
                    "freq={freq}, threshold={threshold}");
                assert!(qpc_to_us(first_over, freq) > threshold,
                    "freq={freq}, threshold={threshold}");
            }
        }
    }

    #[test]
    fn max_tick_conversion_matches_maximum_of_converted_samples() {
        for freq in [1_000_000, 3_125_000, 10_000_000, 24_000_000, u64::MAX] {
            let samples = [0, 1, 9, 10, 11, 20_001, 335_001, u64::MAX];
            let max_ticks = *samples.iter().max().unwrap();
            let old_max = samples.iter().map(|&v| qpc_to_us(v, freq)).max().unwrap();
            assert_eq!(qpc_to_us(max_ticks, freq), old_max);
        }
    }

    #[test]
    fn cpu_delta_keeps_previous_timestamp_validation() {
        assert_eq!(cpu_delta_ticks(0, 42_000), 0);
        assert_eq!(cpu_delta_ticks(1_000, 0), 0);
        assert_eq!(cpu_delta_ticks(42_000, 1_000), 0);
        assert_eq!(cpu_delta_ticks(1_000, 42_000), 41_000);
        assert_eq!(ticks_to_cpu_us(cpu_delta_ticks(1, u64::MAX), 1_000_000), u32::MAX);
        assert_eq!(ticks_to_cpu_us(u64::MAX, 1), u32::MAX);
    }
}
'''


def adaptive_deferred_lists(text):
    """Preserve the upstream default: deferred MT command lists are not safe to enable blindly."""
    required = [
        'Some("1" | "on" | "true" | "yes") => Self::On,',
        'Some("auto") => Self::Auto,',
        '_ => Self::Off,',
        "default OFF",
    ]
    if not all(item in text for item in required):
        raise ValueError("Upstream deferred-list behavior changed; review before patching")
    return text


def enable_copy_batch_and_budget_guards(text):
    """Keep unbenchmarked synchronization and slab-budget experiments opt-in."""
    required = [
        '"SUSPECT_COPY_BATCH_BARRIERS"',
        "env_bool_default_off",
        "OWNED_SLAB_BUDGET",
        "default_on: false",
    ]
    if not all(item in text for item in required):
        raise ValueError("Upstream copy-barrier or slab-budget defaults changed; review before patching")
    return text


def secure_lock(text):
    # Keep the upstream dependency graph, updating only these compatible
    # security patches. Cargo --locked verifies the resulting graph in CI.
    registry = 'source = "registry+https://github.com/rust-lang/crates.io-index"\n'
    for name, old, old_sha, new, new_sha in [
        ("serde_json", "1.0.154", "e7e9cc8b1b85264074fbcc02a88680c4096b1e47df8f739dceb03bf482f04bd6",
         "1.0.157", "debc07d7854b58dfc9e9b75c1ed833dbc8fa7e5a1458fc0c7e33d217567eb9cc"),
        ("curve25519-dalek", "4.1.3", "97fb8b7c4503de7d6ae7b42ab72a5a59857b4c937ec27a3d4539dba95b5ab2be",
         "4.1.4", "00ec63202285a38b173f6a32e4d8accb41002d00329bffad4e59b9f2741dc8e2"),
    ]:
        prefix = f'name = "{name}"\nversion = "'
        before = prefix + old + '"\n' + registry + f'checksum = "{old_sha}"'
        after = prefix + new + '"\n' + registry + f'checksum = "{new_sha}"'
        text = once(text, before, after)
    return text


def archive_safety(out):
    """Use one preflight and bounded extractor for local engines and save ZIPs."""
    lib = "launcher/src-tauri/src/lib.rs"
    out[lib] = once(out[lib].decode(), "mod checks;", "pub mod archive_guard;\nmod checks;").encode()
    out["launcher/src-tauri/src/archive_guard.rs"] = (OVERLAY / "archive_guard.rs").read_bytes()
    update = "launcher/src-tauri/src/update.rs"
    source = out[update].decode()
    source = substitute(source, r"^fn unpack\(zip: &Path, to: &Path\) -> Result<\(\), String> \{.*?^\}",
        """fn unpack(zip: &Path, to: &Path) -> Result<(), String> {
    crate::archive_guard::extract(zip, to, 20_000, 3 * DOWNLOAD_MOST)
}""")
    source = once(source, "    if !std::fs::symlink_metadata(part).is_ok_and(|m| m.is_dir()) {",
        """    if !crate::archive_guard::ordinary_tree(part)
        || crate::archive_guard::validate_file(zip, 20_000, 3 * DOWNLOAD_MOST).is_err() {""")
    source = substitute(source, r"^pub fn copy_tree\(from: &Path, to: &Path\) -> Result<\(\), String> \{.*?^\}",
        """pub fn copy_tree(from: &Path, to: &Path) -> Result<(), String> {
    crate::archive_guard::copy_tree(from, to)
}""")
    source = once(source, "    clear(&part)?;\n    let done = copy_tree(from, &part)",
        "    crate::archive_guard::separate_paths(from, &part)?;\n    clear(&part)?;\n    let done = copy_tree(from, &part)")
    source = once(source, "            std::io::copy(&mut f, &mut h).ok()?;",
        """            let expected = f.size();
            let read = std::io::copy(&mut std::io::Read::take(&mut f, expected.saturating_add(1)), &mut h).ok()?;
            if read != expected { return Some(false); }""")
    source = once(source,
        '        let mut z = zip::ZipArchive::new(std::fs::File::open(from).map_err(|e| e.to_string())?).map_err(|_| "not_engine")?;',
        '        let mut z = crate::archive_guard::open(from, 20_000).map_err(|_| "not_engine")?;')
    source = once(source, 'zip::ZipArchive::new(open(zip)?).ok()?',
                  'crate::archive_guard::open(zip, 20_000).ok()?')
    source = once(source, '.replace("DKSus17/Suspect", "other/other")',
                  '.replace("mtpcmt-26/LarpingBeer", "other/other")')
    out[update] = source.encode()
    saves = "launcher/src-tauri/src/saves.rs"
    source = original(saves)
    source = substitute(source, r"^pub\(crate\) fn unzip\(file: &Path, to: &Path\) -> Result<\(\), String> \{.*?^\}",
        """pub(crate) fn unzip(file: &Path, to: &Path) -> Result<(), String> {
    crate::archive_guard::extract(file, to, IMPORT_MAX_FILES, IMPORT_MAX_BYTES)
}""")
    out[saves] = source.encode()
    mods = "launcher/src-tauri/src/mods/add.rs"
    source = original(mods)
    source = once(source, '    let mut zip = zip::ZipArchive::new(file).map_err(broken)?;',
                  """    let mut zip = crate::archive_guard::open(path, MOST).map_err(|e| match e.as_str() {
        "duplicate ZIP entries" => Error::Twice(name.clone()),
        "archive has too many entries" => Error::Many,
        _ => Error::Zip(e),
    })?;""")
    source = once(source, """        crate::update::copy_tree(from, to).map_err(|e| {
            let _ = fs::remove_dir_all(to);
            std::io::Error::other(e)
        })?;""", """        crate::update::copy_tree(from, to).map_err(std::io::Error::other)?;""")
    out[mods] = source.encode()




def remaining_archive_reads(out):
    """Preflight local archives before allocating ZIP entry tables."""
    path = "launcher/src-tauri/src/component_runtime.rs"
    source = original(path)
    source = once(source,
        'zip::ZipArchive::new(fs::File::open(path).map_err(|e| e.to_string())?)',
        'crate::archive_guard::open(path, FILES.len() + 2)')
    out[path] = source.encode()
    path = "launcher/src-tauri/src/nvfiles/find.rs"
    source = original(path)
    source = once(source,
        'std::fs::File::open(path).ok().and_then(|f| zip::ZipArchive::new(std::io::BufReader::new(f)).ok())',
        'crate::archive_guard::open(path, 20_000).ok()')
    out[path] = source.encode()
    path = "launcher/src-tauri/src/nvfiles.rs"
    source = original(path)
    source = once(source, 'zip::ZipArchive::new(std::fs::File::open(delta)?)?',
                  'crate::archive_guard::open(delta, 20_000).map_err(std::io::Error::other)?')
    source = once(source, 'zip::ZipArchive::new(std::fs::File::open(z).ok()?).ok()?',
                  'crate::archive_guard::open(z, 20_000).ok()?')
    out[path] = source.encode()
    path = "launcher/src-tauri/src/tools/mfg.rs"
    source = original(path)
    source = once(source, 'zip::ZipArchive::new(file).map_err(|e| format!("mfg_zip:{e}"))?',
        """crate::archive_guard::open_reader(file, 20_000).map_err(|e| {
        if e == "duplicate ZIP entries" { "mfg_zip_many".into() } else { format!("mfg_zip:{e}") }
    })?""")
    out[path] = source.encode()


def regression_compatibility(out):
    """Adapt upstream fixtures to our renamed paths and Windows path aliases."""
    path = "launcher/src-tauri/src/home/place/tests.rs"
    source = original(path)
    source = once(source, 'Err("SUSPECT_HOME must be an absolute folder".into())',
                  'Err("LARPINGBEER_HOME must be an absolute folder".into())')
    source = once(source, 'Err("VICTORY_SUSPECT_HOME must be an absolute folder".into())',
                  'Err("LARPINGBEER_LEGACY_HOME must be an absolute folder".into())')
    out[path] = source.encode()
    path = "launcher/src-tauri/src/mods.rs"
    source = original(path)
    source = once(source, 'local.join("VIctorySuspect/mods/there.asi")',
                  'local.join(home::FOLDER_BEFORE).join("mods/there.asi")')
    if source.count('local.join("VIctorySuspect")') != 2:
        raise ValueError("Unexpected legacy mod fixtures")
    out[path] = source.replace('local.join("VIctorySuspect")', 'local.join(home::FOLDER_BEFORE)').encode()
    path = "launcher/src-tauri/src/shortcut.rs"
    source = original(path)
    source = substitute(source, r"^fn same\(a: &Path, b: &Path\) -> bool \{.*?^\}",
        """fn same(a: &Path, b: &Path) -> bool {
    fn normalized(path: &Path) -> PathBuf {
        std::fs::canonicalize(path).or_else(|_| {
            let parent = path.parent().ok_or_else(|| std::io::Error::other("no parent"))?;
            let name = path.file_name().ok_or_else(|| std::io::Error::other("no name"))?;
            std::fs::canonicalize(parent).map(|p| p.join(name))
        }).unwrap_or_else(|_| path.to_path_buf())
    }
    normalized(a).as_os_str().to_string_lossy().to_lowercase()
        == normalized(b).as_os_str().to_string_lossy().to_lowercase()
}""")
    source = once(source, '        assert_eq!((link.args.as_str(), link.folder.as_path()), (ARG, exe.parent().unwrap()));',
                  '        assert_eq!(link.args, ARG);\n        assert!(same(&link.folder, exe.parent().unwrap()));')
    out[path] = source.encode()


def system_tool_safety(out):
    """Resolve the Windows process utility through the system API."""
    path = "launcher/src-tauri/src/native.rs"
    source = original(path)
    source = once(source, "pub(crate) fn end_tree(id: u32) {", """pub(crate) fn system_tool(name: &str) -> Option<PathBuf> {
    if !matches!(name, "taskkill.exe" | "shutdown.exe" | "SystemPropertiesPerformance.exe") { return None; }
    use std::os::windows::ffi::OsStringExt;
    use windows::Win32::System::SystemInformation::GetSystemDirectoryW;
    let mut buf = [0u16; 32768];
    // The output buffer is writable and lives through the call.
    let len = unsafe { GetSystemDirectoryW(Some(&mut buf)) } as usize;
    if len == 0 || len >= buf.len() { return None; }
    let dir = PathBuf::from(std::ffi::OsString::from_wide(&buf[..len]));
    dir.is_absolute().then(|| dir.join(name))
}

pub(crate) fn end_tree(id: u32) {""")
    source = once(source, '    let _ = Command::new("taskkill")',
                  '    let Some(tool) = system_tool("taskkill.exe") else { return };\n    let _ = Command::new(tool)')
    source += """
#[cfg(test)]
mod system_tool_tests {
    #[test]
    fn utilities_are_resolved_from_the_windows_system_directory() {
        for name in ["taskkill.exe", "shutdown.exe", "SystemPropertiesPerformance.exe"] {
            let path = super::system_tool(name).expect("Windows system directory");
            assert!(path.is_absolute());
            assert_eq!(path.file_name().and_then(|n| n.to_str()), Some(name));
            assert!(path.is_file());
        }
        assert!(super::system_tool("other.exe").is_none());
    }
}
"""
    out[path] = source.encode()
    path = "launcher/src-tauri/src/poweroff.rs"
    source = original(path)
    source = once(source,
        r'    let program = std::env::var_os("SystemRoot").map(std::path::PathBuf::from).unwrap_or_else(|| r"C:\Windows".into()).join("System32").join("shutdown.exe");',
        '    let program = crate::native::system_tool("shutdown.exe").ok_or("system_directory")?;')
    out[path] = source.encode()
    path = "launcher/src-tauri/src/tools/notices.rs"
    source = original(path)
    source = once(source,
        '            let windows = std::env::var_os("SystemRoot").map(std::path::PathBuf::from).filter(|p| p.is_absolute()).ok_or("unknown")?;',
        '            let program = crate::native::system_tool(name).ok_or("unknown")?;')
    source = once(source, 'tauri_plugin_opener::open_path(windows.join("System32").join(name), None::<&str>)',
                  'tauri_plugin_opener::open_path(program, None::<&str>)')
    out[path] = source.encode()


def plan():
    head = subprocess.check_output(["git", "-C", str(UP), "rev-parse", "HEAD"], text=True).strip()
    if head != PIN:
        raise ValueError("Unexpected upstream revision " + head)
    out = {}
    ui = "launcher/ui/"
    workspace = render_index(original(ui + "index.html"))
    workspace = once(workspace, "</body>", '<a class="lb-return" href="index.html">← LarpingBeer Home</a>\n</body>')
    out[ui + "workspace.html"] = workspace.encode()
    for source in (ROOT / "launcher").iterdir():
        if source.is_file():
            out[ui + source.name] = source.read_bytes()
    app = original(ui + "app.js")
    app = once(app, "    S.update = next;", "    next.launcher_newer = false;\n    S.update = next;")
    app = once(app, "'GitHub · DKSus17/Suspect'", "'Upstream engine · DKSus17/Suspect'")
    app = once(app, "document.querySelector('.vs-menu')?.focus", "$('music-key')?.focus")
    app = once(app, "classic: 'SUSPECT CLASSIC'", "classic: 'LARPINGBEER CLASSIC'")
    app = once(app, "  await go('play');\n  $('splash').classList.add('gone');",
        "  const section = new URLSearchParams(location.search).get('section');\n"
        "  await go(['graphics','performance','versions','mods','saves','storage','diag','settings'].includes(section) ? section : 'play');\n"
        "  $('splash').classList.add('gone');")
    out[ui + "app.js"] = app.encode()
    for source, target in [("navigation.js", "lb-navigation.js"), ("stage.js", "lb-stage.js"),
                           ("theme.css", "lb-theme.css")]:
        out[ui + target] = (OVERLAY / source).read_bytes()
    libpath = "launcher/src-tauri/src/lib.rs"
    lib = original(libpath)
    for name, args in [("launcher_twin_replace", ""), ("launcher_rename", "app: AppHandle")]:
        lib = disable_command(lib, name, args)
    lib = once(lib, "launcher_rename: program.as_deref().is_some_and(selfupdate::renamable),",
               "launcher_rename: false,")
    lib = once(lib, "launcher_twin: program.as_deref().and_then(|own| selfupdate::twin(own, VERSION, &selfupdate::version_of))\n            .map(|(file, version)| Twin { name: file.file_name().unwrap_or_default().to_string_lossy().into_owned(), version }),",
               "launcher_twin: None,")
    out[libpath] = lib.encode()
    update_path = "launcher/src-tauri/src/update.rs"
    update = original(update_path)
    update = update.replace("https://github.com/DKSus17/Suspect/releases/", "https://github.com/mtpcmt-26/LarpingBeer/releases/")
    update = once(update, 'pub const PROJECT: &str = "victory-suspect";', 'pub const PROJECT: &str = "larpingbeer";')
    update = once(update, '(file == format!("Suspect-Classic-{version}.zip") || file == format!("VIctory-Suspect-Engine-{version}.zip"))',
                  '(file == format!("LarpingBeer-Classic-{version}.zip") || file == format!("Suspect-Classic-{version}.zip") || file == format!("VIctory-Suspect-Engine-{version}.zip"))')
    update = once(update, 'home::LAUNCHER_NAMES.contains(&file) && r.runtime.is_none()',
                  '(home::LAUNCHER_NAMES.contains(&file) || file == "LarpingBeer-Launcher.exe") && r.runtime.is_none()')
    out[update_path] = update.encode()
    out["launcher/src-tauri/update-keys.txt"] = (ROOT / "distribution/update-keys.txt").read_bytes()
    out["launcher/src-tauri/engine-release.json"] = b"{}"
    out["launcher/src-tauri/native-release.json"] = b"{}"
    preview_path = "launcher/ui-preview/pages.test.mjs"
    preview = original(preview_path)
    preview = once(preview, "same.words.v_news_both[0]", "same.words.v_news_engine[0]")
    preview = once(preview, "const NAMES = ['SUSPECT NATIVE', 'SUSPECT CLASSIC'];",
                   "const NAMES = ['SUSPECT NATIVE', 'LARPINGBEER CLASSIC'];")
    preview = once(preview,
        "    const text = (key) => w.words[key][0].replaceAll('{0}', `SUSPECT ${there}`).replaceAll('{1}', `SUSPECT ${here}`);",
        "    const label = (kind) => kind === 'CLASSIC' ? 'LARPINGBEER CLASSIC' : 'SUSPECT NATIVE';\n"
        "    const text = (key) => w.words[key][0].replaceAll('{0}', label(there)).replaceAll('{1}', label(here));")
    preview = once(preview, "w.main.textContent.includes(`SUSPECT ${here}`)",
                   "w.main.textContent.includes(label(here))")
    out[preview_path] = preview.encode()
    acl_path = "launcher/src-tauri/src/uiacl.rs"
    out[acl_path] = extend_uiacl(original(acl_path)).encode()
    startup_path = "launcher/src-tauri/src/startup.rs"
    startup = original(startup_path)
    startup = substitute(startup, r"^fn show_logo\(app: &AppHandle\) -> bool \{.*?^\}",
                         "fn show_logo(_: &AppHandle) -> bool { false }")
    out[startup_path] = startup.encode()
    homepath = "launcher/src-tauri/src/home.rs"
    home = once(original(homepath), 'pub const FOLDER: &str = "Suspect";',
                'pub const FOLDER: &str = "LarpingBeer";')
    home = once(home, 'pub const FOLDER_BEFORE: &str = "VIctorySuspect";',
                'pub const FOLDER_BEFORE: &str = "LarpingBeer-legacy";')
    out[homepath] = home.encode()
    placepath = "launcher/src-tauri/src/home/place.rs"
    place = once(original(placepath), 'const ENV: &str = "SUSPECT_HOME";',
                 'const ENV: &str = "LARPINGBEER_HOME";')
    place = once(place, 'const ENV_BEFORE: &str = "VICTORY_SUSPECT_HOME";',
                 'const ENV_BEFORE: &str = "LARPINGBEER_LEGACY_HOME";')
    out[placepath] = place.encode()
    confpath = "launcher/src-tauri/tauri.conf.json"
    conf = json.loads(original(confpath))
    conf["productName"] = "LarpingBeer"
    conf["identifier"] = "com.larpingbeer.launcher"
    conf["app"]["windows"][0]["title"] = "LarpingBeer"
    conf["app"]["windows"][0]["backgroundColor"] = "#111210"
    out[confpath] = (json.dumps(conf, ensure_ascii=False, indent=2) + "\n").encode()
    out["launcher/src-tauri/build.rs"] = BUILD_RS.encode()
    icon = (ROOT / "branding" / "larpingbeer.ico").read_bytes()
    if not icon.startswith(bytes([0, 0, 1, 0])):
        raise ValueError("Invalid ICO")
    out["launcher/src-tauri/larpingbeer.ico"] = icon
    shared = "engine/crates/suspect-ui/src/theme.rs"
    gpu = "engine/crates/suspect-gpu/src/overlay/suspect/theme.rs"
    out[shared] = shared_theme(original(shared)).encode()
    out[gpu] = gpu_theme(original(gpu)).encode()
    logo = "engine/crates/suspect-ingame-ui/src/logo.rs"
    out[logo] = ingame_brand(original(logo)).encode()
    paint = "engine/crates/suspect-ingame-ui/src/paint.rs"
    out[paint] = ingame_labels(original(paint)).encode()
    thin_lists = "engine/crates/suspect-gpu/src/list/thin.rs"
    out[thin_lists] = adaptive_deferred_lists(original(thin_lists)).encode()
    perf_flags = "engine/crates/suspect-gpu/src/perf_flags.rs"
    out[perf_flags] = enable_copy_batch_and_budget_guards(original(perf_flags)).encode()
    flight = "engine/crates/suspect-core/src/flight.rs"
    out[flight] = flight_timing(original(flight)).encode()
    build_script = "scripts/build-engine.ps1"
    build = build_engine_script(original(build_script))
    out[build_script] = build.encode()
    game_metadata(out)
    game_inspection(out)
    archive_safety(out)
    system_tool_safety(out)
    regression_compatibility(out)
    remaining_archive_reads(out)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate inputs without writing")
    args = parser.parse_args()
    changes = plan()
    if not args.check:
        for path, data in changes.items():
            dest = UP / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
    print(("Validated" if args.check else "Prepared") + " " + str(len(changes)) + " files")


if __name__ == "__main__":
    main()

