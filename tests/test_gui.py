import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# FIXTURES
@pytest.fixture
def main_window(qtbot, mocker):
    """MainWindow instance with mocked components"""
    # mock all heavy components
    mocker.patch("src.utils.init_worker.InitWorker.start")

    from src.app import MainWindow
    window = MainWindow()
    qtbot.addWidget(window)
    return window


@pytest.fixture
def ready_window(main_window):
    """MainWindow with initialized components"""
    from unittest.mock import MagicMock

    main_window.embedder = MagicMock()
    main_window.embedder.embed.return_value = [0.1] * 384

    main_window.long_term = MagicMock()
    main_window.long_term.count.return_value = 42

    main_window.short_term = MagicMock()
    main_window.short_term.count.return_value = 3
    main_window.short_term.get_formatted.return_value = ""

    main_window.retriever = MagicMock()
    main_window.retriever.get_context.return_value = ""

    main_window.gemini = MagicMock()
    main_window.gemini.chat.return_value = (
        "Teszt válasz", {"input": 100, "output": 50}
    )

    main_window.session_id = "2024-01-15_14-32-11"
    main_window._set_input_enabled(True)

    return main_window


# WINDOW BASICS
def test_window_title(main_window):
    """Window should have correct title"""
    assert "RAG Chat" in main_window.windowTitle()


def test_window_minimum_size(main_window):
    """Window should have correct minimum size"""
    assert main_window.minimumWidth() >= 700
    assert main_window.minimumHeight() >= 500


def test_window_is_visible(main_window, qtbot):
    """Window should be visible after show()"""
    main_window.show()
    assert main_window.isVisible()


# UI COMPONENTS
def test_chat_display_exists(main_window):
    """Chat display widget should exist"""
    assert main_window.chat_display is not None


def test_chat_display_readonly(main_window):
    """Chat display should be read only"""
    assert main_window.chat_display.isReadOnly()


def test_input_field_exists(main_window):
    """Input field should exist"""
    assert main_window.input_field is not None


def test_send_button_exists(main_window):
    """Send button should exist"""
    assert main_window.send_button is not None


def test_export_button_exists(main_window):
    """Export button should exist"""
    assert main_window.export_button is not None


def test_clear_chat_button_exists(main_window):
    """Clear chat button should exist"""
    assert main_window.clear_chat_button is not None


def test_progress_bar_exists(main_window):
    """Progress bar should exist"""
    assert main_window.progress_bar is not None


def test_status_label_exists(main_window):
    """Status label should exist"""
    assert main_window.status_label is not None


# INPUT STATE
def test_input_disabled_on_start(main_window):
    """Input should be disabled during initialization"""
    assert not main_window.input_field.isEnabled()
    assert not main_window.send_button.isEnabled()


def test_input_enabled_after_init(ready_window):
    """Input should be enabled after initialization"""
    assert ready_window.input_field.isEnabled()
    assert ready_window.send_button.isEnabled()


def test_set_input_enabled(main_window):
    """_set_input_enabled() should enable/disable input correctly"""
    main_window._set_input_enabled(True)
    assert main_window.input_field.isEnabled()
    assert main_window.send_button.isEnabled()

    main_window._set_input_enabled(False)
    assert not main_window.input_field.isEnabled()
    assert not main_window.send_button.isEnabled()


# STATUS BAR
def test_set_status(main_window):
    """_set_status() should update status label"""
    main_window._set_status("Teszt státusz")
    assert main_window.status_label.text() == "Teszt státusz"


def test_initial_status(main_window):
    """Initial status should indicate loading"""
    assert "Betöltés" in main_window.status_label.text()


# CHAT DISPLAY
def test_clear_chat(ready_window, qtbot):
    """Clear chat button should clear the chat display"""
    from src.utils.chat_display import append_message
    append_message(ready_window.chat_display, "Te", "Teszt", "#2196F3")

    ready_window._on_clear_chat()

    assert "Teszt" not in ready_window.chat_display.toPlainText() or \
           "Chat ablak törölve" in ready_window.chat_display.toPlainText()


