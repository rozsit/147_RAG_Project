from PySide6.QtWidgets import QFileDialog, QTextEdit
from datetime import datetime


def export_chat(window, session_id: str):
    """
    Export chat window contents to a .txt file. 
    Opens a save dialog and then saves the file.
    """

    # Save dialog
    default_name = f"chat_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.txt"
    filepath, _ = QFileDialog.getSaveFileName(
        window,
        "Chat exportálása",
        default_name,
        "Text fájl (*.txt);;Minden fájl (*)"
    )

    if not filepath:
        return None

    # Text
    text = window.chat_display.toPlainText()

    # File header
    header = (
        f"RAG Chat export\n"
        f"Dátum: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"Session: {session_id}\n"
        f"{'=' * 50}\n\n"
    )

    # Write file
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(header)
            f.write(text)
        return filepath

    except Exception as e:
        raise Exception(f"Export hiba: {e}")