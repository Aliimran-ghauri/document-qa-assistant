"""Extract page-bounded, overlapping text windows from an in-memory PDF."""
import io

from pypdf import PdfReader


def extract_chunks(data):
    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted:
        raise ValueError("Use an unlocked PDF.")
    if len(reader.pages) > 100:
        raise ValueError("Use PDFs up to 100 pages each.")
    for page_no, page in enumerate(reader.pages, 1):
        text = (page.extract_text() or "").strip()
        lines = text.splitlines()
        if lines[:1] == ["NORTHLINE  /  POLICY HANDBOOK"]:
            text = " ".join(lines[2:-2])
        words = text.split()
        for start in range(0, len(words), 88):
            yield page_no, " ".join(words[start:start + 110])
            if start + 110 >= len(words):
                break
