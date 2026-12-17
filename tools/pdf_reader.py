"""Validated PDF text extraction."""
import io
from pypdf import PdfReader
from utils.config import MAX_PDF_MB

def read_pdf(name: str, data: bytes) -> list[tuple[str, str]]:
    if len(data) > MAX_PDF_MB * 1024 * 1024:
        raise ValueError(f"{name} is larger than {MAX_PDF_MB} MB.")
    if not data.startswith(b"%PDF"):
        raise ValueError(f"{name} is not a PDF.")
    try:
        pages = [(f"{name}, page {i}", p.extract_text() or "")
                 for i, p in enumerate(PdfReader(io.BytesIO(data)).pages, 1)]
    except Exception as exc:
        raise ValueError(f"{name} could not be read (damaged or encrypted).") from exc
    pages = [p for p in pages if p[1].strip()]
    if not pages:
        raise ValueError(f"{name} has no extractable text (scanned PDFs need OCR).")
    return pages
