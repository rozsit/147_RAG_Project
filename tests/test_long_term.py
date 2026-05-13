import sys
import os
import pytest
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# FIXTURES
@pytest.fixture
def lt(tmp_path):
    """LongTermMemory instance with temporary database"""
    import chromadb
    from src.memory.long_term import LongTermMemory

    client = chromadb.PersistentClient(path=str(tmp_path))
    instance = LongTermMemory.__new__(LongTermMemory)
    instance.client = client
    instance.collection = client.get_or_create_collection(
        name="test_memory",
        metadata={"hnsw:space": "cosine"}
    )
    return instance


@pytest.fixture
def sample_embedding():
    """Sample vector for testing – avoids loading the model"""
    return [0.1] * 384


@pytest.fixture
def sample_embedding_similar():
    """Similar vector to sample_embedding"""
    return [0.11] * 384


@pytest.fixture
def sample_embedding_different():
    """Different vector from sample_embedding"""
    return [-0.9] * 384


# BASIC FUNCTIONALITY
def test_save_and_count(lt, sample_embedding):
    """Save a message and verify count increases"""
    assert lt.count() == 0

    lt.save(
        text="Teszt üzenet",
        embedding=sample_embedding,
        role="user",
        session_id="test_session"
    )

    assert lt.count() == 1


def test_save_multiple(lt, sample_embedding):
    """Save multiple messages and verify count"""
    for i in range(5):
        lt.save(
            text=f"Üzenet {i}",
            embedding=sample_embedding,
            role="user",
            session_id="test_session"
        )

    assert lt.count() == 5


def test_save_different_roles(lt, sample_embedding):
    """Save messages with different roles"""
    lt.save("user üzenet", sample_embedding, "user", "session1")
    lt.save("assistant válasz", sample_embedding, "assistant", "session1")
    lt.save("dokumentum", sample_embedding, "document", "session1")

    assert lt.count() == 3


# SEARCH FUNCTIONALITY
def test_search_returns_results(lt, sample_embedding):
    """Search returns results when matching entries exist"""
    lt.save("pizza vacsorára", sample_embedding, "user", "session1")

    results = lt.search(
        embedding=sample_embedding,
        top_k=3,
        min_score=0.0
    )

    assert len(results) > 0


def test_search_empty_db(lt, sample_embedding):
    """Search returns empty list when database is empty"""
    results = lt.search(
        embedding=sample_embedding,
        top_k=3,
        min_score=0.5
    )

    assert results == []


def test_search_min_score_filter(lt, sample_embedding, sample_embedding_different):
    """Filter out results below minimum relevance score"""
    # save with very different embedding
    lt.save(
        text="teljesen más téma",
        embedding=sample_embedding_different,
        role="user",
        session_id="session1"
    )

    results = lt.search(
        embedding=sample_embedding,
        top_k=3,
        min_score=0.9  # very strict filter
    )

    assert len(results) == 0


def test_search_top_k_limit(lt, sample_embedding):
    """Return at most top_k results"""
    for i in range(10):
        lt.save(f"Üzenet {i}", sample_embedding, "user", "session1")

    results = lt.search(
        embedding=sample_embedding,
        top_k=3,
        min_score=0.0
    )

    assert len(results) <= 3


def test_search_result_structure(lt, sample_embedding):
    """Search results contain required fields"""
    lt.save("Teszt üzenet", sample_embedding, "user", "session1")

    results = lt.search(
        embedding=sample_embedding,
        top_k=1,
        min_score=0.0
    )

    assert len(results) > 0
    result = results[0]
    assert "text" in result
    assert "role" in result
    assert "date" in result
    assert "score" in result


def test_search_similar_higher_score(lt, sample_embedding):
    """Similar embeddings should have higher score than different ones"""
    similar = [0.11] * 384
    different = [0.0] * 383 + [1.0]  # mostly zeros, one different

    lt.save("hasonló üzenet", similar, "user", "session1")
    lt.save("különböző üzenet", different, "user", "session1")

    results = lt.search(
        embedding=sample_embedding,
        top_k=2,
        min_score=-1.0
    )

    assert len(results) == 2
    assert results[0]["text"] == "hasonló üzenet"
    assert results[0]["score"] > results[1]["score"]


