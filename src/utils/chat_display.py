from PySide6.QtWidgets import QTextEdit


def append_message(chat_display: QTextEdit, sender: str, text: str, color: str):
    """Add a message to the chat window"""
    chat_display.append(
        f'<b><span style="color:{color};">{sender}:</span></b> {text}<br>'
    )


def append_system_message(chat_display: QTextEdit, text: str):
    """Add a system message to the chat window"""
    # Handle line breaks
    text_html = text.replace("\n", "<br>")
    chat_display.append(
        f'<i><span style="color:#888888;">[System] {text_html}</span></i><br>'
    )


def append_init_message(chat_display: QTextEdit, text: str):
    """Add initialization message - on load"""
    chat_display.append(
        f'<span style="color:#f39c12;">{text}</span>'
    )


def clear_chat(chat_display: QTextEdit):
    """Delete chat window"""
    chat_display.clear()


def append_error_message(chat_display: QTextEdit, text: str):
    """Add an error message"""
    chat_display.append(
        f'<b><span style="color:#e74c3c;">[Hiba] {text}</span></b><br>'
    )


def append_debug_message(chat_display: QTextEdit, text: str):
    """Add debug message"""
    text_html = text.replace("\n", "<br>")
    chat_display.append(
        f'<span style="color:#8e44ad;">[Debug]<br>{text_html}</span><br>'
    )