import sys
import os
from src.config import DEV_MODE
from src.utils.console import setup_console

setup_console(DEV_MODE)

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    icon_path = os.path.join(
        os.path.dirname(__file__), "assets", "icon.png"
    )
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    from src.app import MainWindow
    window = MainWindow()

    if os.path.exists(icon_path):
        window.setWindowIcon(QIcon(icon_path))
        
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()