// SPDX-License-Identifier: MIT
//! Extract untrusted ZIPs into a new or empty staging directory.
use std::{
    collections::BTreeMap,
    fs,
    io::{self, Read, Seek, SeekFrom, Write},
    path::Path,
};

fn ordinary(meta: &fs::Metadata) -> bool {
    #[cfg(windows)]
    {
        use std::os::windows::fs::MetadataExt;
        if meta.file_attributes() & 0x400 != 0 {
            return false;
        }
    }
    !meta.file_type().is_symlink()
}

fn valid_component(s: &str) -> bool {
    if s.is_empty()
        || s == "."
        || s == ".."
        || (s.ends_with('.') || s.ends_with(' '))
        || s.chars().any(|c| {
            c.is_control()
                || "<>:\"\\|?*".contains(c)
                || matches!(c, '\u{202a}'..='\u{202e}' | '\u{2066}'..='\u{2069}')
        })
    {
        return false;
    }
    let stem = s
        .split('.')
        .next()
        .unwrap_or("")
        .trim_end_matches(' ')
        .to_ascii_uppercase();
    if stem.rsplit_once('~').is_some_and(|(prefix, suffix)| {
        !prefix.is_empty()
            && prefix.len() + suffix.len() < 8
            && !suffix.is_empty()
            && suffix.bytes().all(|b| b.is_ascii_digit())
    }) {
        return false;
    }
    !matches!(
        stem.as_str(),
        "CON" | "PRN" | "AUX" | "NUL" | "CONIN$" | "CONOUT$"
    ) && !["COM", "LPT"].iter().any(|prefix| {
        stem.strip_prefix(*prefix).is_some_and(|n| {
            matches!(
                n,
                "0" | "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9" | "¹" | "²" | "³"
            )
        })
    })
}

// Record implicit directories as well as explicit entries. Windows treats
// names differing only by case as the same path on typical filesystems.
#[derive(Default)]
struct Names(BTreeMap<String, (String, bool, bool)>);

impl Names {
    fn add(&mut self, name: &str, directory: bool) -> Result<(), String> {
        let name = if directory {
            name.strip_suffix('/').unwrap_or(name)
        } else {
            name
        };
        if name.len() > 1024 {
            return Err("archive name too long".into());
        }
        let parts: Vec<_> = name.split('/').collect();
        if parts.len() > 64 || !parts.iter().all(|p| valid_component(p)) {
            return Err("unsafe archive name".into());
        }
        let mut path = String::new();
        for (i, part) in parts.iter().enumerate() {
            if i != 0 {
                path.push('/');
            }
            path.push_str(part);
            let explicit = i + 1 == parts.len();
            let dir = !explicit || directory;
            let key = path.to_lowercase();
            if let Some((spelling, was_dir, was_explicit)) = self.0.get_mut(&key) {
                if *spelling != path || *was_dir != dir || (explicit && *was_explicit) {
                    return Err("duplicate or conflicting archive name".into());
                }
                if explicit {
                    *was_explicit = true;
                }
            } else {
                self.0.insert(key, (path.clone(), dir, explicit));
            }
        }
        Ok(())
    }
}

