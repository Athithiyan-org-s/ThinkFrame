"""Bounded UTF-8 ingestion and reproducible local embeddings for offline verification."""

from dataclasses import dataclass
from hashlib import blake2b, sha256
from math import sqrt
import csv
import io
import json
import re
from uuid import UUID


MAX_UPLOAD_BYTES = 256 * 1024
CHUNK_CHARACTERS = 1024
EMBEDDING_DIMENSIONS = 256
OFFLINE_EMBEDDING_VERSION = "offline-hashed-terms-v1"


@dataclass(frozen=True)
class DocumentChunk:
    document_id: UUID
    revision_sha256: str
    ordinal: int
    start_character: int
    end_character: int
    text: str


def extract_chunks(document_id: UUID, media_type: str, payload: bytes) -> list[DocumentChunk]:
    """Offsets index the original decoded text, including original line endings."""
    if media_type not in {"text/plain", "text/markdown"}:
        raise ValueError("unsupported_document_type")
    if len(payload) > MAX_UPLOAD_BYTES:
        raise ValueError("document_too_large")
    try:
        text = payload.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("invalid_document_encoding") from None
    if not text.strip():
        raise ValueError("document_empty")
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", text):
        raise ValueError("document_contains_control_characters")

    revision = sha256(payload).hexdigest()
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + CHUNK_CHARACTERS, len(text))
        if end < len(text):
            # Keep a paragraph or word intact when a nearby boundary exists.
            middle = start + CHUNK_CHARACTERS // 2
            boundary = text.rfind("\n", middle, end)
            if boundary == -1:
                boundary = text.rfind(" ", middle, end)
            if boundary >= middle:
                end = boundary + 1
        chunks.append(DocumentChunk(document_id, revision, len(chunks), start, end, text[start:end]))
        start = end
    return chunks


def offline_embedding(text: str) -> tuple[float, ...]:
    """Signed feature hashing for synthetic verification, with no network transport."""
    if len(text) > CHUNK_CHARACTERS:
        raise ValueError("embedding_input_too_large")
    scores = [0] * EMBEDDING_DIMENSIONS
    for word in re.findall(r"\w+", text.casefold()):
        digest = blake2b(word.encode("utf-8"), digest_size=2).digest()
        scores[digest[0]] += 1 if digest[1] & 1 else -1
    norm = sqrt(sum(score * score for score in scores))
    if not norm:
        return (0.0,) * EMBEDDING_DIMENSIONS
    return tuple(score / norm for score in scores)


def structured_text(media_type: str, content: str) -> tuple[str, bytes]:
    """Render bounded structured input for the existing text revision ledger."""
    if media_type not in ("text/csv", "application/json"):
        return media_type, content.encode()
    content = content.removeprefix("\ufeff")
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", content):
        raise ValueError("Invalid input")
    if media_type == "text/csv":
        reader = csv.reader(io.StringIO(content, newline=""), strict=True)
        header = next(reader, [])
        if (not 1 <= len(header) <= 64 or len(set(header)) != len(header)
                or any(not name.strip() for name in header)):
            raise ValueError("Invalid columns")
        lines = []
        for number, row in enumerate(reader, 1):
            if number > 500 or len(row) != len(header):
                raise ValueError("Invalid row")
            lines.append(json.dumps(dict(zip(header, row)), ensure_ascii=False))
        rendered = "\n".join(lines)
    else:
        def unique(pairs):
            if len(dict(pairs)) != len(pairs):
                raise ValueError("Duplicate key")
            return dict(pairs)

        value = json.loads(content, object_pairs_hook=unique)
        if not isinstance(value, (list, dict)):
            raise ValueError("Expected an array or object")
        rendered = json.dumps(value, allow_nan=False, ensure_ascii=False, indent=1)
    raw = rendered.encode()
    if len(raw) > 32768:
        raise ValueError("Normalized document too large")
    return "text/plain", raw


