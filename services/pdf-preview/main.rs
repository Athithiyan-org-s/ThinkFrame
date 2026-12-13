// One frame per private socket. The converter receives bytes only, never a path.
use std::io::{self, Read, Write};
use std::os::unix::fs::{FileTypeExt, PermissionsExt};
use std::os::unix::net::{UnixListener, UnixStream};
use std::process::{Command, Stdio};
use std::thread;
use std::time::{Duration, Instant};

const SOCKET: &str = "/run/thinkframe/pdf/preview.sock";
const LIMIT: usize = 32768;

// Pass only bounded, static, non-interlaced pixels. Remove all ancillary
// chunks (including metadata and color profiles) before decoding.
fn png_pixels(input: &[u8]) -> Option<Vec<u8>> {
    if !input.starts_with(b"\x89PNG\r\n\x1a\n") { return None; }
    let mut pixels = input[..8].to_vec();
    let mut cursor = 8;
    let mut data = false;
    for _ in 0..128 {
        let length = u32::from_be_bytes(input.get(cursor..cursor+4)?.try_into().ok()?) as usize;
        if length > LIMIT { return None; }
        let chunk = input.get(cursor..cursor+12+length)?;
        let tag = &chunk[4..8];
        if cursor == 8 {
            if tag != b"IHDR" || length != 13 { return None; }
            let width = u32::from_be_bytes(chunk[8..12].try_into().ok()?);
            let height = u32::from_be_bytes(chunk[12..16].try_into().ok()?);
            if !(1..=2048).contains(&width) || !(1..=2048).contains(&height)
                || width * height > 2_000_000 || chunk[16] != 8
                || !matches!(chunk[17], 0 | 2 | 4 | 6) || chunk[18..21] != [0,0,0] { return None; }
            pixels.extend_from_slice(chunk);
        } else if tag == b"IDAT" {
            pixels.extend_from_slice(chunk);
            data = true;
        } else if tag == b"IEND" && data && length == 0 && cursor+12 == input.len() {
            pixels.extend_from_slice(chunk);
            return Some(pixels);
        } else if !tag[0].is_ascii_lowercase() || tag == b"acTL" {
            return None;
        }
        cursor += chunk.len();
    }
    None
}

enum Operation { Info, Text, Recognize }

fn convert(input: &[u8], op: Operation) -> Option<Vec<u8>> {
    let mut converter = if matches!(op, Operation::Recognize) {
        let mut c = Command::new("/usr/bin/tesseract");
        c.args(["stdin", "stdout", "-l", "eng", "--psm", "6"]);
        c
    } else if matches!(op, Operation::Info) {
        let mut c = Command::new("/usr/bin/pdfinfo");
        c.arg("-");
        c
    } else {
        let mut c = Command::new("/usr/bin/pdftotext");
        c.args(["-enc", "UTF-8", "-nopgbrk", "-", "-"]);
        c
    };
    let mut child = converter.env_clear().env("LC_ALL", "C.UTF-8").env("OMP_THREAD_LIMIT", "1")
        .stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::null()).spawn().ok()?;
    let mut stdin = child.stdin.take()?;
    let stdout = child.stdout.take()?;
    let deadline = Instant::now() + Duration::from_secs(2);
    thread::scope(|scope| {
        let writer = scope.spawn(move || stdin.write_all(input));
        let reader = scope.spawn(move || {
            let mut bytes = Vec::new();
            stdout.take((LIMIT + 1) as u64).read_to_end(&mut bytes).ok()?;
            (bytes.len() <= LIMIT).then_some(bytes)
        });
        loop {
            match child.try_wait() {
                Ok(Some(status)) if status.success() => break,
                Ok(None) if Instant::now() < deadline => thread::sleep(Duration::from_millis(10)),
                _ => {
                    let _ = child.kill();
                    let _ = child.wait();
                    return None;
                }
            }
        }
        writer.join().ok()?.ok()?;
        reader.join().ok()?
    })
}

fn preview(mut stream: UnixStream) -> Option<()> {
    stream.set_read_timeout(Some(Duration::from_secs(1))).ok()?;
    stream.set_write_timeout(Some(Duration::from_secs(1))).ok()?;
    let mut length = [0; 4];
    stream.read_exact(&mut length).ok()?;
    let n = u32::from_be_bytes(length) as usize;
    if !(8..=LIMIT).contains(&n) { return None; }
    let mut pdf = vec![0; n];
    stream.read_exact(&mut pdf).ok()?;
    let text = if pdf.starts_with(b"%PDF-") {
        document_text(&pdf)?
    } else {
        String::from_utf8(convert(&png_pixels(&pdf)?, Operation::Recognize)?).ok()?
    };
    if text.trim().is_empty() || text.contains('\0') { return None; }
    stream.write_all(&(text.len() as u32).to_be_bytes()).ok()?;
    stream.write_all(text.as_bytes()).ok()
}

fn document_text(pdf: &[u8]) -> Option<String> {
    let metadata = String::from_utf8(convert(pdf, Operation::Info)?).ok()?;
    // Treat duplicate metadata lines as ambiguous, including embedded newlines.
    let field = |prefix: &str| {
        let mut values = metadata.lines().filter_map(|s| s.strip_prefix(prefix));
        let first = values.next()?.trim().to_owned();
        values.next().is_none().then_some(first)
    };
    if field("Encrypted:")? != "no" || !(1..=32).contains(&field("Pages:")?.parse::<usize>().ok()?) {
        return None;
    }
    String::from_utf8(convert(pdf, Operation::Text)?).ok()
}

fn main() -> io::Result<()> {
    if let Ok(meta) = std::fs::symlink_metadata(SOCKET) {
        if !meta.file_type().is_socket() { return Err(io::ErrorKind::AlreadyExists.into()); }
        std::fs::remove_file(SOCKET)?;
    }
    let listener = UnixListener::bind(SOCKET)?;
    std::fs::set_permissions(SOCKET, std::fs::Permissions::from_mode(0o600))?;
    for stream in listener.incoming().flatten() {
        let _ = preview(stream);
    }
    Ok(())
}
