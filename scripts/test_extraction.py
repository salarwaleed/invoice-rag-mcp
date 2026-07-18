import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from extraction.pipeline import extract

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"

files = [
    SAMPLE_DIR / "invoice_txt.txt",
    SAMPLE_DIR / "invoice_pdf_digital.pdf",
    SAMPLE_DIR / "invoice_scan.png",
]

for f in files:
    print(f"\n=== {f.name} ===")
    result = extract(f)
    print(result.model_dump_json(indent=2))
