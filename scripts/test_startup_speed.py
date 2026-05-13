# tests/test_startup_speed.py
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time

start = time.time()

os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

t1 = time.time()
print(f"{t1-start:.3f}s  ← os.environ")

from src.config import DEV_MODE
t2 = time.time()
print(f"{t2-t1:.3f}s  ← config import")

from src.utils.console import setup_console
t3 = time.time()
print(f"{t3-t2:.3f}s  ← console import")

from PySide6.QtWidgets import QApplication
t4 = time.time()
print(f"{t4-t3:.3f}s  ← PySide6 import")

app = QApplication(sys.argv)
t5 = time.time()
print(f"{t5-t4:.3f}s  ← QApplication létrehozás")

from src.app import MainWindow
t6 = time.time()
print(f"{t6-t5:.3f}s  ← MainWindow import")

window = MainWindow()
t7 = time.time()
print(f"{t7-t6:.3f}s  ← MainWindow létrehozás")

window.show()
t8 = time.time()
print(f"{t8-t7:.3f}s  ← window.show()")

print(f"\nÖsszesen ablak megjelenéséig: {t8-start:.3f}s")