def office_text(kind: str, encoded: str) -> str:
    """Read only the primary XML stream. Never resolve relationships or unpack to disk."""
    from base64 import b64decode
    from xml.parsers import expat
    import zipfile
    import zlib

    package = b64decode(encoded, validate=True)
    if not package.startswith(b"PK\x03\x04") or len(package) > 32768:
        raise ValueError("Invalid office package")
    part = {"docx": "word/document.xml", "odt": "content.xml"}[kind]
    try:
        with zipfile.ZipFile(io.BytesIO(package)) as archive:
            entries = archive.infolist()
            if (len(entries) > 128 or len({item.filename for item in entries}) != len(entries)
                    or any(item.flag_bits & 1 or item.filename.lower().endswith("vbaproject.bin")
                           for item in entries)):
                raise ValueError("Unsupported package")
            entry = archive.getinfo(part)
            if (entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                    or not 1 <= entry.file_size <= MAX_UPLOAD_BYTES):
                raise ValueError("Unsupported document stream")
            with archive.open(entry) as stream:
                xml = stream.read(MAX_UPLOAD_BYTES + 1)
            if len(xml) != entry.file_size:
                raise ValueError("Invalid document stream")
    except (KeyError, RuntimeError, zipfile.BadZipFile, EOFError, zlib.error, OSError):
        raise ValueError("Invalid office package") from None

    word = "http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    text = "urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
    blocks = {word+"p"} if kind == "docx" else {text+"p", text+"h"}
    parts = []
    stack = []
    length = 0

    def reject(*_):
        raise ValueError("Unsafe document declaration")

    def append(value):
        nonlocal length
        length += len(value.encode())
        if length > 32768:
            raise ValueError("Document text exceeds limit")
        parts.append(value)

    def start(name, _attrs):
        if len(stack) >= 64:
            raise ValueError("Document too deep")
        stack.append(name)
        if name in {word+"tab", text+"tab"}:
            append("\t")
        elif name in {word+"br", text+"line-break"}:
            append("\n")
        elif name == text+"s":
            append(" ")

    def characters(value):
        if stack and (stack[-1] == word+"t" if kind == "docx" else any(n in blocks for n in stack)):
            append(value)

    def end(name):
        stack.pop()
        if name in blocks:
            append("\n")

    parser = expat.ParserCreate(namespace_separator="}")
    parser.StartDoctypeDeclHandler = reject
    parser.ExternalEntityRefHandler = reject
    parser.EntityDeclHandler = reject
    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.CharacterDataHandler = characters
    try:
        parser.Parse(xml, True)
    except expat.ExpatError:
        raise ValueError("Malformed document") from None
    rendered = "".join(parts).strip()
    if not rendered:
        raise ValueError("No readable document text")
    return rendered


async def pdf_text(encoded: str, *, recognize: bool = False, scan_pdf: bool = False) -> str:
    """Pass one bounded document to the networkless converter."""
    import asyncio
    from base64 import b64decode

    data = b64decode(encoded, validate=True)
    magic = b"\x89PNG\r\n\x1a\n" if recognize else b"%PDF-"
    if len(data) > 32768 or not data.startswith(magic):
        raise ValueError("Invalid document signature")
    async with asyncio.timeout(6):
        reader, writer = await asyncio.open_unix_connection("/run/thinkframe/pdf/preview.sock", limit=32772)
        try:
            # Older converters refuse a flagged frame as an oversized request.
            frame = len(data) | (1 << 31 if scan_pdf and not recognize else 0)
            writer.write(frame.to_bytes(4, "big") + data)
            await writer.drain()
            size = int.from_bytes(await reader.readexactly(4), "big")
            if not 1 <= size <= 32768:
                raise ValueError("Invalid result")
            text = (await reader.readexactly(size)).decode()
            if not text.strip() or "\0" in text:
                raise ValueError("No text layer")
            return text
        except asyncio.IncompleteReadError:
            raise ValueError("PDF preview refused") from None
        finally:
            writer.close()
