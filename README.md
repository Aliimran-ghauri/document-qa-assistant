# Document Q&A Assistant

Ask a question about a PDF collection and inspect the passage behind the answer. This portfolio demo uses three fictional Northline policy handbooks covering returns, shipping, and repairs. Each result includes the document filename and its physical, one-based PDF page number.

![The assistant answering a return-policy question with a page citation](media/preview.png)

**Try it in one minute.** Download and extract the repository, then double-click **index.html** in Chrome or Edge. The demo works offline. Choose **Opened items**, select the citation, and compare the answer with page 1 of the returns handbook. Try **Gift wrapping** to see an unsupported question.

[Client walkthrough](media/walkthrough.mp4) · [Returns sample PDF](pdfs/returns-and-refunds.pdf) · [Test questions](tests/qa.test.cjs)

## Example

**Question:** How much does express shipping cost?

> Express delivery takes 1 to 2 business days after dispatch. Express shipping costs $12 per order.

**Source:** [Shipping and delivery, page 2](pdfs/shipping-and-delivery.pdf#page=2)

The interface opens the embedded original PDF in a separate tab. Browsers configured to download PDFs can open the file manually and use the displayed page number.

## Two ways to run it

| Mode | Best use | Retrieval | Setup |
|---|---|---|---|
| Browser demo | Shareable portfolio or client walkthrough | Page-bounded passages, normalized policy terms, inverse-document-frequency coverage, and an ambiguity threshold | Open index.html. All PDF bytes, text, and code are embedded. |
| Streamlit app | Try your own text PDFs | MiniLM sentence embeddings and exact cosine-similarity search with FAISS | Python environment and an initial model download |

Both modes show source text. They perform extractive document Q&A. Neither mode calls a hosted chat model. The browser and semantic modes have different ranking and abstention behavior.

### Browser demo

You can also serve the repository locally. In PowerShell, open the folder containing this README and run:

```powershell
py -m http.server 8000 --bind 127.0.0.1
```

Open **http://127.0.0.1:8000/**. On macOS or Linux, use `python3` in place of `py`. To share a hosted demo, publish this folder with any static host, including GitHub Pages. Keep the root index.html as the entry point. Uploading the repository alone does not enable hosting.

### Semantic search with your own PDFs

Use Python 3.11. From the repository root on Windows:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.address 127.0.0.1
```

On macOS or Linux:

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run streamlit_app.py --server.address 127.0.0.1
```

Open the local address Streamlit prints. Leave the uploader empty for the sample collection or select your own PDFs to replace it. The first search downloads **sentence-transformers/all-MiniLM-L6-v2**; installation and that first download need internet. After caching, the model encodes documents and questions locally. The app indexes uploaded files in session memory. Its source button downloads the specific cited page. On a hosted Streamlit instance, uploaded files are processed on that host.

## How retrieval works

**Browser.** The build script extracts text from each PDF page before packaging. At runtime the browser groups adjacent sentences from a single page, normalizes terms such as “expedited” and “express,” and weights rarer matching terms more heavily. It returns a verbatim excerpt when enough question terms match one passage and the result leads the next candidate. Otherwise it displays “No supported answer.”

**Semantic.** The Python app splits each page into windows of up to 110 words with 22 words of overlap. It normalizes embeddings, searches a FAISS IndexFlatIP index, and shows the top passage if its similarity reaches the configured threshold. The score measures relevance. A high score alone does not establish that a passage answers every qualifier in a question.

**Limits.** These demos target English text PDFs and single-topic questions. Scans require OCR first. Page numbers refer to the PDF viewer's physical pages. Neither mode performs cross-document synthesis or table reasoning. Review the cited text if a policy decision depends on a detail.

## Rebuild and verify

To change the browser collection, add or replace text PDFs in `pdfs/`. Install pypdf and run the builder again. The generated HTML contains every included PDF in full, so use documents you intend to distribute publicly.

```powershell
py -m pip install "pypdf>=6,<7"
py scripts/build.py
py -m unittest discover -s tests
node tests/qa.test.cjs
```

Node.js is needed only for the last command. The included browser evaluation passed **12 of 12 fixed examples**: eight supported questions with expected filenames and page numbers, plus four unsupported questions. Tests also check that the returned text is in the cited passage and the embedded PDFs match the originals. These results describe this small sample set. The optional semantic UI and its model download were not run end to end when packaging this release.

## Project files

| Path | Contents |
|---|---|
| index.html | Standalone browser demo, ready for static hosting |
| src/ | Browser interface and retrieval implementation |
| pdfs/ | Three original fictional policy PDFs, eight pages total |
| scripts/build.py | PDF extraction and standalone HTML builder |
| scripts/semantic.py, streamlit_app.py | Page-aware chunking, semantic search, upload interface |
| tests/ | Retrieval, citation and PDF-integrity checks |
| media/ | Client walkthrough and screenshot |
