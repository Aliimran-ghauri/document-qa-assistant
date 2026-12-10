"""Compile the local PDFs, interface and retrieval code into a portable demo."""
import base64
import json
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]


def read_document(path):
    reader = PdfReader(path)
    pages = []
    for number, page in enumerate(reader.pages, 1):
        lines = [s.strip() for s in (page.extract_text() or "").splitlines() if s.strip()]
        heading = ""
        if lines[:1] == ["NORTHLINE  /  POLICY HANDBOOK"]:
            heading = lines[2]
            lines = lines[3:]
        if lines[-2:-1] == ["Fictional sample policy"]:
            lines = lines[:-2]
        paragraphs = []
        current = []
        for line in lines:
            current.append(line)
            if line.endswith((".", "!", "?")):
                paragraphs.append(" ".join(current))
                current = []
        if current:
            paragraphs.append(" ".join(current))
        if paragraphs:
            pages.append({"page": number, "heading": heading, "passages": paragraphs})
    if not pages:
        raise ValueError(f"{path.name} has no extractable text. Run OCR first.")
    return {"name": path.name, "title": reader.metadata.title if reader.metadata and reader.metadata.title else path.stem,
            "data": base64.b64encode(path.read_bytes()).decode("ascii"), "pages": pages}


def build():
    docs = [read_document(p) for p in sorted((ROOT / "pdfs").glob("*.pdf"))]
    if not docs:
        raise ValueError("Add at least one text PDF to pdfs/.")
    html = (ROOT / "src/template.html").read_text(encoding="utf-8")
    for marker, contents in {
        "/*DOCUMENTS*/": "const documents = " + json.dumps(docs, ensure_ascii=True).replace("<", r"\u003c") + ";",
        "/*ENGINE*/": (ROOT / "src/search.js").read_text(encoding="utf-8"),
        "/*INTERFACE*/": (ROOT / "src/interface.js").read_text(encoding="utf-8")
    }.items():
        html = html.replace(marker, contents)
    (ROOT / "index.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    build()
