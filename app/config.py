from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
INCOMING_DIR = DATA_DIR / "incoming"
PROCESSED_DIR = DATA_DIR / "processed"
IMPROVED_DIR = DATA_DIR / "improved"
CHROMA_DIR = DATA_DIR / "chroma"
SQLITE_PATH = DATA_DIR / "swg_ai_memory.sqlite3"

# Embeddings / vector memory
EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
# auto = use CUDA if torch sees it, else CPU. You can force: cuda, cuda:0, or cpu.
EMBED_DEVICE = os.getenv("EMBED_DEVICE", "auto")
EMBED_BATCH_SIZE = int(os.getenv("EMBED_BATCH_SIZE", "64"))

# OpenAI-compatible local LLM endpoint, for example llama.cpp server.
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://127.0.0.1:8081/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "local-model")


# Remote client upload security
UPLOAD_TOKEN = os.getenv("UPLOAD_TOKEN", "")
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "128"))
CLIENT_UPLOAD_DIR = INCOMING_DIR / "remote_clients"
AUTO_INGEST_UPLOADS = os.getenv("AUTO_INGEST_UPLOADS", "1").lower() in ("1", "true", "yes", "on")