// Bound metadata before ZipArchive allocates its entry table. These packages
// use classic, single-disk ZIPs. ZIP64 is deliberately rejected.
fn directory_count<R: Read + Seek>(file: &mut R, max_files: usize) -> Result<usize, String> {
    let len = file.seek(SeekFrom::End(0)).map_err(|e| e.to_string())?;
    let tail_len = len.min(65_557) as usize;
    if tail_len < 22 {
        return Err("invalid ZIP directory".into());
    }
    file.seek(SeekFrom::End(-(tail_len as i64)))
        .map_err(|e| e.to_string())?;
    let mut tail = vec![0; tail_len];
    file.read_exact(&mut tail).map_err(|e| e.to_string())?;
    let pos = tail
        .windows(4)
        .rposition(|w| w == b"PK\x05\x06")
        .ok_or("missing ZIP directory")?;
    if pos + 22 > tail.len() {
        return Err("invalid ZIP directory".into());
    }
    let word = |at: usize| u16::from_le_bytes([tail[at], tail[at + 1]]);
    let dword = |at: usize| u32::from_le_bytes(tail[at..at + 4].try_into().unwrap());
    let count = usize::from(word(pos + 10));
    if count > max_files {
        return Err("archive has too many entries".into());
    }
    let size = u64::from(dword(pos + 12));
    let offset = u64::from(dword(pos + 16));
    let end = len - tail_len as u64 + pos as u64;
    if word(pos + 4) != 0
        || word(pos + 6) != 0
        || word(pos + 8) != word(pos + 10)
        || count == 0xffff
        || size == u64::from(u32::MAX)
        || offset == u64::from(u32::MAX)
        || size > 64 << 20
        || offset.checked_add(size) != Some(end)
        || pos + 22 + usize::from(word(pos + 20)) != tail.len()
    {
        return Err("unsupported or oversized ZIP directory".into());
    }
    if end >= 20 {
        file.seek(SeekFrom::Start(end - 20))
            .map_err(|e| e.to_string())?;
        let mut locator = [0u8; 4];
        file.read_exact(&mut locator).map_err(|e| e.to_string())?;
        if &locator == b"PK\x06\x07" {
            return Err("ZIP64 is unsupported".into());
        }
    }
    file.seek(SeekFrom::Start(offset))
        .map_err(|e| e.to_string())?;
    let mut at = offset;
    for _ in 0..count {
        if at.checked_add(46).is_none_or(|n| n > end) {
            return Err("invalid ZIP directory".into());
        }
        let mut header = [0u8; 46];
        file.read_exact(&mut header).map_err(|e| e.to_string())?;
        if &header[..4] != b"PK\x01\x02" || header[34..36] != [0, 0] {
            return Err("invalid ZIP directory".into());
        }
        let n = |i: usize| u64::from(u16::from_le_bytes([header[i], header[i + 1]]));
        at = at
            .checked_add(46 + n(28) + n(30) + n(32))
            .filter(|n| *n <= end)
            .ok_or("invalid ZIP directory")?;
        file.seek(SeekFrom::Start(at)).map_err(|e| e.to_string())?;
    }
    if at != end {
        return Err("invalid ZIP directory".into());
    }
    file.seek(SeekFrom::Start(0)).map_err(|e| e.to_string())?;
    Ok(count)
}

pub(crate) fn open(file: &Path, max_files: usize) -> Result<zip::ZipArchive<fs::File>, String> {
    let mut options = fs::OpenOptions::new();
    options.read(true);
    #[cfg(windows)]
    {
        use std::os::windows::fs::OpenOptionsExt;
        options.share_mode(1);
    }
    let input = options.open(file).map_err(|e| e.to_string())?;
    open_reader(input, max_files)
}

pub(crate) fn open_reader<R: Read + Seek>(
    mut input: R,
    max_files: usize,
) -> Result<zip::ZipArchive<R>, String> {
    let count = directory_count(&mut input, max_files)?;
    let zip = zip::ZipArchive::new(input).map_err(|e| e.to_string())?;
    // zip 2 indexes by name and collapses exact duplicates.
    if zip.len() != count {
        return Err("duplicate ZIP entries".into());
    }
    Ok(zip)
}

fn validate(
    zip: &mut zip::ZipArchive<fs::File>,
    max_files: usize,
    max_bytes: u64,
) -> Result<(), String> {
    if zip.len() > max_files {
        return Err("archive has too many entries".into());
    }
    let mut names = Names::default();
    let mut total = 0u64;
    // Validate the entire directory before creating any output.
    for i in 0..zip.len() {
        let f = zip.by_index(i).map_err(|e| e.to_string())?;
        if f.is_symlink() || f.enclosed_name().is_none() {
            return Err("unsafe archive entry".into());
        }
        names.add(f.name(), f.is_dir())?;
        if f.is_dir() && f.size() != 0 {
            return Err("invalid directory size".into());
        }
        total = total
            .checked_add(f.size())
            .filter(|n| *n <= max_bytes)
            .ok_or("archive is too large")?;
    }
    Ok(())
}

