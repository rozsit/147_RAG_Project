import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.memory.long_term import LongTermMemory

lt = LongTermMemory()
results = lt.collection.get(include=["metadatas"])

print(f"Összes bejegyzés: {lt.count()}")
print("-" * 40)

# List session_ids
session_ids = set()
for meta in results["metadatas"]:
    session_ids.add(meta.get("session_id", "ismeretlen"))

print("Session ID-k:")
for sid in session_ids:
    print(f"  {sid}")