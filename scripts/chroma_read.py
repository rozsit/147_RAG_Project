import chromadb

client = chromadb.PersistentClient(path="data/chroma_db")
collection = client.get_or_create_collection("chat_memory")

results = collection.get(
    include=["documents", "metadatas"]
)

for doc, meta in zip(results["documents"], results["metadatas"]):
    print(f"[{meta['date']}] {meta['role']}: {doc}")
    print("-" * 40)