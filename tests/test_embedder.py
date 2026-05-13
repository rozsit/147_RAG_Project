import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# FIXTURES
@pytest.fixture(scope="module")
def embedder():
    """Embedder instance – loaded once for all tests in this module"""
    from src.rag.embedder import Embedder
    return Embedder()


# BASIC FUNCTIONALITY
def test_embed_returns_list(embedder):
    """embed() should return a list"""
    result = embedder.embed("Teszt szöveg")
    assert isinstance(result, list)


def test_embed_correct_dimension(embedder):
    """embed() should return a vector of correct dimension (384)"""
    result = embedder.embed("Teszt szöveg")
    assert len(result) == 384


def test_embed_returns_floats(embedder):
    """embed() should return a list of floats"""
    result = embedder.embed("Teszt szöveg")
    assert all(isinstance(x, float) for x in result)


def test_embed_not_empty(embedder):
    """embed() should not return all zeros"""
    result = embedder.embed("Teszt szöveg")
    assert any(x != 0.0 for x in result)


# BATCH EMBEDDING
def test_embed_batch_returns_list(embedder):
    """embed_batch() should return a list of lists"""
    texts = ["Első szöveg", "Második szöveg", "Harmadik szöveg"]
    results = embedder.embed_batch(texts)
    assert isinstance(results, list)
    assert len(results) == 3


def test_embed_batch_correct_dimensions(embedder):
    """embed_batch() should return vectors of correct dimension"""
    texts = ["Első szöveg", "Második szöveg"]
    results = embedder.embed_batch(texts)
    for vector in results:
        assert len(vector) == 384


def test_embed_batch_single_text(embedder):
    """embed_batch() should work with a single text"""
    results = embedder.embed_batch(["Egyetlen szöveg"])
    assert len(results) == 1
    assert len(results[0]) == 384


def test_embed_batch_returns_floats(embedder):
    """embed_batch() should return lists of floats"""
    results = embedder.embed_batch(["Teszt"])
    assert all(isinstance(x, float) for x in results[0])


# SEMANTIC SIMILARITY
def test_similar_texts_similar_vectors(embedder):
    """Similar texts should produce similar vectors"""
    v1 = embedder.embed("A macska az asztalon ül")
    v2 = embedder.embed("A cica az asztalon pihen")

    similarity = _cosine_similarity(v1, v2)
    assert similarity > 0.7


def test_different_texts_different_vectors(embedder):
    """Different texts should produce different vectors"""
    v1 = embedder.embed("A macska az asztalon ül")
    v2 = embedder.embed("Az autó gyorsan megy az úton")

    similarity = _cosine_similarity(v1, v2)
    assert similarity < 0.9


def test_identical_texts_same_vector(embedder):
    """Identical texts should produce identical vectors"""
    text = "Ugyanaz a szöveg"
    v1 = embedder.embed(text)
    v2 = embedder.embed(text)

    similarity = _cosine_similarity(v1, v2)
    assert similarity > 0.999


def test_embed_vs_batch_consistency(embedder):
    """embed() and embed_batch() should return same vectors"""
    text = "Konzisztencia teszt"

    single = embedder.embed(text)
    batch = embedder.embed_batch([text])[0]

    similarity = _cosine_similarity(single, batch)
    assert similarity > 0.999


# EDGE CASES
def test_embed_empty_string(embedder):
    """embed() should handle empty string"""
    result = embedder.embed("")
    assert isinstance(result, list)
    assert len(result) == 384


def test_embed_long_text(embedder):
    """embed() should handle very long text"""
    long_text = "Ez egy hosszú szöveg. " * 200
    result = embedder.embed(long_text)
    assert isinstance(result, list)
    assert len(result) == 384


def test_embed_special_characters(embedder):
    """embed() should handle special characters and accented letters"""
    text = "Árvíztűrő tükörfúrógép! @#$%^&*()"
    result = embedder.embed(text)
    assert isinstance(result, list)
    assert len(result) == 384


def test_embed_numbers(embedder):
    """embed() should handle numeric text"""
    result = embedder.embed("1234567890")
    assert isinstance(result, list)
    assert len(result) == 384


def test_embed_multilingual(embedder):
    """embed() should handle multiple languages"""
    texts = [
        "Hello world",           # angol
        "Bonjour le monde",      # francia
        "Hallo Welt",            # német
        "Helló világ",           # magyar
    ]
    for text in texts:
        result = embedder.embed(text)
        assert len(result) == 384


# HELPER FUNCTIONS
def _cosine_similarity(v1: list, v2: list) -> float:
    """Calculate cosine similarity between two vectors"""
    import math
    dot = sum(a * b for a, b in zip(v1, v2))
    norm1 = math.sqrt(sum(a * a for a in v1))
    norm2 = math.sqrt(sum(b * b for b in v2))
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)