# tests/test_cache.py
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

import time
from src.config import EMBEDDER_CACHE_PATH

# Cache file exist?
print(f"Cache fájl létezik: {os.path.exists(EMBEDDER_CACHE_PATH)}")
print(f"Cache meta létezik: {os.path.exists(EMBEDDER_CACHE_PATH + '.meta')}")

if os.path.exists(EMBEDDER_CACHE_PATH):
    size = os.path.getsize(EMBEDDER_CACHE_PATH) / (1024 * 1024)
    print(f"Cache mérete: {size:.1f} MB")

if os.path.exists(EMBEDDER_CACHE_PATH + ".meta"):
    with open(EMBEDDER_CACHE_PATH + ".meta", "r") as f:
        print(f"Cache modell neve: {f.read().strip()}")

# Loading time measurement
print("\nEmbedder betöltése...")
start = time.time()

from src.rag.embedder import Embedder
embedder = Embedder()

elapsed = time.time() - start
print(f"Betöltési idő: {elapsed:.3f}s")