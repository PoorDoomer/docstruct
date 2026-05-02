from __future__ import annotations

from pathlib import Path


def load_document(path: Path) -> str:
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Document not found: {path}")
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8")
    if suffix == ".pdf":
        return _load_pdf(path)
    raise ValueError(f"Unsupported document type: {path.suffix}")


def _load_pdf(path: Path) -> str:
    try:
        import pdfplumber
    except ImportError as exc:
        raise RuntimeError("Install docstruct[pdf] to extract PDF files") from exc

    pages: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            pages.append(page.extract_text() or "")
    text = "\n".join(part for part in pages if part.strip())
    if not text.strip():
        raise ValueError(f"No extractable text found in PDF: {path}")
    return text
