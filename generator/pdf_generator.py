"""
PDF Generator using ReportLab
"""

from reportlab.lib.pagesizes import A4, LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.colors import HexColor
from dataclasses import dataclass
from xml.sax.saxutils import escape
import math
from typing import Optional, Tuple, List
import os


@dataclass(frozen=True)
class PDFTheme:
    """Portable built-in fonts and reusable document styling."""
    accent: str = '#2458a6'
    text: str = '#243142'
    title_size: int = 28
    body_size: int = 11


class PDFGenerator:
    """
    Generate formatted PDF documents with text, images, and styling.

    Example:
        >>> pdf = PDFGenerator("output/guide.pdf")
        >>> pdf.add_title("My Guide")
        >>> pdf.add_paragraph("Introduction text...")
        >>> pdf.save()
    """

    def __init__(
        self,
        output_path: str = "output.pdf",
        page_size: Tuple = A4,
        margins: Tuple = (54, 54, 54, 54),  # top, right, bottom, left
        theme: Optional[PDFTheme] = None,
        title: str = '',
        author: str = ''
    ):
        """
        Initialize PDF generator.

        Args:
            output_path: Output file path
            page_size: Page size tuple (width, height) or preset
            margins: Page margins (top, right, bottom, left) in points
        """
        dimensions = tuple(page_size) + tuple(margins)
        if (len(page_size) != 2 or len(margins) != 4 or
                any(isinstance(value, bool) or not isinstance(value, (int, float)) or
                    not math.isfinite(value) or value < 0 for value in dimensions) or
                page_size[0] <= margins[1] + margins[3] + 12 or
                page_size[1] <= margins[0] + margins[2] + 30):
            raise ValueError('Page dimensions and margins must leave a positive content area.')
        self.output_path = output_path
        self.page_size = page_size
        self.margins = margins
        self.elements: List = []
        self.theme = theme or PDFTheme()
        self.title, self.author = title, author
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        """Configure custom paragraph styles."""
        # Title style
        self.styles.add(ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=self.theme.title_size,
            leading=self.theme.title_size * 1.2,
            textColor=HexColor(self.theme.accent),
            spaceAfter=20,
            alignment=0
        ))

        # Chapter style
        self.styles.add(ParagraphStyle(
            'Chapter',
            parent=self.styles['Heading2'],
            fontSize=20,
            leading=25,
            textColor=HexColor(self.theme.accent),
            keepWithNext=True,
            spaceBefore=20,
            spaceAfter=15
        ))

        # Body style
        self.styles.add(ParagraphStyle(
            'CustomBody',
            parent=self.styles['Normal'],
            fontName='Helvetica',
            fontSize=self.theme.body_size,
            leading=self.theme.body_size * 1.5,
            textColor=HexColor(self.theme.text),
            alignment=0,
            spaceAfter=12
        ))

    def add_title(self, text: str):
        """Add a centered title."""
        self.elements.append(Paragraph(escape(text), self.styles['CustomTitle']))

    def add_chapter(self, text: str):
        """Add a chapter heading."""
        self.elements.append(Paragraph(escape(text), self.styles['Chapter']))

    def add_paragraph(self, text: str, *, trusted_markup: bool = False):
        """Add a body paragraph."""
        self.elements.append(Paragraph(text if trusted_markup else escape(text), self.styles['CustomBody']))

    def add_spacer(self, height: float = 0.25):
        """Add vertical space (in inches)."""
        self.elements.append(Spacer(1, height * inch))

    def add_image(
        self,
        image_path: str,
        width: Optional[float] = None,
        height: Optional[float] = None
    ):
        """
        Add an image to the document.

        Args:
            image_path: Path to image file
            width: Width in points (optional)
            height: Height in points (optional)
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")

        for value in (width, height):
            if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or
                    not math.isfinite(value) or value <= 0):
                raise ValueError('Image bounds must be finite positive dimensions.')
        img = Image(image_path)
        available_width = self.page_size[0] - self.margins[1] - self.margins[3] - 12
        available_height = self.page_size[1] - self.margins[0] - self.margins[2] - 30
        factors = [available_width / img.imageWidth, available_height / img.imageHeight]
        if width is not None: factors.append(width / img.imageWidth)
        if height is not None: factors.append(height / img.imageHeight)
        if width is None and height is None: factors.append(1)
        scale = min(factors)
        img.drawWidth, img.drawHeight = img.imageWidth * scale, img.imageHeight * scale

        self.elements.append(img)
        self.elements.append(Spacer(1, 0.25 * inch))

    def add_page_break(self):
        """Add a page break."""
        self.elements.append(PageBreak())

    def save(self, output_path: Optional[str] = None):
        """
        Build and save the PDF.

        Args:
            output_path: Override output path (optional)
        """
        path = output_path or self.output_path

        # Ensure output directory exists
        os.makedirs(os.path.dirname(path) or '.', exist_ok=True)

        doc = SimpleDocTemplate(
            path,
            pagesize=self.page_size,
            topMargin=self.margins[0],
            rightMargin=self.margins[1],
            bottomMargin=self.margins[2],
            leftMargin=self.margins[3],
            title=self.title,
            author=self.author
        )

        def footer(canvas, document):
            if self.margins[2] < 24:
                return
            canvas.saveState()
            canvas.setFont('Helvetica', 8)
            canvas.setFillColor(HexColor('#617084'))
            canvas.drawString(self.margins[3], self.margins[2] / 2, self.title[:80])
            canvas.drawRightString(self.page_size[0] - self.margins[1], self.margins[2] / 2, str(document.page))
            canvas.restoreState()
        doc.build(list(self.elements), onFirstPage=footer, onLaterPages=footer)
        print(f"PDF saved: {path}")
        return path


if __name__ == "__main__":
    # Demo
    pdf = PDFGenerator("output/demo.pdf")
    pdf.add_title("Demo Document")
    pdf.add_chapter("Chapter 1: Introduction")
    pdf.add_paragraph(
        "This is a demonstration of the PDF generator. "
        "It supports titles, chapters, paragraphs, images, and more."
    )
    pdf.add_paragraph(
        "You can customize fonts, sizes, margins, and alignment "
        "to create professional-looking documents."
    )
    pdf.add_page_break()
    pdf.add_chapter("Chapter 2: Features")
    pdf.add_paragraph("The generator supports multiple features for document creation.")
    pdf.save()
