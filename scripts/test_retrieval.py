import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from extraction.gemini_client import get_client
from retrieval.ingest import build_retriever

client = get_client()
retriever = build_retriever(client)

queries = [
    "invoice INV-70481",  # exact code -> should favor sparse/BM25
    "what did we buy to protect worker safety on site",  # paraphrase -> should favor dense
]

for q in queries:
    print(f"\n=== Query: {q!r} ===")
    for r in retriever.search(q, n=3):
        print(f"  [{r['id']}] {r['text']}")
