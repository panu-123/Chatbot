"""Future document text and page metadata extraction."""
import html
import re
from pathlib import Path

from pypdf import PdfReader

from apps.rag.chunking import chunk_text


MAX_PDF_BYTES = 100 * 1024 * 1024
MAX_PDF_PAGES = 3000
_TIMESTAMP_RE = re.compile(
    r"(?P<start>(?:\d{2,}:)?\d{2}:\d{2}[,.]\d{1,3})\s*-->"
)
_HTML_TAG_RE = re.compile(r"<[^>]*>")


class DocumentParseError(ValueError):
    pass


class NoExtractableTextError(DocumentParseError):
    pass


def extract_pdf_pages(path):
    path = Path(path)
    if path.stat().st_size > MAX_PDF_BYTES:
        raise DocumentParseError("PDF exceeds the 100 MB indexing limit.")

    try:
        reader = PdfReader(str(path), strict=False)
        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception as error:
                raise DocumentParseError("PDF is encrypted and cannot be indexed.") from error
        if len(reader.pages) > MAX_PDF_PAGES:
            raise DocumentParseError("PDF exceeds the 3,000 page indexing limit.")

        pages = []
        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            pages.append((page_number, text))
    except DocumentParseError:
        raise
    except Exception as error:
        raise DocumentParseError("Could not read the PDF file.") from error

    if not any(text.strip() for _, text in pages):
        raise NoExtractableTextError(
            "PDF contains no extractable text; scanned PDFs need OCR before indexing."
        )
    return pages


def _timestamp_seconds(value):
    value = value.replace(",", ".")
    parts = value.split(":")
    if len(parts) == 2:
        hours = 0
        minutes, seconds = parts
    elif len(parts) == 3:
        hours, minutes, seconds = parts
    else:
        raise DocumentParseError("Transcript contains an invalid timestamp.")
    try:
        return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    except ValueError as error:
        raise DocumentParseError("Transcript contains an invalid timestamp.") from error


def extract_transcript_cues(path):
    path = Path(path)
    try:
        content = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        raise DocumentParseError("Could not read the UTF-8 video transcript.") from error

    cues = []
    current_time = None
    for line in content.splitlines():
        match = _TIMESTAMP_RE.search(line)
        if match:
            current_time = _timestamp_seconds(match.group("start"))
            continue
        if current_time is None or not line.strip():
            continue
        text = html.unescape(_HTML_TAG_RE.sub("", line)).strip()
        if text and text != "-->":
            cues.append((current_time, text))

    if cues:
        return cues

    plain_text = " ".join(content.split())
    if plain_text and path.suffix.lower() == ".txt":
        return [(None, plain_text)]
    raise DocumentParseError(
        "Transcript has no readable subtitle cues or plain-text content."
    )


def chunk_transcript_cues(cues, max_chars=1200):
    chunks = []
    current = []
    length = 0
    start_seconds = None

    for timestamp, text in cues:
        if current and length + len(text) + 1 > max_chars:
            chunks.append((start_seconds, " ".join(current)))
            current = []
            length = 0
            start_seconds = None
        if start_seconds is None:
            start_seconds = timestamp
        current.append(text)
        length += len(text) + 1

    if current:
        chunks.append((start_seconds, " ".join(current)))

    return chunks


def pdf_chunks(path, max_chars=1200, overlap=180):
    yield from pdf_chunks_from_pages(
        extract_pdf_pages(path),
        max_chars=max_chars,
        overlap=overlap,
    )


def pdf_chunks_from_pages(pages, max_chars=1200, overlap=180):
    for page_number, text in pages:
        for chunk in chunk_text(text, max_chars=max_chars, overlap=overlap):
            yield {
                "text": chunk,
                "page_number": page_number,
                "start_seconds": None,
            }


def transcript_chunks(path, max_chars=1200):
    for start_seconds, text in chunk_transcript_cues(
        extract_transcript_cues(path),
        max_chars=max_chars,
    ):
        for chunk in chunk_text(text, max_chars=max_chars, overlap=0):
            yield {
                "text": chunk,
                "page_number": None,
                "start_seconds": start_seconds,
            }