/// Resolve existing ancestors before creating a staging path. Reject overlap
/// before callers remove a previous staging directory.
pub(crate) fn separate_paths(from: &Path, to: &Path) -> Result<(), String> {
    if to
        .components()
        .any(|c| matches!(c, std::path::Component::ParentDir))
    {
        return Err("parent components are not allowed in staging paths".into());
    }
    let source_meta = fs::symlink_metadata(from).map_err(|e| e.to_string())?;
    if !ordinary(&source_meta) || !source_meta.is_dir() {
        return Err("unsafe source directory".into());
    }
    let source = fs::canonicalize(from).map_err(|e| e.to_string())?;
    let absolute = std::path::absolute(to).map_err(|e| e.to_string())?;
    let mut existing = absolute.as_path();
    let mut missing = Vec::new();
    loop {
        match fs::symlink_metadata(existing) {
            Ok(_) => break,
            Err(e) if e.kind() == io::ErrorKind::NotFound => {
                missing.push(
                    existing
                        .file_name()
                        .ok_or("invalid staging path")?
                        .to_os_string(),
                );
                existing = existing.parent().ok_or("invalid staging path")?;
            }
            Err(e) => return Err(e.to_string()),
        }
    }
    let mut target = fs::canonicalize(existing).map_err(|e| e.to_string())?;
    for part in missing.iter().rev() {
        target.push(part);
    }
    #[cfg(windows)]
    let (source, target) = (
        std::path::PathBuf::from(source.to_string_lossy().to_lowercase()),
        std::path::PathBuf::from(target.to_string_lossy().to_lowercase()),
    );
    if source.starts_with(&target) || target.starts_with(&source) {
        return Err("source and staging directories overlap".into());
    }
    Ok(())
}

/// Copy an ordinary directory into a new staging directory without overwriting
/// existing files. The caller owns cleanup of a failed staging operation.
pub(crate) fn copy_tree(from: &Path, to: &Path) -> Result<(), String> {
    fn copy(from: &Path, to: &Path, depth: usize, left: &mut usize) -> Result<(), String> {
        if depth > 64 {
            return Err("directory nesting exceeds limit".into());
        }
        let meta = fs::symlink_metadata(from).map_err(|e| e.to_string())?;
        if !ordinary(&meta) || !meta.is_dir() {
            return Err("unsafe source directory".into());
        }
        if depth != 0 {
            fs::create_dir(to).map_err(|e| e.to_string())?;
        }
        for entry in fs::read_dir(from).map_err(|e| e.to_string())? {
            let entry = entry.map_err(|e| e.to_string())?;
            if *left == 0 {
                return Err("too many files".into());
            }
            *left -= 1;
            let meta = fs::symlink_metadata(entry.path()).map_err(|e| e.to_string())?;
            if !ordinary(&meta) {
                return Err("link or reparse point in source".into());
            }
            let target = to.join(entry.file_name());
            if meta.is_dir() {
                copy(&entry.path(), &target, depth + 1, left)?;
            } else if meta.is_file() {
                let mut options = fs::OpenOptions::new();
                options.read(true);
                #[cfg(windows)]
                {
                    use std::os::windows::fs::OpenOptionsExt;
                    // Open the reparse point itself and deny concurrent writes.
                    options.custom_flags(0x00200000).share_mode(1);
                }
                let mut input = options.open(entry.path()).map_err(|e| e.to_string())?;
                let opened = input.metadata().map_err(|e| e.to_string())?;
                if !ordinary(&opened) || !opened.is_file() {
                    return Err("unsafe source file".into());
                }
                let mut output = fs::OpenOptions::new()
                    .write(true)
                    .create_new(true)
                    .open(&target)
                    .map_err(|e| e.to_string())?;
                let written = io::copy(
                    &mut (&mut input).take(opened.len().saturating_add(1)),
                    &mut output,
                )
                .map_err(|e| e.to_string())?;
                if written != opened.len() {
                    return Err("source file changed during copy".into());
                }
                output
                    .set_permissions(opened.permissions())
                    .map_err(|e| e.to_string())?;
            } else {
                return Err("unsupported source file".into());
            }
        }
        Ok(())
    }
    separate_paths(from, to)?;
    if fs::symlink_metadata(to).is_ok() {
        return Err("staging directory already exists".into());
    }
    if let Some(parent) = to.parent() {
        fs::create_dir_all(parent).map_err(|e| e.to_string())?;
    }
    // Only clean up a root this invocation successfully created.
    fs::create_dir(to).map_err(|e| e.to_string())?;
    let result = copy(from, to, 0, &mut 100_000);
    if result.is_err() {
        let _ = fs::remove_dir_all(to);
    }
    result
}

