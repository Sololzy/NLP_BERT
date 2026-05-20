"""
Application configuration.
"""
import os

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
SECRET_KEY = "smart-academic-assistant-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

# ── NLP Models ──────────────────────────────────────────
QA_MODEL_NAME = "deepset/bert-base-cased-squad2"
SBERT_MODEL_NAME = "all-MiniLM-L6-v2"

# ── Plagiarism ──────────────────────────────────────────
PLAGIARISM_THRESHOLD = 0.75  # Cosine similarity threshold
