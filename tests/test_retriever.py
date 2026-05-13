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


@pytest.fixture
def long_term(tmp_path):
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
def retriever(embedder, long_term):
    """Retriever instance with embedder and long_term memory"""
    from src.rag.retriever import Retriever
    return Retriever(embedder=embedder, long_term=long_term)


@pytest.fixture
def populated_retriever(retriever, embedder, long_term):
    """Retriever with pre-populated database"""
    entries = [
        ("pizza vacsorára ettünk", "user"),
        ("holnap pasta lesz ebédre", "assistant"),
        ("nem szeretek halat enni", "user"),
        ("a kedvenc színem a kék", "user"),
        ("1990. január 1-én születtem", "user"),
    ]
    for text, role in entries:
        embedding = embedder.embed(text)
        long_term.save(
            text=text,
            embedding=embedding,
            role=role,
            session_id="test_session"
        )
    return retriever


# BASIC FUNCTIONALITY
def test_get_context_returns_string(retriever):
    """get_context() should return a string"""
    result = retriever.get_context("teszt kérdés")
    assert isinstance(result, str)


def test_get_context_empty_db(retriever):
    """get_context() should return empty string when database is empty"""
    result = retriever.get_context("teszt kérdés")
    assert result == ""


def test_get_context_with_results(populated_retriever):
    """get_context() should return non-empty string when relevant entries exist"""
    result = populated_retriever.get_context("mit ettünk vacsorára?")
    assert isinstance(result, str)
    assert len(result) > 0


def test_get_context_contains_relevant_info(populated_retriever):
    """get_context() should contain relevant information"""
    result = populated_retriever.get_context("mit ettünk vacsorára?")
    assert "pizza" in result.lower()


def test_get_context_with_meta_returns_tuple(retriever):
    """get_context_with_meta() should return a tuple"""
    result = retriever.get_context_with_meta("teszt kérdés")
    assert isinstance(result, tuple)
    assert len(result) == 2


def test_get_context_with_meta_empty_db(retriever):
    """get_context_with_meta() should return empty string and list when db is empty"""
    context, results = retriever.get_context_with_meta("teszt kérdés")
    assert context == ""
    assert results == []


def test_get_context_with_meta_returns_results(populated_retriever):
    """get_context_with_meta() should return results list"""
    context, results = populated_retriever.get_context_with_meta(
        "mit ettünk vacsorára?"
    )
    assert len(results) > 0


# RESULT STRUCTURE
def test_result_has_required_fields(populated_retriever):
    """Search results should contain required fields"""
    _, results = populated_retriever.get_context_with_meta(
        "mit ettünk vacsorára?"
    )
    assert len(results) > 0
    result = results[0]
    assert "text" in result
    assert "role" in result
    assert "date" in result
    assert "score" in result


def test_result_score_range(populated_retriever):
    """Search result scores should be between -1 and 1"""
    _, results = populated_retriever.get_context_with_meta(
        "mit ettünk vacsorára?"
    )
    for result in results:
        assert -1.0 <= result["score"] <= 1.0


def test_results_sorted_by_score(populated_retriever):
    """Search results should be sorted by score descending"""
    _, results = populated_retriever.get_context_with_meta(
        "mit ettünk vacsorára?"
    )
    if len(results) > 1:
        for i in range(len(results) - 1):
            assert results[i]["score"] >= results[i + 1]["score"]


# CONTEXT FORMATTING
def test_context_contains_header(populated_retriever):
    """Formatted context should contain header"""
    result = populated_retriever.get_context("mit ettünk vacsorára?")
    assert "Releváns korábbi beszélgetések" in result


def test_context_contains_separator(populated_retriever):
    """Formatted context should contain separator"""
    result = populated_retriever.get_context("mit ettünk vacsorára?")
    assert "---" in result


def test_context_contains_role_label(populated_retriever):
    """Formatted context should contain role labels"""
    result = populated_retriever.get_context("mit ettünk vacsorára?")
    assert "Felhasználó" in result or "Asszisztens" in result


def test_context_contains_relevance_score(populated_retriever):
    """Formatted context should contain relevance score"""
    result = populated_retriever.get_context("mit ettünk vacsorára?")
    assert "relevancia" in result


# SEMANTIC SEARCH QUALITY
def test_finds_relevant_food_entry(populated_retriever):
    """Should find food-related entry when asked about food"""
    result = populated_retriever.get_context("mit ettünk?")
    assert "pizza" in result.lower() or "pasta" in result.lower()


def test_finds_birthday_entry(populated_retriever):
    """Should find birthday entry when asked about birth date"""
    result = populated_retriever.get_context("mikor születtem?")
    assert "1990" in result or "január" in result.lower()


def test_finds_color_preference(populated_retriever):
    """Should find color preference entry"""
    result = populated_retriever.get_context("mi a kedvenc színem?")
    assert "kék" in result.lower()


# EDGE CASES
def test_get_context_empty_query(retriever):
    """get_context() should handle empty query"""
    result = retriever.get_context("")
    assert isinstance(result, str)


def test_get_context_long_query(populated_retriever):
    """get_context() should handle very long query"""
    long_query = "mit ettünk vacsorára? " * 50
    result = populated_retriever.get_context(long_query)
    assert isinstance(result, str)


def test_get_context_special_characters(populated_retriever):
    """get_context() should handle special characters in query"""
    result = populated_retriever.get_context(
        "Árvíztűrő tükörfúrógép @#$%"
    )
    assert isinstance(result, str)


def test_get_context_numeric_query(populated_retriever):
    """get_context() should handle numeric query"""
    result = populated_retriever.get_context("1990")
    assert isinstance(result, str)