pub(crate) fn validate_file(file: &Path, max_files: usize, max_bytes: u64) -> Result<(), String> {
    let mut zip = open(file, max_files)?;
    validate(&mut zip, max_files, max_bytes)
}

pub(crate) fn ordinary_tree(root: &Path) -> bool {
    fn walk(root: &Path, depth: usize, left: &mut usize) -> bool {
        if depth > 64 || !fs::symlink_metadata(root).is_ok_and(|m| ordinary(&m) && m.is_dir()) {
            return false;
        }
        let entries = match fs::read_dir(root) { Ok(e) => e, Err(_) => return false };
        for entry in entries {
            let entry = match entry { Ok(e) => e, Err(_) => return false };
            if *left == 0 {
                return false;
            }
            *left -= 1;
            let meta = match fs::symlink_metadata(entry.path()) { Ok(m) => m, Err(_) => return false };
            if !ordinary(&meta) || (!meta.is_file() && !meta.is_dir()) {
                return false;
            }
            if meta.is_dir() && !walk(&entry.path(), depth + 1, left) {
                return false;
            }
        }
        true
    }
    walk(root, 0, &mut 20_000)
}

// Create a staging path only below ordinary, non-link ancestors. Checking only
// the final directory is insufficient: create_dir_all follows a symlink in a
// parent and would otherwise place extracted files outside the intended tree.
fn create_staging_root(path: &Path) -> Result<(), String> {
    if path
        .components()
        .any(|c| matches!(c, std::path::Component::ParentDir))
    {
        return Err("parent components are not allowed in staging paths".into());
    }
    let absolute = std::path::absolute(path).map_err(|e| e.to_string())?;
    let mut missing = Vec::new();
    let mut existing = absolute.as_path();
    loop {
        match fs::symlink_metadata(existing) {
            Ok(meta) => {
                if !ordinary(&meta) || !meta.is_dir() {
                    return Err("unsafe staging ancestor".into());
                }
                break;
            }
            Err(e) if e.kind() == io::ErrorKind::NotFound => {
                missing.push(
                    existing
                        .file_name()
                        .ok_or("invalid staging path")?
                        .to_os_string(),
                );
                existing = existing.parent().ok_or("invalid staging path")?;
            }
            Err(e) => return Err(e.to_string()),
        }
    }
    let mut current = fs::canonicalize(existing).map_err(|e| e.to_string())?;
    for part in missing.iter().rev() {
        current.push(part);
        match fs::create_dir(&current) {
            Ok(()) => {}
            Err(e) if e.kind() == io::ErrorKind::AlreadyExists => {}
            Err(e) => return Err(e.to_string()),
        }
        let meta = fs::symlink_metadata(&current).map_err(|e| e.to_string())?;
        if !ordinary(&meta) || !meta.is_dir() {
            return Err("unsafe staging ancestor".into());
        }
    }
    Ok(())
}

