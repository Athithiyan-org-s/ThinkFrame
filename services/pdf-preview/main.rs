// One frame per private socket. The converter receives bytes only, never a path.
use std::io::{self, Read, Write};
use std::os::unix::fs::{FileTypeExt, PermissionsExt};
use std::os::unix::net::{UnixListener, UnixStream};
use std::process::{Command, Stdio};
use std::thread;
use std::time::{Duration, Instant};

const SOCKET: &str = "/run/thinkframe/pdf/preview.sock";
const LIMIT: usize = 32768;

fn convert(input: &[u8], info: bool) -> Option<Vec<u8>> {
    let mut converter = if info {
        let mut c = Command::new("/usr/bin/pdfinfo");
        c.arg("-");
        c
    } else {
        let mut c = Command::new("/usr/bin/pdftotext");
        c.args(["-enc", "UTF-8", "-nopgbrk", "-", "-"]);
        c
    };
    let mut child = converter.env_clear().env("LC_ALL", "C.UTF-8")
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
    if !pdf.starts_with(b"%PDF-") { return None; }
    let metadata = String::from_utf8(convert(&pdf, true)?).ok()?;
    // Treat duplicate metadata lines as ambiguous, including embedded newlines.
    let field = |prefix: &str| {
        let mut values = metadata.lines().filter_map(|s| s.strip_prefix(prefix));
        let first = values.next()?.trim().to_owned();
        values.next().is_none().then_some(first)
    };
    if field("Encrypted:")? != "no" || !(1..=32).contains(&field("Pages:")?.parse::<usize>().ok()?) {
        return None;
    }
    let text = String::from_utf8(convert(&pdf, false)?).ok()?;
    if text.trim().is_empty() || text.contains('\0') { return None; }
    stream.write_all(&(text.len() as u32).to_be_bytes()).ok()?;
    stream.write_all(text.as_bytes()).ok()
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
