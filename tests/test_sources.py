import base64
import json
import re
import unittest
from pathlib import Path

from pypdf import PdfReader
from scripts.semantic import extract_chunks

ROOT = Path(__file__).resolve().parents[1]


class Sources(unittest.TestCase):
    def test_page_and_file_integrity(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        docs = json.loads(re.search(r"const documents = (\[.*\]);\n", html).group(1))
        for doc in docs:
            path = ROOT / "pdfs" / doc["name"]
            self.assertEqual(base64.b64decode(doc["data"]), path.read_bytes())
            reader = PdfReader(path)
            for entry in doc["pages"]:
                source = " ".join(reader.pages[entry["page"] - 1].extract_text().split())
                for passage in entry["passages"]:
                    self.assertIn(passage, source)
            chunks = list(extract_chunks(path.read_bytes()))
            self.assertEqual({n for n, _ in chunks}, set(range(1, len(reader.pages) + 1)))
            for n, passage in chunks:
                self.assertIn(passage, " ".join(reader.pages[n - 1].extract_text().split()))
