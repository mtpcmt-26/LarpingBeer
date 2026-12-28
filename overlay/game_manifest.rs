// SPDX-License-Identifier: MIT
//! Read-only, bounded checks of game metadata. A matching header is not proof of compatibility.
use quick_xml::{events::{BytesStart, Event}, Reader};
use std::{fs::File, io::{Read, Seek, SeekFrom}, path::Path};

const MAX_MANIFEST: u64 = 64 * 1024;
pub const EXPECTED_VERSION: [u16; 4] = [1, 0, 2, 1];

fn version_parts(value: &str) -> Option<[u16; 4]> {
    let parts = value.split('.').map(|part| {
        if part.is_empty() || !part.bytes().all(|b| b.is_ascii_digit()) { return None; }
        part.parse::<u16>().ok()
    }).collect::<Option<Vec<_>>>()?;
    parts.try_into().ok()
}

fn visit(element: &BytesStart<'_>, depth: usize, root_seen: &mut bool,
         identity_seen: &mut bool, version: &mut Option<[u16; 4]>) -> Option<()> {
    if depth == 0 {
        if *root_seen || element.name().as_ref() != "Game" { return None; }
        *root_seen = true;
    } else if depth == 1 && element.name().as_ref() == "Identity" {
        if *identity_seen { return None; }
        *identity_seen = true;
        for attr in element.attributes() {
            let attr = attr.ok()?;
            if attr.key.as_ref() == "Version" {
                *version = Some(version_parts(attr.value.as_ref())?);
            }
        }
    }
    Some(())
}

fn parse_version(xml: &str) -> Option<[u16; 4]> {
    let mut reader = Reader::from_str(xml);
    let (mut depth, mut root_seen, mut identity_seen, mut version) = (0usize, false, false, None);
    loop {
        match reader.read_event().ok()? {
            Event::Start(e) => {
                visit(&e, depth, &mut root_seen, &mut identity_seen, &mut version)?;
                depth = depth.checked_add(1)?;
            }
            Event::Empty(e) => visit(&e, depth, &mut root_seen, &mut identity_seen, &mut version)?,
            Event::End(_) => depth = depth.checked_sub(1)?,
            Event::DocType(_) => return None,
            Event::Text(e) if depth == 0 && !e.bytes().all(|b| b.is_ascii_whitespace()) => return None,
            Event::Eof => break,
            _ => {}
        }
    }
    if root_seen && depth == 0 { version } else { None }
}

pub fn read_version(dir: &Path) -> Option<[u16; 4]> {
    let path = dir.join("MicrosoftGame.Config");
    if !path.is_file() { return None; }
    let mut bytes = Vec::new();
    File::open(path).ok()?.take(MAX_MANIFEST + 1).read_to_end(&mut bytes).ok()?;
    if bytes.len() as u64 > MAX_MANIFEST { return None; }
    parse_version(std::str::from_utf8(&bytes).ok()?)
}

fn x64_pe(mut file: impl Read + Seek) -> Option<bool> {
    let mut dos = [0u8; 64];
    file.read_exact(&mut dos).ok()?;
    if &dos[..2] != b"MZ" { return Some(false); }
    let offset = u32::from_le_bytes(dos[60..64].try_into().ok()?);
    if !(64..=1_048_576).contains(&offset) { return Some(false); }
    file.seek(SeekFrom::Start(u64::from(offset))).ok()?;
    let mut pe = [0u8; 26];
    file.read_exact(&mut pe).ok()?;
    let machine = u16::from_le_bytes(pe[4..6].try_into().ok()?);
    let characteristics = u16::from_le_bytes(pe[22..24].try_into().ok()?);
    let magic = u16::from_le_bytes(pe[24..26].try_into().ok()?);
    Some(&pe[..4] == b"PE\0\0" && machine == 0x8664 && magic == 0x20b
        && characteristics & 0x0002 != 0 && characteristics & 0x2000 == 0)
}

pub fn executable_is_x64(dir: &Path) -> bool {
    let path = dir.join(crate::home::GAME_EXE);
    path.is_file() && File::open(path).ok().and_then(x64_pe).unwrap_or(false)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Cursor;

    #[test]
    fn reads_only_the_game_identity() {
        assert_eq!(parse_version(r#"<Game><Identity Name="example" Version="1.0.2.1"/></Game>"#), Some(EXPECTED_VERSION));
        assert_eq!(parse_version(r#"<Game><Other><Identity Version="9.0.0.0"/></Other><Identity Version="1.0.2.1"/></Game>"#), Some(EXPECTED_VERSION));
        assert_eq!(parse_version(r#"<Game><Identity Version="1.0.3.0"/></Game>"#), Some([1, 0, 3, 0]));
        for xml in [
            r#"<Package><Identity Version="1.0.2.1"/></Package>"#,
            r#"<Game><Identity Version="1.0.2"/></Game>"#,
            r#"<Game><Identity Version="1.0.2.1"/><Identity Version="1.0.2.1"/></Game>"#,
            r#"<Game><Identity Version="1.0.2.1"></Game>"#,
            r#"<!DOCTYPE Game><Game><Identity Version="1.0.2.1"/></Game>"#,
            r#"<Game><Identity Version="1.0.2.1"/></Game><Game/>"#,
        ] { assert_eq!(parse_version(xml), None, "{xml}"); }
    }

    #[test]
    fn checks_executable_headers_without_running_them() {
        let mut bytes = vec![0u8; 154];
        bytes[..2].copy_from_slice(b"MZ");
        bytes[60..64].copy_from_slice(&128u32.to_le_bytes());
        bytes[128..132].copy_from_slice(b"PE\0\0");
        bytes[132..134].copy_from_slice(&0x8664u16.to_le_bytes());
        bytes[150..152].copy_from_slice(&2u16.to_le_bytes());
        bytes[152..154].copy_from_slice(&0x20bu16.to_le_bytes());
        assert_eq!(x64_pe(Cursor::new(&bytes)), Some(true));
        bytes[151] |= 0x20;
        assert_eq!(x64_pe(Cursor::new(&bytes)), Some(false));
        assert_ne!(x64_pe(Cursor::new(b"bad")), Some(true));
    }
}
