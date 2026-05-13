from sentence_transformers import SentenceTransformer
from src.config import EMBEDDING_MODEL


class Embedder:
    def __init__(self):
        print("[Embedder] Modell betöltése...")
        self.model = SentenceTransformer(EMBEDDING_MODEL)
        print("[Embedder] Modell betöltve.")

    def embed(self, text: str) -> list[float]:
        vector = self.model.encode(text, convert_to_numpy=True)
        return vector.tolist()

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        vectors = self.model.encode(texts, convert_to_numpy=True)
        return vectors.tolist()
