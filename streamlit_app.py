"""Optional semantic search for a small collection of text PDFs."""
import hashlib
import io
from pathlib import Path

import faiss
import numpy as np
import streamlit as st
from pypdf import PdfReader, PdfWriter
from sentence_transformers import SentenceTransformer

from scripts.semantic import extract_chunks

ROOT = Path(__file__).resolve().parent
MODEL = "sentence-transformers/all-MiniLM-L6-v2"


@st.cache_resource
def load_encoder():
    return SentenceTransformer(MODEL)


def get_index(files):
    fingerprint = [(name, hashlib.sha256(data).hexdigest()) for name, data in files]
    previous = st.session_state.get("active_index")
    if previous and previous[0] == fingerprint:
        return previous[1:]
    chunks = []
    for doc_id, (name, data) in enumerate(files):
        for page, passage in extract_chunks(data):
            chunks.append((doc_id, page, passage))
    if not chunks:
        raise ValueError("These PDFs have no extractable text. Run OCR first.")
    vectors = load_encoder().encode([row[2] for row in chunks], normalize_embeddings=True)
    vectors = np.ascontiguousarray(vectors, dtype="float32")
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    st.session_state["active_index"] = (fingerprint, chunks, index)
    return chunks, index


def render_app():
    st.set_page_config(page_title="Document Q&A Assistant", page_icon="📄")
    st.title("Document Q&A Assistant")
    st.write("Find a supporting passage in the sample handbooks or in your own text PDFs.")
    uploads = st.file_uploader("Replace sample documents", type=["pdf"], accept_multiple_files=True)
    if len(uploads) > 6 or any(f.size > 5_000_000 for f in uploads):
        st.warning("Use up to six PDFs, each under 5 MB.")
        return
    files = [(f.name, f.getvalue()) for f in uploads] if uploads else [
        (p.name, p.read_bytes()) for p in sorted((ROOT / "pdfs").glob("*.pdf"))]
    with st.form("ask"):
        question = st.text_input("Your question", placeholder="How much does express shipping cost?", max_chars=420)
        submit = st.form_submit_button("Find passage")
    if not submit or not question.strip():
        return
    try:
        with st.spinner("Searching the documents…"):
            chunks, index = get_index(files)
            query = load_encoder().encode([question.strip()], normalize_embeddings=True)
            scores, ids = index.search(np.ascontiguousarray(query, dtype="float32"), 1)
    except Exception as exc:
        st.error(f"Could not search these documents: {exc}")
        return
    if float(scores[0][0]) < 0.48:
        st.info("No strongly matching passage was found.")
        return
    doc_id, page, passage = chunks[int(ids[0][0])]
    name, data = files[doc_id]
    st.subheader("Closest source passage")
    st.text(passage)
    st.caption(f"{name} · page {page} · Semantic similarity ranks passages; check the source for applicability.")
    writer = PdfWriter()
    writer.add_page(PdfReader(io.BytesIO(data)).pages[page - 1])
    output = io.BytesIO()
    writer.write(output)
    st.download_button("Download cited page", output.getvalue(), f"source-page-{page}.pdf", "application/pdf", on_click="ignore")


if __name__ == "__main__":
    render_app()
