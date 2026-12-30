// SPDX-License-Identifier: MIT
//! Extract untrusted ZIPs into a new or empty staging directory.
use std::{collections::BTreeMap, fs, io::{self, Read, Write}, path::Path};

fn ordinary(meta: &fs::Metadata) -> bool {
    #[cfg(windows)]
    {
        use std::os::windows::fs::MetadataExt;
        if meta.file_attributes() & 0x400 != 0 { return false; }
    }
    !meta.file_type().is_symlink()
}

fn valid_component(s: &str) -> bool {
    if s.is_empty() || s == "." || s == ".." || (s.ends_with('.') || s.ends_with(' '))
        || s.chars().any(|c| c.is_control() || "<>:\"\\|?*".contains(c)) {
        return false;
    }
    let stem = s.split('.').next().unwrap_or("").trim_end_matches(' ').to_ascii_uppercase();
    !matches!(stem.as_str(), "CON" | "PRN" | "AUX" | "NUL" | "CONIN$" | "CONOUT$")
        && !["COM", "LPT"].iter().any(|prefix| {
            stem.strip_prefix(*prefix).is_some_and(|n|
                matches!(n, "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9" | "¹" | "²" | "³"))
        })
}

// Record implicit directories as well as explicit entries. Windows treats
// names differing only by case as the same path on typical filesystems.
#[derive(Default)]
struct Names(BTreeMap<String, (String, bool, bool)>);

impl Names {
    fn add(&mut self, name: &str, directory: bool) -> Result<(), String> {
        let name = if directory { name.strip_suffix('/').unwrap_or(name) } else { name };
        if name.len() > 1024 { return Err("archive name too long".into()); }
        let parts: Vec<_> = name.split('/').collect();
        if parts.len() > 64 || !parts.iter().all(|p| valid_component(p)) {
            return Err("unsafe archive name".into());
        }
        let mut path = String::new();
        for (i, part) in parts.iter().enumerate() {
            if i != 0 { path.push('/'); }
            path.push_str(part);
            let explicit = i + 1 == parts.len();
            let dir = !explicit || directory;
            let key = path.to_lowercase();
            if let Some((spelling, was_dir, was_explicit)) = self.0.get_mut(&key) {
                if *spelling != path || *was_dir != dir || (explicit && *was_explicit) {
                    return Err("duplicate or conflicting archive name".into());
                }
                if explicit { *was_explicit = true; }
            } else {
                self.0.insert(key, (path.clone(), dir, explicit));
            }
        }
        Ok(())
    }
}

fn validate(zip: &mut zip::ZipArchive<fs::File>, max_files: usize, max_bytes: u64) -> Result<(), String> {
    if zip.len() > max_files { return Err("archive has too many entries".into()); }
    let mut names = Names::default();
    let mut total = 0u64;
    // Validate the entire directory before creating any output.
    for i in 0..zip.len() {
        let f = zip.by_index(i).map_err(|e| e.to_string())?;
        if f.is_symlink() || f.enclosed_name().is_none() {
            return Err("unsafe archive entry".into());
        }
        names.add(f.name(), f.is_dir())?;
        if f.is_dir() && f.size() != 0 { return Err("invalid directory size".into()); }
        total = total.checked_add(f.size()).filter(|n| *n <= max_bytes)
            .ok_or("archive is too large")?;
    }
    Ok(())
}

pub(crate) fn validate_file(file: &Path, max_files: usize, max_bytes: u64) -> Result<(), String> {
    let input = fs::File::open(file).map_err(|e| e.to_string())?;
    let mut zip = zip::ZipArchive::new(input).map_err(|e| e.to_string())?;
    validate(&mut zip, max_files, max_bytes)
}

pub(crate) fn ordinary_tree(root: &Path) -> bool {
    fn walk(root: &Path, depth: usize, left: &mut usize) -> bool {
        if depth > 64 || !fs::symlink_metadata(root).is_ok_and(|m| ordinary(&m) && m.is_dir()) { return false; }
        let Ok(entries) = fs::read_dir(root) else { return false };
        for entry in entries {
            let Ok(entry) = entry else { return false };
            if *left == 0 { return false; }
            *left -= 1;
            let Ok(meta) = fs::symlink_metadata(entry.path()) else { return false };
            if !ordinary(&meta) || (!meta.is_file() && !meta.is_dir()) { return false; }
            if meta.is_dir() && !walk(&entry.path(), depth + 1, left) { return false; }
        }
        true
    }
    walk(root, 0, &mut 20_000)
}