pub(crate) fn extract(
    file: &Path,
    to: &Path,
    max_files: usize,
    max_bytes: u64,
) -> Result<(), String> {
    let mut zip = open(file, max_files)?;
    validate(&mut zip, max_files, max_bytes)?;
    create_staging_root(to)?;
    let meta = fs::symlink_metadata(to).map_err(|e| e.to_string())?;
    if !ordinary(&meta)
        || !meta.is_dir()
        || fs::read_dir(to)
            .map_err(|e| e.to_string())?
            .next()
            .is_some()
    {
        return Err("archive staging folder must be an empty ordinary directory".into());
    }
    for i in 0..zip.len() {
        let mut f = zip.by_index(i).map_err(|e| e.to_string())?;
        let target = to.join(f.name().trim_end_matches('/'));
        if f.is_dir() {
            fs::create_dir_all(&target).map_err(|e| e.to_string())?;
            continue;
        }
        fs::create_dir_all(target.parent().ok_or("invalid archive path")?)
            .map_err(|e| e.to_string())?;
        let mut out = fs::OpenOptions::new()
            .write(true)
            .create_new(true)
            .open(&target)
            .map_err(|e| e.to_string())?;
        let expected = f.size();
        let written = io::copy(&mut (&mut f).take(expected.saturating_add(1)), &mut out)
            .map_err(|e| e.to_string())?;
        if written != expected {
            return Err("archive entry size mismatch".into());
        }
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
        for name in [
            "",
            "../escape",
            "/absolute",
            "C:/file",
            "C:file",
            "a\\b",
            "a//b",
            "a/./b",
            "a/../b",
            "a:stream",
            "NUL.txt",
            "COM¹.log",
            "conin$",
            "a./b",
            "a /b",
            "LONGNA~1/x",
            "x\u{202e}y",
            "x\u{0001}y",
        ] {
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
        zip.start_file(name, zip::write::SimpleFileOptions::default())
            .unwrap();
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
            if &bytes[i..i + 3] == b"xx/" {
                bytes[i..i + 3].copy_from_slice(b"../");
            }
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

    #[test]
    fn rejects_duplicate_and_zip64_directory_headers() {
        let scratch = Scratch::new("lb-archive-directory");
        let path = scratch.0.root.join("input.zip");
        let mut zip = zip::ZipWriter::new(fs::File::create(&path).unwrap());
        for name in ["aa", "bb"] {
            zip.start_file(name, zip::write::SimpleFileOptions::default())
                .unwrap();
            zip.write_all(b"x").unwrap();
        }
        zip.finish().unwrap();
        let original = fs::read(&path).unwrap();
        let mut duplicate = original.clone();
        for i in 0..duplicate.len().saturating_sub(1) {
            if &duplicate[i..i + 2] == b"bb" {
                duplicate[i..i + 2].copy_from_slice(b"aa");
            }
        }
        fs::write(&path, duplicate).unwrap();
        assert!(open(&path, 10).is_err());
        let mut zip64 = original;
        let end = zip64.len() - 22;
        zip64[end + 8..end + 12].fill(0xff);
        fs::write(&path, zip64).unwrap();
        assert!(open(&path, 10).is_err());
    }

    #[test]
    fn copy_rejects_overlap_and_existing_destination() {
        let scratch = Scratch::new("lb-copy-overlap");
        let root = &scratch.0.root;
        let source = root.join("source");
        fs::create_dir(&source).unwrap();
        fs::write(source.join("data"), b"original").unwrap();
        assert!(separate_paths(&source, &source.join("nested/stage")).is_err());
        assert!(separate_paths(&source, root).is_err());
        assert!(copy_tree(&source, &source.join("nested")).is_err());
        let stage = root.join("stage");
        copy_tree(&source, &stage).unwrap();
        assert_eq!(fs::read(stage.join("data")).unwrap(), b"original");
        assert!(copy_tree(&source, &stage).is_err());
        assert_eq!(fs::read(stage.join("data")).unwrap(), b"original");
        assert_eq!(fs::read(source.join("data")).unwrap(), b"original");
    }

    #[cfg(unix)]
    #[test]
    fn copy_rejects_symlinks() {
        use std::os::unix::fs::symlink;
        let scratch = Scratch::new("lb-copy-link");
        let root = &scratch.0.root;
        let source = root.join("source");
        fs::create_dir(&source).unwrap();
        fs::write(root.join("outside"), b"private").unwrap();
        symlink(root.join("outside"), source.join("link")).unwrap();
        assert!(copy_tree(&source, &root.join("stage")).is_err());
        assert!(!root.join("stage").exists());
    }

    #[cfg(unix)]
    #[test]
    fn rejects_linked_staging_ancestor() {
        use std::os::unix::fs::symlink;
        let scratch = Scratch::new("lb-archive-parent-link");
        let root = &scratch.0.root;
        let zip = root.join("input.zip");
        let real = root.join("real");
        archive(&zip, "file", b"data");
        fs::create_dir(&real).unwrap();
        symlink(&real, root.join("linked")).unwrap();
        let target = root.join("linked/stage");
        assert!(extract(&zip, &target, 10, 100).is_err());
        assert!(!real.join("stage").exists());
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
