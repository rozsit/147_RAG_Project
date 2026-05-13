import sys
import os
from datetime import datetime


def split_text(text: str, max_chars: int = 500, min_chars: int = 100) -> list[str]:
    """
    Combined text splitting:
    1. split along paragraphs
    2. if too long → split by sentence
    3. if too short → merge with the next
    """
    # Splitting along paragraphs
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

    chunks = []
    buffer = ""

    for para in paragraphs:
        # If the paragraph is too long → break it into sentences
        if len(para) > max_chars:
            # first save the buffer if there is one
            if buffer:
                chunks.append(buffer.strip())
                buffer = ""

            # Sentence-by-sentence segmentation
            sentences = _split_sentences(para)
            current = ""
            for sentence in sentences:
                if len(current) + len(sentence) <= max_chars:
                    current += sentence + " "
                else:
                    if current.strip():
                        chunks.append(current.strip())
                    current = sentence + " "
            if current.strip():
                chunks.append(current.strip())

        # If the paragraph is too short → merge it with the next one
        elif len(para) < min_chars:
            buffer += para + " "
            # if the buffer is already long enough → save it
            if len(buffer) >= min_chars:
                chunks.append(buffer.strip())
                buffer = ""

        # Normal-sized paragraph
        else:
            if buffer:
                chunks.append(buffer.strip())
                buffer = ""
            chunks.append(para)

    # Save remaining buffer
    if buffer.strip():
        chunks.append(buffer.strip())

    return chunks


def _split_sentences(text: str) -> list[str]:
    """Split text into sentences"""
    import re
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in sentences if s.strip()]


def import_txt(filepath: str, source_name: str = None):
    """
    Read a TXT file and save it to ChromaDB
    """
    if not os.path.exists(filepath):
        print(f"[Hiba] Fájl nem található: {filepath}")
        return
    
    if source_name is None:
        source_name = os.path.basename(filepath)

    print(f"\n[Import] Fájl: {filepath}")
    print(f"[Import] Forrás neve: {source_name}")

    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()

    print(f"[Import] Szöveg hossza: {len(text)} karakter")

    # Chunks
    chunks = split_text(text)
    print(f"[Import] Chunk-ok száma: {len(chunks)}")

    print("[Import] Embedding modell betöltése...")
    from src.rag.embedder import Embedder
    embedder = Embedder()

    print("[Import] ChromaDB kapcsolat...")
    from src.memory.long_term import LongTermMemory
    long_term = LongTermMemory()

    print(f"[Import] Jelenlegi bejegyzések: {long_term.count()}")
    print("[Import] Mentés folyamatban...")

    # Save chunks
    success = 0
    for i, chunk in enumerate(chunks, 1):
        try:
            embedding = embedder.embed(chunk)
            long_term.save(
                text=chunk,
                embedding=embedding,
                role="document",
                session_id=f"import_{source_name}"
            )
            success += 1
            print(f"  [{i}/{len(chunks)}] ✓ {chunk[:60]}...")

        except Exception as e:
            print(f"  [{i}/{len(chunks)}] ✗ Hiba: {e}")

    print(f"\n[Import] Kész!")
    print(f"[Import] Sikeresen mentve: {success}/{len(chunks)} chunk")
    print(f"[Import] Összes bejegyzés most: {long_term.count()}")


def main():
    if len(sys.argv) < 2:
        print("Használat: python import_txt.py <fájl.txt> [forrás_neve]")
        print("Példa:     python import_txt.py tudasbazis.txt 'Tudásbázis'")
        return

    filepath = sys.argv[1]
    source_name = sys.argv[2] if len(sys.argv) > 2 else None

    import_txt(filepath, source_name)


if __name__ == "__main__":
    main()