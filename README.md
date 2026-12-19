![PDF Product Generator](profile-cover.svg)

# PDF Product Generator

[![Python tests](https://github.com/elidadutra187/pdf-product-generator/actions/workflows/python-tests.yml/badge.svg?branch=main)](https://github.com/elidadutra187/pdf-product-generator/actions/workflows/python-tests.yml)


A Python library for programmatic document creation, cover graphics and PDF merging. Designed for reusable content and product workflows.

## Preview a generated document

| Product guide · page one | Product guide · page two |
| --- | --- |
| ![Fictional generated product guide page one](examples/preview-1.png) | ![Fictional generated product guide page two](examples/preview-2.png) |

[View the generated PDF](examples/fictional-product-guide.pdf) · [Reproduce the example](examples/generate_catalog.py). These are synthetic fixtures, not screenshots from the commercial ELUNA Lab app.

**Verification evidence** (18 December 2026): [Python tests — passed in verified run](https://github.com/elidadutra187/pdf-product-generator/actions/runs/46422838040). This links a completed historical check, not a promise of current or production test coverage. [Current workflow runs](https://github.com/elidadutra187/pdf-product-generator/actions).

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

## Reusable theme and a complete example

```python
from generator import PDFGenerator, PDFTheme

theme = PDFTheme(accent="#2458a6", text="#243142", title_size=28, body_size=11)
pdf = PDFGenerator("output/catalog.pdf", theme=theme,
                   title="Product guide", author="Your organization")
pdf.add_title("Your collection")
pdf.add_paragraph("Product text is literal by default, including < and >.")
pdf.add_image("authorized-local-image.png", width=400, height=240)
pdf.save()
```

Image dimensions are bounding limits: the original aspect ratio is preserved even when both are supplied. Images also fit the available page frame. Explicit dimensions must be positive and finite. Page size and margins must leave space for content. Titles, body typography, accent colors and page footers share the theme. Saving the same document twice preserves its content.

Paragraphs, titles and chapters escape markup by default. `add_paragraph(text, trusted_markup=True)` enables ReportLab's paragraph markup only for trusted author-controlled content. Never use that flag for customer input: markup can include external image/file references. `add_image` accepts existing local files; no remote image retrieval is implemented.

Generate the complete fictional example:

```bash
python examples/generate_catalog.py
```

- [Generated PDF](examples/fictional-product-guide.pdf) - two pages, fictional products and explicit demonstration metadata.
- [Page one preview](examples/preview-1.png) and [page two preview](examples/preview-2.png).
- [Generated cover](examples/fictional-cover.png), with wrapped, fitted text.

The illustration and text are original synthetic fixtures. The script reproduces the PDF, cover and illustration without an API or store connection. Preview PNGs were rendered separately from the saved PDF for visual verification; rendering is not a runtime dependency of the generator. ReportLab's built-in Helvetica fonts avoid redistributing font files. The cover uses system Arial where available and Pillow's sized default fallback elsewhere.

Six tests cover PDF/cover/merge output, image ratios, layout validation, literal paragraph handling, repeated save and long cover-title fitting. Validation used Pillow 13.0.0, ReportLab 5.1.2 and pypdf 7.2.0. The library does not orchestrate paid APIs or publish catalogs to a commerce platform. Input files still require appropriate rights and privacy review; the PDF parser/merger is not an untrusted-file sandbox. See [LICENSE](LICENSE).