pub(crate) fn extract(file: &Path, to: &Path, max_files: usize, max_bytes: u64) -> Result<(), String> {
    let input = fs::File::open(file).map_err(|e| e.to_string())?;
    let mut zip = zip::ZipArchive::new(input).map_err(|e| e.to_string())?;
    validate(&mut zip, max_files, max_bytes)?;
    fs::create_dir_all(to).map_err(|e| e.to_string())?;
    let meta = fs::symlink_metadata(to).map_err(|e| e.to_string())?;
    if !ordinary(&meta) || !meta.is_dir() || fs::read_dir(to).map_err(|e| e.to_string())?.next().is_some() {
        return Err("archive staging folder must be an empty ordinary directory".into());
    }
    for i in 0..zip.len() {
        let mut f = zip.by_index(i).map_err(|e| e.to_string())?;
        let target = to.join(f.name().trim_end_matches('/'));
        if f.is_dir() {
            fs::create_dir_all(&target).map_err(|e| e.to_string())?;
            continue;
        }
        fs::create_dir_all(target.parent().ok_or("invalid archive path")?).map_err(|e| e.to_string())?;
        let mut out = fs::OpenOptions::new().write(true).create_new(true).open(&target)
            .map_err(|e| e.to_string())?;
        let expected = f.size();
        let written = io::copy(&mut (&mut f).take(expected.saturating_add(1)), &mut out)
            .map_err(|e| e.to_string())?;
        if written != expected { return Err("archive entry size mismatch".into()); }
        out.flush().map_err(|e| e.to_string())?;
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::home::scratch::Scratch;

    #[test]
    fn rejects_windows_and_unix_path_attacks() {
        for name in ["", "../escape", "/absolute", "C:/file", "C:file", "a\\b",
            "a//b", "a/./b", "a/../b", "a:stream", "NUL.txt", "COM¹.log",
            "conin$", "a./b", "a /b", "x\u{0001}y"] {
            assert!(Names::default().add(name, false).is_err(), "{name:?}");
        }
    }

    #[test]
    fn rejects_duplicate_and_conflicting_paths() {
        let mut names = Names::default();
        names.add("saves/slot/data", false).unwrap();
        names.add("saves/", true).unwrap();
        assert!(names.add("saves/", true).is_err());
        assert!(names.add("SAVES/other", false).is_err());
        assert!(names.add("saves/slot", false).is_err());
        assert!(names.add("saves/slot/data", false).is_err());
        assert!(names.add("saves/slot/data/child", false).is_err());
    }

    fn archive(path: &Path, name: &str, bytes: &[u8]) {
        let mut zip = zip::ZipWriter::new(fs::File::create(path).unwrap());
        zip.start_file(name, zip::write::SimpleFileOptions::default()).unwrap();
        zip.write_all(bytes).unwrap();
        zip.finish().unwrap();
    }

    #[test]
    fn validates_before_writing_and_limits_size() {
        let scratch = Scratch::new("lb-archive-guard");
        let root = &scratch.0.root;
        let zip = root.join("input.zip");
        let stage = root.join("stage");
        archive(&zip, "xx/outside", b"bad");
        // Rewrite both ZIP headers without depending on the writer accepting traversal.
        let mut bytes = fs::read(&zip).unwrap();
        for i in 0..bytes.len().saturating_sub(2) {
            if &bytes[i..i + 3] == b"xx/" { bytes[i..i + 3].copy_from_slice(b"../"); }
        }
        fs::write(&zip, bytes).unwrap();
        assert!(extract(&zip, &stage, 10, 100).is_err());
        assert!(!stage.exists());
        assert!(!root.join("outside").exists());
        archive(&zip, "saves/slot", b"hello");
        assert!(extract(&zip, &stage, 10, 4).is_err());
        assert!(!stage.exists());
        extract(&zip, &stage, 10, 5).unwrap();
        assert_eq!(fs::read(stage.join("saves/slot")).unwrap(), b"hello");
        assert!(extract(&zip, &stage, 10, 5).is_err());
    }

    #[cfg(unix)]
    #[test]
    fn rejects_link_as_staging_root() {
        use std::os::unix::fs::symlink;
        let scratch = Scratch::new("lb-archive-link");
        let root = &scratch.0.root;
        let zip = root.join("input.zip");
        archive(&zip, "file", b"data");
        fs::create_dir(root.join("other")).unwrap();
        symlink(root.join("other"), root.join("stage")).unwrap();
        assert!(extract(&zip, &root.join("stage"), 10, 100).is_err());
        assert!(!root.join("other/file").exists());
    }
}
