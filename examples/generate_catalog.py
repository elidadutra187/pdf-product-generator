"""Reproduce a fictional product guide and its preview; no external requests."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image, ImageDraw
from generator import PDFGenerator, PDFTheme, CoverGenerator

ROOT = Path(__file__).resolve().parent


def main():
    photo = Image.new('RGB', (1200, 600), '#e9eff7')
    draw = ImageDraw.Draw(photo)
    draw.rounded_rectangle((100, 110, 440, 490), radius=35, fill='#255db2')
    draw.ellipse((170, 200, 370, 400), fill='#adc9f5')
    draw.rounded_rectangle((570, 170, 1080, 430), radius=30, fill='#273344')
    draw.line((640, 300, 1000, 300), fill='#e5eeff', width=15)
    photo.save(ROOT/'fictional-products.png')
    pdf = PDFGenerator(str(ROOT/'fictional-product-guide.pdf'), theme=PDFTheme(),
                       title='Fictional product guide', author='ElunaLab - demonstration')
    pdf.add_title('A small catalog. A clear story.')
    pdf.add_paragraph('A reproducible product guide for a fictional commerce team. All products, descriptions and images in this document are synthetic examples.')
    pdf.add_image(str(ROOT/'fictional-products.png'), width=460, height=240)
    pdf.add_chapter('01 / Everyday collection')
    pdf.add_paragraph('Two simple objects illustrate an editorial product layout. The wide illustration keeps its original 2:1 ratio inside a 460 x 240 point bounding box.')
    pdf.add_paragraph('DEMO-001 - Blue storage container. Example description for an imaginary product. No commercial specification or price is implied.')
    pdf.add_paragraph('DEMO-002 - Graphite desk organizer. Example description showing a second fictional catalog entry.')
    pdf.add_page_break()
    pdf.add_title('Reusable by design')
    pdf.add_chapter('02 / A template, with boundaries')
    pdf.add_paragraph('PDFTheme controls the accent, body color and text sizes. Built-in Helvetica fonts keep the example portable. Images fit their boxes without distortion; paragraphs are literal text by default.')
    pdf.add_paragraph('This sample is a library demonstration. It does not access a store, generate billing, retrieve remote images or publish customer data. The catalog content can be replaced with data you are authorized to use.')
    pdf.add_chapter('Reproduction')
    pdf.add_paragraph('Run python examples/generate_catalog.py from the repository after installing requirements.txt. The same script regenerates the PDF, cover and illustration.')
    pdf.save()
    cover = CoverGenerator(800, 1200, background_color='#172333')
    cover.add_title('Fictional product guide', font_size=64)
    cover.add_decorative_line(color='#79b4ff', width=250)
    cover.add_subtitle('A reusable document template', font_size=28)
    cover.add_author('ELUNA LAB / DEMONSTRATION', font_size=22)
    cover.save(str(ROOT/'fictional-cover.png'))


if __name__ == '__main__': main()