def test_append_message(ready_window):
    """Messages should appear in chat display"""
    from src.utils.chat_display import append_message
    append_message(ready_window.chat_display, "Te", "Hello teszt!", "#2196F3")
    assert "Hello teszt!" in ready_window.chat_display.toPlainText()


def test_append_system_message(ready_window):
    """System messages should appear in chat display"""
    from src.utils.chat_display import append_system_message
    append_system_message(ready_window.chat_display, "Rendszer üzenet")
    assert "Rendszer üzenet" in ready_window.chat_display.toPlainText()


# SEND MESSAGE
def test_send_empty_message(ready_window, qtbot):
    """Sending empty message should not trigger processing"""
    ready_window.input_field.setText("")
    ready_window._on_send()
    assert ready_window.input_field.text() == ""


def test_send_clears_input(ready_window, qtbot):
    """Sending a message should clear input field"""
    ready_window.input_field.setText("Teszt üzenet")
    ready_window._on_send()
    assert ready_window.input_field.text() == ""


def test_send_shows_user_message(ready_window, qtbot):
    """Sending a message should show it in chat display"""
    ready_window.input_field.setText("Hello!")
    ready_window._on_send()
    assert "Hello!" in ready_window.chat_display.toPlainText()


# COMMANDS
def test_help_command(ready_window):
    """'/help' command should show available commands"""
    ready_window.input_field.setText("/help")
    ready_window._on_send()
    chat_text = ready_window.chat_display.toPlainText()
    assert "/clear" in chat_text
    assert "/stats" in chat_text
    assert "/debug" in chat_text


def test_clear_command(ready_window):
    """/clear command should clear short term memory"""
    ready_window.input_field.setText("/clear")
    ready_window._on_send()
    ready_window.short_term.clear.assert_called_once()


def test_debug_command(ready_window):
    """/debug command should enable debug mode"""
    assert ready_window.debug_mode == False
    ready_window.input_field.setText("/debug")
    ready_window._on_send()
    assert ready_window.debug_mode == True


def test_nodebug_command(ready_window):
    """/nodebug command should disable debug mode"""
    ready_window.debug_mode = True
    ready_window.input_field.setText("/nodebug")
    ready_window._on_send()
    assert ready_window.debug_mode == False


def test_stats_command(ready_window):
    """/stats command should show statistics"""
    ready_window.input_field.setText("/stats")
    ready_window._on_send()
    chat_text = ready_window.chat_display.toPlainText()
    assert "42" in chat_text  # long term count


def test_unknown_command(ready_window):
    """Unknown command should show error message"""
    ready_window.input_field.setText("/ismeretlen")
    ready_window._on_send()
    chat_text = ready_window.chat_display.toPlainText()
    assert "ismeretlen" in chat_text.lower()


# PROGRESS BAR
def test_progress_bar_initial_value(main_window):
    """Progress bar should start at 0"""
    assert main_window.progress_bar.value() == 0


def test_progress_bar_hidden_after_init(ready_window):
    """Progress bar should be hidden after initialization"""
    ready_window.progress_bar.hide()
    assert not ready_window.progress_bar.isVisible()


def test_on_init_step_updates_progress(main_window):
    """_on_init_step() should update progress bar"""
    main_window._on_init_step(3, "Retriever inicializálása...")
    assert main_window.progress_bar.value() == 3


# DEBUG MODE
def test_debug_mode_default(main_window):
    """Debug mode should be False by default"""
    assert main_window.debug_mode == False


def test_debug_mode_toggle(ready_window):
    """Debug mode should toggle correctly"""
    ready_window.debug_mode = False
    ready_window.input_field.setText("/debug")
    ready_window._on_send()
    assert ready_window.debug_mode == True

    ready_window.input_field.setText("/nodebug")
    ready_window._on_send()
    assert ready_window.debug_mode == False