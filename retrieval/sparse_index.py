import re
from rank_bm25 import BM25Okapi


def tokenize(text: str) -> list[str]:
    """Word-boundary tokenizer: strips punctuation stuck to a word (the
    colon in 'INV-70481:') while keeping internal hyphens (so 'INV-70481'
    stays one token, not split into 'inv' and '70481')."""
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())


class SparseIndex:
    """BM25-backed sparse (keyword) search. No meaning involved — just
    counts matching words between the query and each chunk."""

    def __init__(self):
        self.chunks: list[dict] = []
        self.bm25: BM25Okapi | None = None

    def add(self, chunks: list[dict]) -> None:
        self.chunks.extend(chunks)
        tokenized = [tokenize(c["text"]) for c in self.chunks]
        self.bm25 = BM25Okapi(tokenized)

    def search(self, query: str, n: int = 10) -> list[str]:
        scores = self.bm25.get_scores(tokenize(query))
        ranked = sorted(zip(self.chunks, scores), key=lambda pair: pair[1], reverse=True)
        return [c["id"] for c, _ in ranked[:n]]
