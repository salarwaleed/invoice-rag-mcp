from .dense_index import DenseIndex
from .sparse_index import SparseIndex
from .fusion import reciprocal_rank_fusion


class HybridRetriever:
    def __init__(self, dense: DenseIndex, sparse: SparseIndex, chunk_lookup: dict[str, str]):
        self.dense = dense
        self.sparse = sparse
        self.chunk_lookup = chunk_lookup

    def search(self, query: str, n: int = 5) -> list[dict]:
        dense_ids = self.dense.search(query, n=10)
        sparse_ids = self.sparse.search(query, n=10)
        merged_ids = reciprocal_rank_fusion([dense_ids, sparse_ids])[:n]
        return [{"id": cid, "text": self.chunk_lookup[cid]} for cid in merged_ids]
