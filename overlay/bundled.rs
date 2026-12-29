// SPDX-License-Identifier: MIT
//! Install only the portable engine archive bound to this launcher at build time.
use crate::{component, engine, engines_of, off, update, Config, Home, Answer};
use std::path::{Path, PathBuf};

const PACKAGE: &str = "LarpingBeer-Classic.zip";
const EXPECTED: Option<&str> = option_env!("LB_BUNDLED_CLASSIC_SHA256");

fn package_path() -> Answer<PathBuf> {
    let exe = std::env::current_exe().map_err(|e| e.to_string())?;
    Ok(exe.parent().ok_or("bundle_location")?.join(PACKAGE))
}

pub fn backup_config(home: &Home) -> Answer<()> {
    let source = home.config_file();
    if !source.is_file() { return Ok(()); }
    let stamp = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH)
        .map_err(|e| e.to_string())?.as_nanos();
    let target = source.with_extension(format!("backup-{stamp}.json"));
    let mut out = std::fs::OpenOptions::new().write(true).create_new(true).open(&target)
        .map_err(|e| format!("Could not back up the configuration: {e}"))?;
    let mut input = std::fs::File::open(&source).map_err(|e| e.to_string())?;
    std::io::copy(&mut input, &mut out).and_then(|_| out.sync_all())
        .map_err(|e| format!("Could not back up the configuration: {e}"))?;
    Ok(())
}

#[tauri::command]
pub async fn bundled_status() -> bool {
    EXPECTED.is_some_and(|s| s.len() == 64) && package_path().is_ok_and(|p| p.is_file())
}

fn validate(path: &Path, expected: Option<&str>) -> Answer<()> {
    let expected = expected.filter(|s| s.len() == 64 && s.bytes().all(|b| b.is_ascii_hexdigit()))
        .ok_or("bundle_unavailable")?;
    if !update::sha256_file(path)?.eq_ignore_ascii_case(expected) {
        return Err("bundle_checksum".into());
    }
    Ok(())
}

#[tauri::command]
pub async fn bundled_install() -> Answer<crate::native::Engines> {
    off(|| {
        let home = Home::find()?;
        let _guard = component::reserve(&home)?;
        component::idle()?;
        let mut cfg = Config::load(&home);
        if engine::chosen(&home, &cfg).is_some() {
            return Ok(engines_of(&home, &cfg));
        }
        let path = package_path()?;
        // Keep the verified file open without write/delete sharing through extraction.
        use std::os::windows::fs::OpenOptionsExt;
        let _held = std::fs::OpenOptions::new().read(true).share_mode(1).open(&path)
            .map_err(|_| "bundle_unavailable")?;
        validate(&path, EXPECTED)?;
        backup_config(&home)?;
        let installed = update::install_build(&home, &path, "bundled")?;
        if !installed.missing.is_empty() { return Err("bundle_incomplete".into()); }
        cfg.selected = installed.tag;
        cfg.engine = "classic".into();
        cfg.save(&home)?;
        Ok(engines_of(&home, &cfg))
    }).await
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::home::scratch::Scratch;
    #[test]
    fn rejects_missing_and_tampered_packages() {
        let scratch = Scratch::new("lb-bundle-check");
        let path = scratch.0.root.join("sample");
        std::fs::write(&path, b"test").unwrap();
        let sha = update::sha256_file(&path).unwrap();
        assert!(validate(&path, Some(&sha)).is_ok());
        assert!(validate(&path, None).is_err());
        std::fs::write(&path, b"changed").unwrap();
        assert!(validate(&path, Some(&sha)).is_err());
    }
}
