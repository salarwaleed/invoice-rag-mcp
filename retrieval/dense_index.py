import chromadb
from google import genai
from extraction.gemini_client import retry_on_overload


class DenseIndex:
    """ChromaDB-backed dense (meaning) search. Embeds each chunk with Gemini,
    stores the vectors, and finds nearest neighbors to a query embedding."""

    def __init__(self, client: genai.Client, path: str = "chroma_db"):
        self.client = client
        chroma = chromadb.PersistentClient(path=path)
        self.collection = chroma.get_or_create_collection("invoice_chunks")

    @retry_on_overload
    def _embed(self, text: str) -> list[float]:
        resp = self.client.models.embed_content(model="gemini-embedding-001", contents=text)
        return resp.embeddings[0].values

    def add(self, chunks: list[dict]) -> None:
        self.collection.upsert(
            ids=[c["id"] for c in chunks],
            documents=[c["text"] for c in chunks],
            embeddings=[self._embed(c["text"]) for c in chunks],
        )

    def search(self, query: str, n: int = 10) -> list[str]:
        results = self.collection.query(query_embeddings=[self._embed(query)], n_results=n)
        return results["ids"][0]
