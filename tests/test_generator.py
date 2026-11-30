import tempfile
import unittest
from pathlib import Path
from PIL import Image
from pypdf import PdfReader
from generator import PDFGenerator, CoverGenerator, PDFMerger


class GeneratorTests(unittest.TestCase):
    def test_document_cover_and_merge(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            document = root / "demo.pdf"
            pdf = PDFGenerator(str(document))
            pdf.add_title("Demo")
            pdf.add_paragraph("Synthetic content.")
            pdf.save()
            self.assertEqual(len(PdfReader(str(document)).pages), 1)
            cover = CoverGenerator(width=400, height=600)
            cover.add_title("Demo")
            image_path = root / "cover.png"
            cover.save(str(image_path))
            with Image.open(image_path) as image:
                self.assertEqual(image.size, (400, 600))
            merger = PDFMerger()
            merger.add(str(document))
            merger.add(str(document))
            merged = root / "merged.pdf"
            merger.save(str(merged))
            self.assertEqual(len(PdfReader(str(merged)).pages), 2)


if __name__ == "__main__":
    unittest.main()
