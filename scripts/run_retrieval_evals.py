import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from extraction.gemini_client import get_client
from retrieval.ingest import build_retriever
from evals.golden_dataset import GOLDEN_QUERIES
from evals.retrieval_metrics import precision_recall

client = get_client()
retriever = build_retriever(client)

print(f"{'Query':<55} {'Precision':>10} {'Recall':>10}")
for case in GOLDEN_QUERIES:
    results = retriever.search(case["query"], n=3)
    retrieved_ids = [r["id"] for r in results]
    precision, recall = precision_recall(retrieved_ids, case["relevant_ids"])
    print(f"{case['query']:<55} {precision:>9.0%} {recall:>9.0%}")
