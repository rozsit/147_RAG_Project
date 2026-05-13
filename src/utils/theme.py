from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication


def apply_dark_theme(window):
    """Dark theme"""

    # -- palette --
    palette = QPalette()
    palette.setColor(QPalette.Window,          QColor(30, 30, 30))
    palette.setColor(QPalette.WindowText,      QColor(220, 220, 220))
    palette.setColor(QPalette.Base,            QColor(20, 20, 20))
    palette.setColor(QPalette.AlternateBase,   QColor(40, 40, 40))
    palette.setColor(QPalette.Text,            QColor(220, 220, 220))
    palette.setColor(QPalette.BrightText,      QColor(255, 255, 255))
    palette.setColor(QPalette.Button,          QColor(50, 50, 50))
    palette.setColor(QPalette.ButtonText,      QColor(220, 220, 220))
    palette.setColor(QPalette.Highlight,       QColor(42, 130, 218))
    palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    palette.setColor(QPalette.PlaceholderText, QColor(120, 120, 120))
    QApplication.instance().setPalette(palette)

    # Widget styles
    window.chat_display.setStyleSheet("""
        QTextEdit {
            background-color: #1e1e1e;
            color: #dcdcdc;
            border: 1px solid #3a3a3a;
            border-radius: 4px;
            padding: 8px;
        }
    """)

    window.input_field.setStyleSheet("""
        QLineEdit {
            background-color: #2a2a2a;
            color: #dcdcdc;
            border: 1px solid #3a3a3a;
            border-radius: 4px;
            padding: 6px;
        }
        QLineEdit:focus {
            border: 1px solid #2a82da;
        }
    """)

    window.send_button.setStyleSheet("""
        QPushButton {
            background-color: #2a82da;
            color: white;
            border: none;
            border-radius: 4px;
            padding: 6px;
        }
        QPushButton:hover {
            background-color: #3a92ea;
        }
        QPushButton:pressed {
            background-color: #1a72ca;
        }
        QPushButton:disabled {
            background-color: #3a3a3a;
            color: #666666;
        }
    """)

    window.export_button.setStyleSheet("""
        QPushButton {
            background-color: #3a3a3a;
            color: #dcdcdc;
            border: none;
            border-radius: 4px;
            padding: 6px;
        }
        QPushButton:hover {
            background-color: #4a4a4a;
        }
        QPushButton:pressed {
            background-color: #2a2a2a;
        }
    """)

    window.clear_chat_button.setStyleSheet("""
        QPushButton {
            background-color: #3a3a3a;
            color: #dcdcdc;
            border: none;
            border-radius: 4px;
            padding: 6px;
        }
        QPushButton:hover {
            background-color: #c0392b;
        }
        QPushButton:pressed {
            background-color: #922b21;
        }
    """)

    window.progress_bar.setStyleSheet("""
        QProgressBar {
            background-color: #2a2a2a;
            border: 1px solid #3a3a3a;
            border-radius: 4px;
            height: 20px;
            color: #dcdcdc;
            text-align: center;
        }
        QProgressBar::chunk {
            background-color: #2a82da;
            border-radius: 3px;
        }
    """)

    window.status_label.setStyleSheet("color: #888888;")