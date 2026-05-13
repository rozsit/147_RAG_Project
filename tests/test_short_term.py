import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# Basic funcionality
def test_save_and_get(short_term):
    """Save a message and read it back"""
    short_term.save("user", "Hello!")
    messages = short_term.get_all()

    assert len(messages) == 1
    assert messages[0]["role"] == "user"
    assert messages[0]["text"] == "Hello!"


def test_save_multiple(short_term):
    """Save multiple messages in order"""
    short_term.save("user", "Első üzenet")
    short_term.save("assistant", "Válasz")
    short_term.save("user", "Második üzenet")

    messages = short_term.get_all()
    assert len(messages) == 3
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"
    assert messages[2]["role"] == "user"


def test_count(short_term):
    """Count messages correctly"""
    assert short_term.count() == 0
    short_term.save("user", "Teszt")
    assert short_term.count() == 1
    short_term.save("assistant", "Válasz")
    assert short_term.count() == 2


def test_clear(short_term):
    """Clear all messages from memory"""
    short_term.save("user", "Teszt")
    short_term.save("assistant", "Válasz")
    assert short_term.count() == 2

    short_term.clear()
    assert short_term.count() == 0
    assert short_term.get_all() == []


# Limit enforcement
def test_max_limit(short_term):
    """Enforce MAX_SHORT_TERM limit"""
    from src.config import MAX_SHORT_TERM

    # save limit + 2 messages
    for i in range(MAX_SHORT_TERM + 2):
        short_term.save("user", f"Üzenet {i}")

    # should not exceed MAX_SHORT_TERM
    assert short_term.count() == MAX_SHORT_TERM


def test_max_limit_keeps_latest(short_term):
    """Keep the latest messages when limit is exceeded"""
    from src.config import MAX_SHORT_TERM

    for i in range(MAX_SHORT_TERM + 3):
        short_term.save("user", f"Üzenet {i}")

    messages = short_term.get_all()

    # oldest messages should be removed
    assert messages[0]["text"] == f"Üzenet 3"
    # latest message should remain
    assert messages[-1]["text"] == f"Üzenet {MAX_SHORT_TERM + 2}"


# Formatting
def test_get_formatted_empty(short_term):
    """Return empty string when memory is empty"""
    assert short_term.get_formatted() == ""


def test_get_formatted(short_term):
    """Return correctly formatted output"""
    short_term.save("user", "Szia!")
    short_term.save("assistant", "Helló!")

    formatted = short_term.get_formatted()

    assert "Felhasználó" in formatted
    assert "Asszisztens" in formatted
    assert "Szia!" in formatted
    assert "Helló!" in formatted


def test_get_last_n(short_term):
    """Return last N messages correctly"""
    for i in range(5):
        short_term.save("user", f"Üzenet {i}")

    last_2 = short_term.get_last_n(2)
    assert len(last_2) == 2
    assert last_2[0]["text"] == "Üzenet 3"
    assert last_2[1]["text"] == "Üzenet 4"


def test_get_last_n_more_than_exists(short_term):
    """Handle N larger than number of existing messages"""
    short_term.save("user", "Csak egy üzenet")

    last_5 = short_term.get_last_n(5)
    assert len(last_5) == 1


# Edge cases
def test_empty_message(short_term):
    """Save and retrieve an empty string message"""
    short_term.save("user", "")
    assert short_term.count() == 1
    assert short_term.get_all()[0]["text"] == ""


def test_long_message(short_term):
    """Save and retrieve a very long message"""
    long_text = "a" * 10000
    short_term.save("user", long_text)
    assert short_term.get_all()[0]["text"] == long_text


def test_special_characters(short_term):
    """Save and retrieve special characters and accented letters"""
    text = "Árvíztűrő tükörfúrógép! @#$%^&*()"
    short_term.save("user", text)
    assert short_term.get_all()[0]["text"] == text


def test_roles(short_term):
    """Store and retrieve different roles correctly"""
    short_term.save("user", "Kérdés")
    short_term.save("assistant", "Válasz")
    short_term.save("document", "Dokumentum")

    messages = short_term.get_all()
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"
    assert messages[2]["role"] == "document"


def test_multiple_clear(short_term):
    """Allow clearing memory multiple times"""
    short_term.save("user", "Teszt")
    short_term.clear()
    short_term.clear()  # second clear should not raise
    assert short_term.count() == 0


def test_save_after_clear(short_term):
    """Save new messages after clearing memory"""
    short_term.save("user", "Első")
    short_term.clear()
    short_term.save("user", "Második")

    assert short_term.count() == 1
    assert short_term.get_all()[0]["text"] == "Második"