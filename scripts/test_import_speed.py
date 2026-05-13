import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time

steps = [
    ("os",                   "import os"),
    ("sys",                  "import sys"),
    ("PySide6",              "from PySide6.QtWidgets import QApplication"),
    ("dotenv",               "from dotenv import load_dotenv"),
    ("config",               "from src.config import DEV_MODE"),
    ("app",                  "from src.app import MainWindow"),
    ("chromadb",             "import chromadb"),
    ("sentence_transformers","from sentence_transformers import SentenceTransformer"),
    ("google.genai",         "from google import genai"),
    ("processing",           "from src.processing import process_message"),
    ("utils.init_worker",    "from src.utils.init_worker import InitWorker"),
    ("utils.theme",          "from src.utils.theme import apply_dark_theme"),
]

for name, stmt in steps:
    start = time.time()
    exec(stmt)
    elapsed = time.time() - start
    print(f"{elapsed:.3f}s  ←  {name}")