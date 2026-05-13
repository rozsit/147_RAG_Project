import sys
import os
import pytest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# FIXTURES
@pytest.fixture
def mock_embedder():
    """Mock Embedder – avoids loading the real model"""
    embedder = MagicMock()
    embedder.embed.return_value = [0.1] * 384
    return embedder


@pytest.fixture
def mock_long_term():
    """Mock LongTermMemory"""
    lt = MagicMock()
    lt.search.return_value = []
    lt.count.return_value = 0
    return lt


@pytest.fixture
def mock_short_term():
    """Mock ShortTermMemory"""
    st = MagicMock()
    st.get_formatted.return_value = ""
    return st


@pytest.fixture
def mock_retriever():
    """Mock Retriever"""
    retriever = MagicMock()
    retriever.get_context.return_value = ""
    retriever.get_context_with_meta.return_value = ("", [])
    return retriever


@pytest.fixture
def mock_gemini():
    """Mock GeminiClient"""
    gemini = MagicMock()
    gemini.chat.return_value = ("Teszt válasz", {"input": 100, "output": 50})
    return gemini


@pytest.fixture
def process_kwargs(mock_embedder, mock_long_term, mock_short_term,
                   mock_retriever, mock_gemini):
    """Common kwargs for process_message()"""
    return {
        "user_input": "Teszt kérdés",
        "embedder": mock_embedder,
        "long_term": mock_long_term,
        "short_term": mock_short_term,
        "retriever": mock_retriever,
        "gemini": mock_gemini,
        "session_id": "test_session",
        "debug": False
    }


# BASIC FUNCTIONALITY
def test_process_message_returns_tuple(process_kwargs):
    """process_message() should return a tuple"""
    from src.processing import process_message
    result = process_message(**process_kwargs)
    assert isinstance(result, tuple)
    assert len(result) == 2


def test_process_message_returns_string_response(process_kwargs):
    """process_message() should return a string as first element"""
    from src.processing import process_message
    response, _ = process_message(**process_kwargs)
    assert isinstance(response, str)
    assert response == "Teszt válasz"


def test_process_message_returns_token_stats(process_kwargs):
    """process_message() should return token stats as second element"""
    from src.processing import process_message
    _, token_stats = process_message(**process_kwargs)
    assert isinstance(token_stats, dict)
    assert "input" in token_stats
    assert "output" in token_stats


def test_process_message_calls_gemini(process_kwargs, mock_gemini):
    """process_message() should call gemini.chat()"""
    from src.processing import process_message
    process_message(**process_kwargs)
    mock_gemini.chat.assert_called_once()


def test_process_message_calls_retriever(process_kwargs, mock_retriever):
    """process_message() should call retriever.get_context()"""
    from src.processing import process_message
    process_message(**process_kwargs)
    mock_retriever.get_context.assert_called_once_with("Teszt kérdés")


def test_process_message_saves_to_short_term(process_kwargs, mock_short_term):
    """process_message() should save both user and assistant messages"""
    from src.processing import process_message
    process_message(**process_kwargs)
    assert mock_short_term.save.call_count == 2


def test_process_message_saves_user_message(process_kwargs, mock_short_term):
    """process_message() should save user message with correct role"""
    from src.processing import process_message
    process_message(**process_kwargs)
    calls = mock_short_term.save.call_args_list
    assert calls[0][1]["role"] == "user" or calls[0][0][0] == "user"


def test_process_message_saves_assistant_message(process_kwargs, mock_short_term):
    """process_message() should save assistant message with correct role"""
    from src.processing import process_message
    process_message(**process_kwargs)
    calls = mock_short_term.save.call_args_list
    assert calls[1][1]["role"] == "assistant" or calls[1][0][0] == "assistant"


def test_process_message_saves_to_long_term(process_kwargs, mock_long_term):
    """process_message() should save both messages to long term memory"""
    from src.processing import process_message
    process_message(**process_kwargs)
    assert mock_long_term.save.call_count == 2


def test_process_message_embeds_input(process_kwargs, mock_embedder):
    """process_message() should embed user input"""
    from src.processing import process_message
    process_message(**process_kwargs)
    mock_embedder.embed.assert_called()


# DEBUG MODE
def test_process_message_debug_calls_meta(process_kwargs, mock_retriever):
    """In debug mode, get_context_with_meta() should be called"""
    from src.processing import process_message
    process_kwargs["debug"] = True
    process_message(**process_kwargs)
    mock_retriever.get_context_with_meta.assert_called_once()


def test_process_message_debug_not_calls_get_context(process_kwargs, mock_retriever):
    """In debug mode, get_context() should NOT be called"""
    from src.processing import process_message
    process_kwargs["debug"] = True
    process_message(**process_kwargs)
    mock_retriever.get_context.assert_not_called()


def test_process_message_no_debug_calls_get_context(process_kwargs, mock_retriever):
    """In normal mode, get_context() should be called"""
    from src.processing import process_message
    process_kwargs["debug"] = False
    process_message(**process_kwargs)
    mock_retriever.get_context.assert_called_once()


# CONTEXT HANDLING
def test_process_message_uses_short_term_context(process_kwargs, mock_short_term, mock_gemini):
    """process_message() should pass short term context to gemini"""
    from src.processing import process_message
    mock_short_term.get_formatted.return_value = "Korábbi üzenet"
    process_message(**process_kwargs)

    call_kwargs = mock_gemini.chat.call_args[1]
    assert call_kwargs["short_term_context"] == "Korábbi üzenet"


def test_process_message_uses_long_term_context(process_kwargs, mock_retriever, mock_gemini):
    """process_message() should pass long term context to gemini"""
    from src.processing import process_message
    mock_retriever.get_context.return_value = "Releváns kontextus"
    process_message(**process_kwargs)

    call_kwargs = mock_gemini.chat.call_args[1]
    assert call_kwargs["long_term_context"] == "Releváns kontextus"


def test_process_message_passes_user_input_to_gemini(process_kwargs, mock_gemini):
    """process_message() should pass user input to gemini"""
    from src.processing import process_message
    process_message(**process_kwargs)

    call_kwargs = mock_gemini.chat.call_args[1]
    assert call_kwargs["user_input"] == "Teszt kérdés"


# EDGE CASES
def test_process_message_empty_input(process_kwargs):
    """process_message() should handle empty input"""
    from src.processing import process_message
    process_kwargs["user_input"] = ""
    response, token_stats = process_message(**process_kwargs)
    assert isinstance(response, str)


def test_process_message_long_input(process_kwargs):
    """process_message() should handle very long input"""
    from src.processing import process_message
    process_kwargs["user_input"] = "Teszt " * 1000
    response, token_stats = process_message(**process_kwargs)
    assert isinstance(response, str)


def test_process_message_special_characters(process_kwargs):
    """process_message() should handle special characters"""
    from src.processing import process_message
    process_kwargs["user_input"] = "Árvíztűrő @#$%^&*()"
    response, token_stats = process_message(**process_kwargs)
    assert isinstance(response, str)


def test_process_message_token_stats_values(process_kwargs):
    """process_message() should return correct token stats values"""
    from src.processing import process_message
    _, token_stats = process_message(**process_kwargs)
    assert token_stats["input"] == 100
    assert token_stats["output"] == 50