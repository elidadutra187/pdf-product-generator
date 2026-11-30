import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageChops
from pypdf import PdfReader
from generator import PDFGenerator, CoverGenerator, PDFMerger


class GeneratorTests(unittest.TestCase):
    def test_long_cover_title_stays_inside_canvas(self):
        cover = CoverGenerator(width=400, height=600)
        cover.add_title('A practical fictional product guide for a small commerce team', font_size=48)
        background = Image.new('RGB', cover.image.size, cover.background_color)
        bounds = ImageChops.difference(cover.image, background).getbbox()
        self.assertIsNotNone(bounds)
        self.assertGreaterEqual(bounds[0], 20)
        self.assertLessEqual(bounds[2], 380)
        self.assertLess(bounds[3], 500)

    def test_images_keep_proportions_in_a_bounding_box(self):
        with tempfile.TemporaryDirectory() as folder:
            image = Path(folder) / 'wide.png'
            Image.new('RGB', (200, 100), 'blue').save(image)
            for options in ({'width':100}, {'height':50}, {'width':100,'height':100}):
                with self.subTest(options=options):
                    pdf = PDFGenerator()
                    pdf.add_image(str(image), **options)
                    placed = pdf.elements[0]
                    self.assertAlmostEqual(placed.drawWidth / placed.drawHeight, 2)
                    self.assertAlmostEqual(placed.drawWidth, 100)

    def test_paragraph_text_is_literal_by_default(self):
        pdf = PDFGenerator()
        text = '<img src="https://example.invalid/private.png"/>'
        pdf.add_paragraph(text)
        self.assertEqual(pdf.elements[0].getPlainText(), text)

    def test_dimensions_and_layout_are_validated(self):
        with self.assertRaises(ValueError): PDFGenerator(margins=(400,400,400,400))
        with tempfile.TemporaryDirectory() as folder:
            image = Path(folder)/'fixture.png'; Image.new('RGB',(100,100),'blue').save(image)
            for width in (0, -1, float('nan')):
                with self.assertRaises(ValueError): PDFGenerator().add_image(str(image), width=width)

    def test_document_can_be_saved_twice(self):
        with tempfile.TemporaryDirectory() as folder:
            pdf = PDFGenerator(str(Path(folder)/'a.pdf'))
            pdf.add_title('Fictional guide')
            pdf.save()
            pdf.save(str(Path(folder)/'b.pdf'))
            self.assertEqual(len(PdfReader(str(Path(folder)/'b.pdf')).pages), 1)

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
