// SPDX-License-Identifier: MIT
//! Install only the portable engine archive bound to this launcher at build time.
use crate::{component, engine, engines_of, off, update, Config, Home, Answer};
use std::path::{Path, PathBuf};
use std::sync::OnceLock;

const PACKAGE: &str = "LarpingBeer-Classic.zip";
const EXPECTED: Option<&str> = option_env!("LB_BUNDLED_CLASSIC_SHA256");

// CPUID feature detection never changes during a process lifetime. Cache the
// result so repeated requirements() checks (bundled_status, bundled_install)
// do not re-detect on every call.
static CPU_SUPPORTED: OnceLock<bool> = OnceLock::new();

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

#[derive(serde::Serialize)]
pub struct BundleStatus {
    pub available: bool,
    pub cpu_ok: bool,
    pub writable: bool,
    pub free_gib: Option<u64>,
    pub graphics: String,
}

// x86-64-v3 includes the v2 features, AVX state support, and the v3
// instruction extensions. AVX detection also checks OS register support.
fn v3_features(ecx1: u32, ebx7: u32, extended: u32, avx_os: bool) -> bool {
    let leaf1 = (1 << 0) | (1 << 9) | (1 << 12) | (1 << 13) | (1 << 19)
        | (1 << 20) | (1 << 22) | (1 << 23) | (1 << 26) | (1 << 27)
        | (1 << 28) | (1 << 29);
    let leaf7 = (1 << 3) | (1 << 5) | (1 << 8);
    let ext = (1 << 0) | (1 << 5);
    avx_os && ecx1 & leaf1 == leaf1 && ebx7 & leaf7 == leaf7 && extended & ext == ext
}

#[cfg(target_arch = "x86_64")]
fn cpu_supported() -> bool {
    *CPU_SUPPORTED.get_or_init(|| {
        use std::arch::x86_64::{__cpuid, __cpuid_count};
        // SAFETY: CPUID is available on x86-64.
        unsafe {
            if __cpuid(0).eax < 7 || __cpuid(0x8000_0001).eax < 0x8000_0001 { return false; }
            v3_features(__cpuid(1).ecx, __cpuid_count(7, 0).ebx,
                __cpuid(0x8000_0001).ecx, std::is_x86_feature_detected!("avx"))
        }
    })
}
#[cfg(not(target_arch = "x86_64"))]
fn cpu_supported() -> bool { false }

// Request directory creation rights on the nearest existing ancestor.
// No files are written during this check.
fn writable(path: &Path) -> bool {
    use std::os::windows::fs::OpenOptionsExt;
    let mut at = path;
    loop {
        match at.try_exists() {
            Ok(true) => break,
            Ok(false) => match at.parent() { Some(parent) => at = parent, None => return false },
            Err(_) => return false,
        }
    }
    std::fs::OpenOptions::new().access_mode(0x0002 | 0x0004)
        .share_mode(7).custom_flags(0x0200_0000).open(at).is_ok()
}

fn requirements(home: &Home) -> BundleStatus {
    BundleStatus {
        available: EXPECTED.is_some_and(|s| s.len() == 64) && package_path().is_ok_and(|p| p.is_file()),
        cpu_ok: cpu_supported(),
        writable: writable(&home.root),
        free_gib: crate::gpu::free_gb(&home.root),
        graphics: crate::pc(false).features.classic.into(),
    }
}

fn check_requirements(status: &BundleStatus) -> Answer<()> {
    if !status.cpu_ok { return Err("bundle_cpu".into()); }
    if !status.writable { return Err("bundle_permissions".into()); }
    if !status.free_gib.is_some_and(|n| n >= 1) { return Err("bundle_space".into()); }
    Ok(())
}

#[tauri::command]
pub async fn bundled_status() -> Answer<BundleStatus> {
    off(|| Ok(requirements(&Home::find()?))).await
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
        check_requirements(&requirements(&home))?;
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
    fn cpu_feature_check_rejects_missing_extensions() {
        assert!(v3_features(u32::MAX, u32::MAX, u32::MAX, true));
        assert!(!v3_features(u32::MAX, u32::MAX, u32::MAX, false));
        for bit in 0..32 {
            if ((1u32 << bit) & ((1 << 0) | (1 << 9) | (1 << 12) | (1 << 13)
                | (1 << 19) | (1 << 20) | (1 << 22) | (1 << 23) | (1 << 26)
                | (1 << 27) | (1 << 28) | (1 << 29))) != 0 {
                assert!(!v3_features(u32::MAX ^ (1u32 << bit), u32::MAX, u32::MAX, true));
            }
        }
        assert!(!v3_features(u32::MAX, 0, u32::MAX, true));
        assert!(!v3_features(u32::MAX, u32::MAX, 0, true));
    }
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
