import os
from pathlib import Path
from dotenv import load_dotenv

BASE = Path(__file__).parent
load_dotenv(BASE.parent / ".env")

DOCS_DIR = BASE / "storage" / "documents"
INDEX_DIR = BASE / "storage" / "indexes"
DOCS_DIR.mkdir(parents=True, exist_ok=True)
INDEX_DIR.mkdir(parents=True, exist_ok=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")  # check Groq's model list if this errors
EMBED_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE = 1000      # characters
CHUNK_OVERLAP = 200
TOP_K = 4
MIN_SCORE = 0.2        # below this, the chunk is treated as irrelevant
MAX_UPLOAD_MB = 20