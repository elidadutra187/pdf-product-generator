# PDF Product Generator

A Python library for programmatic document creation, cover graphics and PDF merging. Designed for reusable content and product workflows.

## Quick start

```bash
git clone https://github.com/elidadutra187/pdf-product-generator.git
cd pdf-product-generator
python -m venv .venv
# Activate the environment for your operating system.
python -m pip install -r requirements.txt
python -m generator.pdf_generator
python -m generator.covers
```

The demo modules write a sample PDF and cover PNG to `output/`.

## API example

```python
from generator import PDFGenerator, CoverGenerator, PDFMerger

pdf = PDFGenerator("output/guide.pdf")
pdf.add_title("Product guide")
pdf.add_paragraph("Example content with no customer information.")
pdf.save()

cover = CoverGenerator(width=800, height=1200)
cover.add_title("Product guide")
cover.save("output/cover.png")

merger = PDFMerger()
merger.add("output/guide.pdf")
merger.save("output/complete.pdf")
```

## Structure

- `generator/pdf_generator.py`: ReportLab document creation
- `generator/covers.py`: Pillow cover rendering
- `generator/merger.py`: pypdf page merging
- `tests/test_generator.py`: temporary-file smoke tests

## Verification

```bash
python -m unittest discover -s tests -v
```

The current version is a library and sample generator; batch orchestration and a reusable template catalog are not yet implemented. See [LICENSE](LICENSE).
