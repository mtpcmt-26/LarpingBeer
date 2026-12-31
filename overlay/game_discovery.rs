// SPDX-License-Identifier: MIT
//! Bounded, read-only inspection of a user-selected game folder.
use serde::Serialize;
use std::path::{Path, PathBuf};
use std::io::Read;
use std::sync::OnceLock;

const MAX_CHILDREN: usize = 256;

#[derive(Debug, Serialize)]
pub struct Inspection {
    pub path: String,
    pub version: Option<String>,
    pub expected_version: String,
    pub warnings: Vec<String>,
}

fn version_label(v: [u16; 4]) -> String {
    format!("{}.{}.{}.{}", v[0], v[1], v[2], v[3])
}

fn is_candidate(dir: &Path) -> bool {
    dir.is_absolute() && dir.join(crate::home::GAME_EXE).is_file()
}

/// Accept the selected folder or one direct child. Ambiguous and oversized
/// directories require a more specific selection.
fn locate(selected: &Path) -> Result<PathBuf, String> {
    if !selected.is_absolute() {
        return Err("Select an absolute game folder.".into());
    }
    if is_candidate(selected) {
        return Ok(selected.to_path_buf());
    }
    let entries = std::fs::read_dir(selected).map_err(|e| format!("Cannot read the selected folder: {e}"))?;
    let mut found = None;
    for (index, entry) in entries.enumerate() {
        if index >= MAX_CHILDREN {
            return Err("This folder has too many entries. Select the exact game folder.".into());
        }
        let entry = entry.map_err(|e| format!("Cannot inspect the selected folder: {e}"))?;
        let kind = entry.file_type().map_err(|e| format!("Cannot inspect a folder entry: {e}"))?;
        if !kind.is_dir() || kind.is_symlink() {
            continue;
        }
        let path = entry.path();
        if is_candidate(&path) {
            if found.is_some() {
                return Err("Multiple game folders were found. Select the exact one.".into());
            }
            found = Some(path);
        }
    }
    found.ok_or_else(|| "The selected folder does not contain the supported game executable.".into())
}

pub fn inspect(selected: &Path) -> Result<Inspection, String> {
    let dir = locate(selected)?;
    let expected = crate::game_manifest::EXPECTED_VERSION;
    let version = crate::game_manifest::read_version(&dir);
    let mut warnings = Vec::new();
    if !crate::game_manifest::executable_is_x64(&dir) {
        warnings.push("The executable could not be verified as Windows x64.".into());
    }
    match version {
        Some(v) if v != expected => warnings.push(format!(
            "The manifest reports {}. Classic targets {}.", version_label(v), version_label(expected)
        )),
        None => warnings.push("The game manifest version could not be verified.".into()),
        _ => {}
    }
    let missing: Vec<&str> = crate::checks::GAME_FILES.into_iter()
        .filter(|name| !dir.join(name).is_file()).collect();
    if !missing.is_empty() {
        warnings.push(format!("Required files were not found: {}.", missing.join(", ")));
    }
    Ok(Inspection {
        path: dir.display().to_string(),
        version: version.map(version_label),
        expected_version: version_label(expected),
        warnings,
    })
}

/// Read a small metadata file without allowing an unbounded allocation.
fn small_file(path: &Path) -> Option<String> {
    let mut text = String::new();
    std::fs::File::open(path).ok()?.take(1_048_577).read_to_string(&mut text).ok()?;
    (text.len() <= 1_048_576).then_some(text)
}

fn steam_paths(text: &str) -> Vec<PathBuf> {
    text.lines().filter_map(|line| {
        let mut quoted = line.split('"');
        quoted.next()?;
        if quoted.next()? != "path" { return None; }
        let value = quoted.next()?.replace("\\\\", "\\");
        let path = PathBuf::from(value);
        path.is_absolute().then_some(path)
    }).collect()
}

/// Probe known launcher locations and Epic manifests. Never scans game contents.
/// Results are cached for the process lifetime: installed game locations do not
/// change while the launcher is running, so repeated find_game() calls avoid
/// re-reading the Steam VDF and Epic manifests.
static CANDIDATES_CACHE: OnceLock<Vec<PathBuf>> = OnceLock::new();

