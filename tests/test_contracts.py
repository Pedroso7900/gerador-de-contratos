import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from docx import Document

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from contracts import DEMO, normalize, validate
from docx_export import generate, replace
from pdf_export import simple_pdf
from storage import MODEL, Storage


class Contracts(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.db = Storage(self.root)
        self.data = dict(DEMO, empresa="VCE", veiculo="Escavadeira EC220")

    def test_catalog(self):
        for r in self.db.vehicles():
            self.db.remove("vehicles", r["id"])
        self.assertFalse(Storage(self.root).vehicles())
        self.db.add("Nova", "Modelo 1")
        self.assertEqual(Storage(self.root).vehicles()[0]["model"], "Modelo 1")

    def test_validation(self):
        self.assertEqual(normalize(self.data)["valor"], "450.000,00")
        self.assertEqual(
            normalize(dict(self.data, valor="1234.56"))["valor"], "1.234,56"
        )
        for key, value in [
            ("comprador", " "),
            ("juros", "-1"),
            ("valor", "0"),
            ("data", "31/02/2026"),
            ("carencia", "61"),
            ("prazo", "0"),
        ]:
            self.assertIn(key, validate(dict(self.data, **{key: value})))

    def test_runs(self):
        doc = Document()
        p = doc.add_paragraph()
        p.add_run("Nome: {{{com").bold = True
        p.add_run("prador}}} / {{{comprador}}}").italic = True
        doc.sections[0].header.paragraphs[0].text = "{{{comprador}}}"
        doc.sections[0].footer.paragraphs[0].text = "{{{ comprador }}}"
        doc.add_table(1, 1).cell(0, 0).text = "{{{Comprador}}}"
        replace(doc, {"comprador": "João & Ana"})
        self.assertEqual(p.text, "Nome: João & Ana / João & Ana")
        self.assertTrue(p.runs[0].bold)
        for part in (
            doc.sections[0].header,
            doc.sections[0].footer,
            doc.tables[0].cell(0, 0),
        ):
            self.assertEqual(part.paragraphs[0].text, "João & Ana")

    def test_external(self):
        path = self.root / "outro modelo.docx"
        doc = Document()
        doc.add_paragraph("Exemplo {{{comprador}}} / {{{veiculo}}}")
        doc.save(path)
        self.db.set("template", path)
        self.db.set("output", self.root / "destino")
        word, pdf, _ = generate(Storage(self.root), self.data)
        self.assertEqual(word.parent, self.root / "destino")
        self.assertIn("Marina", Document(word).paragraphs[0].text)
        self.assertEqual(str(path), self.db.history()[0]["template"])
        self.assertTrue(pdf.read_bytes().startswith(b"%PDF"))

    def test_demo(self):
        before = MODEL.read_bytes()
        w, p, _ = generate(self.db, self.data)
        self.assertEqual(before, MODEL.read_bytes())
        self.assertEqual(Document(w).tables[0].cell(0, 1).text, "R$ 450.000,00")
        self.assertEqual(str(w), self.db.history()[0]["docx"])
        self.assertEqual(str(p), self.db.history()[0]["pdf"])
        simple_pdf(w, self.root / "simple.pdf")
        self.db.remove("contracts", self.db.history()[0]["id"])
        self.assertTrue(w.exists() and p.exists())

    def test_invalid(self):
        for txt in ("{{{desconhecido}}}", "sem campos", "{{{comprador}}"):
            doc = Document()
            doc.add_paragraph(txt)
            with self.assertRaises(ValueError):
                replace(doc)

    def test_rollback(self):
        for method in ("docx_export.convert", "storage.Storage.save"):
            with patch(method, side_effect=OSError), self.assertRaises(OSError):
                generate(self.db, self.data)
            self.assertFalse(self.db.history())
            self.assertFalse(list(self.db.settings()[1].iterdir()))
