import os
from dotenv import load_dotenv

load_dotenv()

# API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = "gemini-3.1-flash-lite"

# HuggingFace
HF_TOKEN = os.getenv("HF_TOKEN")
if HF_TOKEN:
    os.environ["HF_TOKEN"] = HF_TOKEN

# Embedding
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# ChromaDB
CHROMA_PATH = "data/chroma_db"
COLLECTION_NAME = "chat_memory"
MAX_ENTRIES = 3000
MAX_AGE_DAYS = 365

# Backup
BACKUP_DIR = "data/backups"
MAX_BACKUPS = 5

# RAG
TOP_K_RESULTS = 5
MIN_RELEVANCE_SCORE = 0.5

# Short term memory
MAX_SHORT_TERM = 10

# Dev mode
DEV_MODE = False  # True = console ON, False = console OFF