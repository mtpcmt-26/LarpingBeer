// SPDX-License-Identifier: MIT
//! First-run Classic settings for a 120-rendered-FPS goal.
//! This is a starting point, not a measured performance guarantee.
use crate::{home::Home, settings::{self, Change}};
use suspect_settings_core::toml::UnifiedDoc;

// Uncapped output permits more than 120 FPS. Frame generation is off so
// reported FPS represents rendered frames. Resolution is selected from the
// primary display's current pixel dimensions at first-run time.
const DEFAULTS: &[(&str, &str)] = &[
    ("display.frame_rate", "0"),
    ("display.vsync", "off"),
    ("graphics.upscaler", "dlss"),
    ("graphics.upscaler_mode", "balanced"),
    ("graphics.fg_multiplier", "off"),
    ("graphics.ray_reconstruction", "off"),
    ("graphics.rr_raw", "off"),
    ("graphics.dlss_nr", "off"),
    ("graphics.rt_ultra", "off"),
    ("graphics.latency_mode", "reflex"),
    ("suspect.ray_tracing", "off"),
    ("suspect.host_ray_tracing", "off"),
    ("suspect.fps_mode", "on"),
    ("suspect.draw_scale", "80%"),
];

/// Pick the largest supported 16:9 output that fits inside the current
/// desktop mode. Unknown or unusually small modes fall back conservatively.
pub fn resolution_for(width: u32, height: u32) -> &'static str {
    const SIZES: &[(u32, u32, &str)] = &[
        (3840, 2160, "3840x2160"),
        (2560, 1440, "2560x1440"),
        (1920, 1080, "1920x1080"),
        (1664, 936, "1664x936"),
        (1280, 720, "1280x720"),
    ];
    SIZES.iter()
        .find(|(w, h, _)| width >= *w && height >= *h)
        .map(|(_, _, text)| *text)
        .unwrap_or("1280x720")
}

pub fn apply(home: &Home, doc: &mut UnifiedDoc) -> Result<(), String> {
    let pc = crate::pc(false);
    let mut changes: Vec<Change> = DEFAULTS.iter().map(|(id, value)| Change {
        id: (*id).into(), value: Some((*value).into()),
    }).collect();
    changes.push(Change {
        id: "display.resolution".into(),
        value: Some(resolution_for(pc.width, pc.height).into()),
    });
    settings::change_in(home, doc, &changes)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn resolution_never_exceeds_the_detected_desktop_mode() {
        for (width, height, expected) in [
            (1280, 720, "1280x720"),
            (1600, 900, "1280x720"),
            (1920, 1080, "1920x1080"),
            (2560, 1440, "2560x1440"),
            (3840, 2160, "3840x2160"),
            (5120, 2880, "3840x2160"),
            (3440, 1440, "2560x1440"),
            (2560, 1080, "1920x1080"),
            (0, 0, "1280x720"),
        ] {
            let selected = resolution_for(width, height);
            assert_eq!(selected, expected, "{width}x{height}");
            let (selected_width, selected_height) = selected.split_once('x').unwrap();
            assert!(selected_width.parse::<u32>().unwrap() <= width || width == 0);
            assert!(selected_height.parse::<u32>().unwrap() <= height || height == 0);
        }
    }

    #[test]
    fn first_run_settings_are_valid_and_round_trip() {
        let home = Home { root: std::path::PathBuf::new() };
        let mut doc = UnifiedDoc::new();
        apply(&home, &mut doc).unwrap();
        for &(id, value) in DEFAULTS {
            let def = settings::find(id).expect(id);
            assert_eq!(def.read(&doc), value, "{id}");
        }
        let def = settings::find("display.resolution").unwrap();
        assert_eq!(def.read(&doc), resolution_for(crate::pc(false).width, crate::pc(false).height));
    }
}
