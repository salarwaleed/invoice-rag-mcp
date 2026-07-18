from pathlib import Path
from google import genai
from extraction.pipeline import extract
from .chunker import invoice_to_chunks
from .dense_index import DenseIndex
from .sparse_index import SparseIndex
from .hybrid import HybridRetriever

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"
SAMPLE_FILES = ["invoice_txt.txt", "invoice_pdf_digital.pdf", "invoice_scan.png"]


def build_retriever(client: genai.Client) -> HybridRetriever:
    dense = DenseIndex(client)
    sparse = SparseIndex()
    chunk_lookup: dict[str, str] = {}

    for fname in SAMPLE_FILES:
        invoice = extract(SAMPLE_DIR / fname)
        chunks = invoice_to_chunks(invoice, source_file=fname)
        dense.add(chunks)
        sparse.add(chunks)
        chunk_lookup.update({c["id"]: c["text"] for c in chunks})

    return HybridRetriever(dense, sparse, chunk_lookup)
