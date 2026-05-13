import chromadb
import time
from datetime import datetime
from src.config import (
    CHROMA_PATH,
    COLLECTION_NAME,
    MAX_ENTRIES,
    MAX_AGE_DAYS
)


class LongTermMemory:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_PATH)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )
        self._cleanup()

    def save(self, text: str, embedding: list, role: str, session_id: str):
        entry_id = f"{session_id}_{int(time.time() * 1000)}"
        self.collection.add(
            ids=[entry_id],
            embeddings=[embedding],
            documents=[text],
            metadatas=[{
                "role": role,
                "session_id": session_id,
                "timestamp": int(time.time()),
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }]
        )

    def search(self, embedding: list, top_k: int, min_score: float) -> list[dict]:
        count = self.collection.count()
        if count == 0:
            return []
        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=min(top_k, count),
            include=["documents", "metadatas", "distances"]
        )
        relevant = []
        for doc, meta, distance in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):
            similarity = 1 - distance
            if similarity >= min_score:
                relevant.append({
                    "text": doc,
                    "role": meta["role"],
                    "date": meta["date"],
                    "score": round(similarity, 3)
                })
        return relevant

    def _cleanup(self):
        self._delete_old_entries()
        self._enforce_max_entries()

    def _delete_old_entries(self):
        count = self.collection.count()
        if count == 0:
            return
        cutoff = int(time.time()) - (MAX_AGE_DAYS * 24 * 3600)
        results = self.collection.get(include=["metadatas"])
        old_ids = [
            entry_id
            for entry_id, meta in zip(results["ids"], results["metadatas"])
            if meta.get("timestamp", 0) < cutoff
        ]
        if old_ids:
            self.collection.delete(ids=old_ids)
            print(f"[Memory] {len(old_ids)} régi bejegyzés törölve.")

    def _enforce_max_entries(self):
        count = self.collection.count()
        if count <= MAX_ENTRIES:
            return
        results = self.collection.get(include=["metadatas"])
        entries = sorted(
            zip(results["ids"], results["metadatas"]),
            key=lambda x: x[1].get("timestamp", 0)
        )
        to_delete = count - MAX_ENTRIES
        old_ids = [entry_id for entry_id, _ in entries[:to_delete]]
        self.collection.delete(ids=old_ids)
        print(f"[Memory] {len(old_ids)} bejegyzés törölve (limit túllépés).")

    def count(self) -> int:
        return self.collection.count()

    def delete_session(self, session_id: str):
        results = self.collection.get(include=["metadatas"])
        session_ids = [
            entry_id
            for entry_id, meta in zip(results["ids"], results["metadatas"])
            if meta.get("session_id") == session_id
        ]
        if session_ids:
            self.collection.delete(ids=session_ids)
            print(f"[Memory] Session törölve: {session_id}")
