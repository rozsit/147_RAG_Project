from src.rag.embedder import Embedder
from src.memory.long_term import LongTermMemory
from src.config import TOP_K_RESULTS, MIN_RELEVANCE_SCORE


class Retriever:
    def __init__(self, embedder: Embedder, long_term: LongTermMemory):
        self.embedder = embedder
        self.long_term = long_term

    def get_context(self, query: str) -> str:
        embedding = self.embedder.embed(query)
        results = self.long_term.search(
            embedding=embedding,
            top_k=TOP_K_RESULTS,
            min_score=MIN_RELEVANCE_SCORE
        )
        if not results:
            return ""
        return self._format_context(results)

    def get_context_with_meta(self, query: str) -> tuple[str, list[dict]]:
        embedding = self.embedder.embed(query)
        results = self.long_term.search(
            embedding=embedding,
            top_k=TOP_K_RESULTS,
            min_score=MIN_RELEVANCE_SCORE
        )
        if not results:
            return "", []
        return self._format_context(results), results

    def _format_context(self, results: list[dict]) -> str:
        lines = ["Releváns korábbi beszélgetések:"]
        lines.append("-" * 40)
        for i, result in enumerate(results, 1):
            role_label = "Felhasználó" if result["role"] == "user" else "Asszisztens"
            lines.append(
                f"[{i}] ({result['date']}) {role_label}: {result['text']}"
                f"  [relevancia: {result['score']}]"
            )
        lines.append("-" * 40)
        return "\n".join(lines)
