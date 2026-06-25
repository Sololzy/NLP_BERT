"""
Application configuration.
Reads sensitive values from .env file (python-dotenv).
"""
import os
from dotenv import load_dotenv

# Load .env from the backend directory (or project root)
_env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", ".env")
load_dotenv(dotenv_path=os.path.abspath(_env_path), override=False)

# Also try loading from backend directory
_env_path2 = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
load_dotenv(dotenv_path=os.path.abspath(_env_path2), override=False)

# ── Paths ───────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
CONTEXT_DIR = os.path.join(DATA_DIR, "contexts")

# Create directories if they don't exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(CONTEXT_DIR, exist_ok=True)

# ── Database ────────────────────────────────────────────
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'academic_assistant.db')}"

# ── JWT / Auth ──────────────────────────────────────────
SECRET_KEY = os.getenv("SECRET_KEY", "fallback-dev-key-change-in-production-please")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

# ── CORS ────────────────────────────────────────────────
_origins_raw = os.getenv("ALLOWED_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000")
ALLOWED_ORIGINS: list[str] = [o.strip() for o in _origins_raw.split(",") if o.strip()]

# ── NLP Models ──────────────────────────────────────────
# Question Answering
QA_MODEL_NAME = "deepset/bert-base-cased-squad2"          # English BERT QA
QA_MODEL_VI   = "nguyenvulebinh/vi-mrc-base"              # Vietnamese MRC (lighter than large)
QA_MODEL_MULTI = "deepset/xlm-roberta-large-squad2"       # Multilingual (EN + VI)
SBERT_MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

# Summarization
SUMMARIZE_MODEL_NAME = "sshleifer/distilbart-cnn-12-6"

# NER
NER_MODEL_NAME = "dslim/bert-base-NER"

# ── Plagiarism ──────────────────────────────────────────
PLAGIARISM_THRESHOLD = 0.75  # Cosine similarity threshold

# ── Rate Limiting ───────────────────────────────────────
QA_RATE_LIMIT         = os.getenv("QA_RATE_LIMIT",         "15/minute")
PLAGIARISM_RATE_LIMIT = os.getenv("PLAGIARISM_RATE_LIMIT", "8/minute")
SUMMARIZE_RATE_LIMIT  = os.getenv("SUMMARIZE_RATE_LIMIT",  "5/minute")