fn candidates() -> Vec<PathBuf> {
    CANDIDATES_CACHE.get_or_init(|| {
        let mut roots = Vec::new();
        if let Some(pf) = std::env::var_os("ProgramFiles(x86)") {
            let steam = PathBuf::from(pf).join("Steam");
            roots.push(steam.clone());
            if let Some(text) = small_file(&steam.join("steamapps/libraryfolders.vdf")) {
                roots.extend(steam_paths(&text));
            }
        }
        let mut paths = Vec::new();
        for root in roots {
            for name in ["Grand Theft Auto VI", "GTA VI", "GTA 6"] {
                paths.push(root.join("steamapps/common").join(name));
            }
        }
        if let Some(data) = std::env::var_os("ProgramData") {
            let manifests = PathBuf::from(data).join("Epic/EpicGamesLauncher/Data/Manifests");
            if let Ok(entries) = std::fs::read_dir(manifests) {
                for entry in entries.flatten().take(2048) {
                    let path = entry.path();
                    if path.extension().and_then(|s| s.to_str()) != Some("item") { continue; }
                    let Some(text) = small_file(&path) else { continue; }
                    let Ok(json) = serde_json::from_str::<serde_json::Value>(&text) else { continue; }
                    if let Some(location) = json.get("InstallLocation").and_then(|v| v.as_str()) {
                        let path = PathBuf::from(location);
                        if path.is_absolute() { paths.push(path); }
                    }
                }
            }
        }
        paths
    }).clone()
}

#[tauri::command]
pub async fn find_game() -> Result<Vec<Inspection>, String> {
    crate::off(|| {
        let mut seen = std::collections::HashSet::new();
        Ok(candidates().into_iter().filter_map(|p| {
            if !is_candidate(&p) { return None; }
            let canonical = p.canonicalize().ok()?;
            if !seen.insert(canonical.clone()) { return None; }
            inspect(&p).ok()
        }).collect())
    }).await
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::home::scratch::Scratch;
    use std::fs;

    fn make_game(dir: &Path) {
        fs::create_dir_all(dir).unwrap();
        let mut pe = vec![0u8; 154];
        pe[..2].copy_from_slice(b"MZ");
        pe[60..64].copy_from_slice(&128u32.to_le_bytes());
        pe[128..132].copy_from_slice(b"PE\0\0");
        pe[132..134].copy_from_slice(&0x8664u16.to_le_bytes());
        pe[150..152].copy_from_slice(&2u16.to_le_bytes());
        pe[152..154].copy_from_slice(&0x20bu16.to_le_bytes());
        fs::write(dir.join(crate::home::GAME_EXE), pe).unwrap();
        fs::write(dir.join("MicrosoftGame.Config"), r#"<Game><Identity Version="1.0.2.1"/></Game>"#).unwrap();
    }

    #[test]
    fn inspects_exact_or_direct_child_without_writing() {
        let scratch = Scratch::new("lb-inspection-child");
        let root = &scratch.0.root;
        let game = root.join("game");
        make_game(&game);
        let before = fs::read(game.join(crate::home::GAME_EXE)).unwrap();
        for selection in [root.as_path(), game.as_path()] {
            let result = inspect(selection).unwrap();
            assert_eq!(result.path, game.display().to_string());
            assert_eq!(result.version.as_deref(), Some("1.0.2.1"));
            assert!(!result.warnings.iter().any(|w| w.contains("Windows x64")));
            assert!(result.warnings.iter().any(|w| w.contains("Required files")));
        }
        assert_eq!(before, fs::read(game.join(crate::home::GAME_EXE)).unwrap());
    }

    #[test]
    fn rejects_ambiguous_and_relative_selections() {
        let scratch = Scratch::new("lb-inspection-ambiguous");
        let root = &scratch.0.root;
        assert!(inspect(root).is_err());
        assert!(inspect(Path::new("relative")).is_err());
        make_game(&root.join("one"));
        make_game(&root.join("two"));
        assert!(inspect(root).unwrap_err().contains("Multiple"));
    }

    #[test]
    fn reports_unverifiable_metadata() {
        let scratch = Scratch::new("lb-inspection-invalid");
        let root = &scratch.0.root;
        fs::write(root.join(crate::home::GAME_EXE), b"invalid").unwrap();
        let result = inspect(root).unwrap();
        assert!(result.version.is_none());
        assert!(result.warnings.iter().any(|w| w.contains("Windows x64")));
        assert!(result.warnings.iter().any(|w| w.contains("manifest version")));
    }
}
