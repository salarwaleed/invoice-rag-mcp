"""One-off script: generates sample_data/ test files for the extraction pipeline.

Run once with: .venv/Scripts/python.exe scripts/generate_sample_data.py
"""
import fitz  # PyMuPDF
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"

DIGITAL_PDF_TEXT = """ACME SUPPLIES CO.
Invoice

Invoice Number: INV-59027
Date: 2026-06-18
Bill To: Northbridge Contracting LLC

Description                Qty     Unit Price      Total
Copper wiring (50m)         30     $12.00          $360.00
Junction boxes              15     $6.00           $90.00

Subtotal: $450.00
Tax (10%): $45.00
Total Due: $495.00

Payment terms: Net 30 days.
"""

SCAN_TEXT = """ACME SUPPLIES CO.
Invoice

Invoice Number: INV-70481
Date: 2026-06-25
Bill To: Northbridge Contracting LLC

Description                Qty     Unit Price      Total
Safety helmets              25     $18.00          $450.00
First aid kits               5     $22.00          $110.00

Subtotal: $560.00
Tax (10%): $56.00
Total Due: $616.00

Payment terms: Net 30 days.
"""


def make_digital_pdf():
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 50), DIGITAL_PDF_TEXT, fontsize=11, fontname="helv")
    out_path = SAMPLE_DIR / "invoice_pdf_digital.pdf"
    doc.save(out_path)
    print(f"Wrote {out_path}")


def make_scanned_photo():
    img = Image.new("RGB", (900, 700), color="white")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 20)
    except OSError:
        font = ImageFont.load_default()
    draw.multiline_text((40, 40), SCAN_TEXT, fill="black", font=font, spacing=8)
    out_path = SAMPLE_DIR / "invoice_scan.png"
    img.save(out_path)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    make_digital_pdf()
    make_scanned_photo()
