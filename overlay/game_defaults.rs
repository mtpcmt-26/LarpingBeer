// SPDX-License-Identifier: MIT
//! First-run Classic settings for a 1440p, 120-rendered-FPS goal.
//! This is a starting point, not a measured performance guarantee.
use crate::{home::Home, settings::{self, Change}};
use suspect_settings_core::toml::UnifiedDoc;

// Uncapped output permits more than 120 FPS. Frame generation is off so
// reported FPS represents rendered frames.
const DEFAULTS: &[(&str, &str)] = &[
    ("display.resolution", "2560x1440"),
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

pub fn apply(home: &Home, doc: &mut UnifiedDoc) -> Result<(), String> {
    let changes: Vec<Change> = DEFAULTS.iter().map(|(id, value)| Change {
        id: (*id).into(), value: Some((*value).into()),
    }).collect();
    settings::change_in(home, doc, &changes)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn first_run_settings_are_valid_and_round_trip() {
        let home = Home { root: std::path::PathBuf::new() };
        let mut doc = UnifiedDoc::new();
        apply(&home, &mut doc).unwrap();
        for &(id, value) in DEFAULTS {
            let def = settings::find(id).expect(id);
            assert_eq!(def.read(&doc), value, "{id}");
        }
    }
}