# SESSION MANAGEMENT
def test_delete_session(lt, sample_embedding):
    """Delete all entries for a specific session"""
    lt.save("session1 üzenet", sample_embedding, "user", "session1")
    lt.save("session2 üzenet", sample_embedding, "user", "session2")

    assert lt.count() == 2

    lt.delete_session("session1")

    assert lt.count() == 1


def test_delete_nonexistent_session(lt, sample_embedding):
    """Deleting a non-existent session should not raise"""
    lt.save("üzenet", sample_embedding, "user", "session1")

    lt.delete_session("nem_letezik")  # should not raise

    assert lt.count() == 1


def test_delete_session_keeps_others(lt, sample_embedding):
    """Deleting one session should not affect others"""
    for i in range(3):
        lt.save(f"session1 üzenet {i}", sample_embedding, "user", "session1")
    for i in range(3):
        lt.save(f"session2 üzenet {i}", sample_embedding, "user", "session2")

    lt.delete_session("session1")

    assert lt.count() == 3


# CLEANUP
def test_delete_old_entries(tmp_path):
    """Delete entries older than MAX_AGE_DAYS"""
    import chromadb
    from unittest.mock import patch
    from src.memory.long_term import LongTermMemory

    client = chromadb.PersistentClient(path=str(tmp_path))
    instance = LongTermMemory.__new__(LongTermMemory)
    instance.client = client
    instance.collection = client.get_or_create_collection(
        name="test_memory",
        metadata={"hnsw:space": "cosine"}
    )

    # save old entry manually with old timestamp
    old_timestamp = int(time.time()) - (40 * 24 * 3600)  # 40 days ago
    instance.collection.add(
        ids=["old_entry"],
        embeddings=[[0.1] * 384],
        documents=["régi bejegyzés"],
        metadatas=[{
            "role": "user",
            "session_id": "old_session",
            "timestamp": old_timestamp,
            "date": "2020-01-01 00:00:00"
        }]
    )

    assert instance.count() == 1

    # mock MAX_AGE_DAYS to 30 days so 40 day old entry gets deleted
    with patch("src.memory.long_term.MAX_AGE_DAYS", 30):
        instance._delete_old_entries()

    assert instance.count() == 0


def test_enforce_max_entries(tmp_path):
    """Delete oldest entries when MAX_ENTRIES is exceeded"""
    import chromadb
    from src.memory.long_term import LongTermMemory
    from src.config import MAX_ENTRIES

    client = chromadb.PersistentClient(path=str(tmp_path))
    instance = LongTermMemory.__new__(LongTermMemory)
    instance.client = client
    instance.collection = client.get_or_create_collection(
        name="test_memory",
        metadata={"hnsw:space": "cosine"}
    )

    # save MAX_ENTRIES + 10 entries
    for i in range(MAX_ENTRIES + 10):
        instance.collection.add(
            ids=[f"entry_{i}"],
            embeddings=[[0.1] * 384],
            documents=[f"üzenet {i}"],
            metadatas=[{
                "role": "user",
                "session_id": "session1",
                "timestamp": int(time.time()) + i,
                "date": "2024-01-01 00:00:00"
            }]
        )

    instance._enforce_max_entries()

    assert instance.count() <= MAX_ENTRIES


# EDGE CASES
def test_save_empty_text(lt, sample_embedding):
    """Save and retrieve empty text"""
    lt.save("", sample_embedding, "user", "session1")
    assert lt.count() == 1


def test_save_long_text(lt, sample_embedding):
    """Save and retrieve very long text"""
    long_text = "a" * 10000
    lt.save(long_text, sample_embedding, "user", "session1")
    assert lt.count() == 1


def test_save_special_characters(lt, sample_embedding):
    """Save and retrieve special characters and accented letters"""
    text = "Árvíztűrő tükörfúrógép! @#$%^&*()"
    lt.save(text, sample_embedding, "user", "session1")

    results = lt.search(
        embedding=sample_embedding,
        top_k=1,
        min_score=0.0
    )

    assert results[0]["text"] == text


def test_count_after_multiple_operations(lt, sample_embedding):
    """Count remains accurate after multiple save and delete operations"""
    lt.save("üzenet 1", sample_embedding, "user", "session1")
    lt.save("üzenet 2", sample_embedding, "user", "session2")
    lt.save("üzenet 3", sample_embedding, "user", "session3")

    assert lt.count() == 3

    lt.delete_session("session1")
    assert lt.count() == 2

    lt.save("üzenet 4", sample_embedding, "user", "session4")
    assert lt.count() == 3