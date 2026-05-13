import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

@pytest.fixture
def short_term():
    """Short Term Memory sample for tests"""
    from src.memory.short_term import ShortTermMemory
    return ShortTermMemory()


@pytest.fixture
def long_term_test(tmp_path):
    """LongTermMemory instance with temporary folder"""
    import chromadb
    from src.memory.long_term import LongTermMemory
    client = chromadb.PersistentClient(path=str(tmp_path))
    lt = LongTermMemory.__new__(LongTermMemory)
    lt.client = client
    lt.collection = client.get_or_create_collection(
        name="test_memory",
        metadata={"hnsw:space": "cosine"}
    )
    return lt


@pytest.fixture
def embedder():
    """Embedder instance for tests"""
    from src.rag.embedder import Embedder
    return Embedder()


@pytest.fixture
def sample_embedding():
    """Test vector – avoid having to load the model for every test"""
    return [0.1] * 384