"""
FastAPI application entry point.

Serves both the API and the static frontend files.

Improvements:
- CORS configured from environment (ALLOWED_ORIGINS)
- Rate limiting via slowapi on heavy AI endpoints
- All new routers registered (documents, summarize, ner)
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from app.config import ALLOWED_ORIGINS
from app.database import init_db
from app.routers import auth, dashboard
from app.routers import qa, plagiarism, documents, summarize, ner

# ── Logging ─────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(levelname)-7s │ %(name)s │ %(message)s",
)
logger = logging.getLogger(__name__)


# ── Rate Limiting (slowapi) ──────────────────────────────
try:
    from slowapi import Limiter, _rate_limit_exceeded_handler
    from slowapi.util import get_remote_address
    from slowapi.errors import RateLimitExceeded
    limiter = Limiter(key_func=get_remote_address)
    RATE_LIMITING_AVAILABLE = True
    logger.info("Rate limiting enabled via slowapi.")
except ImportError:
    limiter = None
    RATE_LIMITING_AVAILABLE = False
    logger.warning("slowapi not installed — rate limiting disabled. Run: pip install slowapi")


# ── Lifespan (startup / shutdown) ───────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initialising database …")
    init_db()
    logger.info("Database ready.")

    # Pre-load heavy models in the background (optional — will also lazy-load)
    # Uncomment the next lines if you want models ready at startup:
    # from app.services.bert_qa import answer_question
    # from app.services.bert_plagiarism import check_plagiarism
    # answer_question("warmup", "auto")

    yield  # application runs here

    logger.info("Shutting down …")


# ── App ─────────────────────────────────────────────────
app = FastAPI(
    title="Smart Academic Assistant",
    description=(
        "BERT-powered academic assistant with QA, Plagiarism Detection, "
        "Text Summarization, and Named Entity Recognition."
    ),
    version="2.0.0",
    lifespan=lifespan,
)

# Attach rate limiter to app state
if RATE_LIMITING_AVAILABLE:
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── CORS ────────────────────────────────────────────────
# When allow_credentials=True, origins cannot be ["*"] (browser security)
# We always specify explicit origins from config.
_cors_origins = ALLOWED_ORIGINS if ALLOWED_ORIGINS else ["http://localhost:8000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)
logger.info("CORS configured for origins: %s", _cors_origins)

# ── Register routers ────────────────────────────────────
app.include_router(auth.router)
app.include_router(qa.router)
app.include_router(plagiarism.router)
app.include_router(dashboard.router)
app.include_router(documents.router)
app.include_router(summarize.router)
app.include_router(ner.router)

# ── Serve frontend static files ─────────────────────────
import os

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "frontend")
FRONTEND_DIR = os.path.abspath(FRONTEND_DIR)

if os.path.isdir(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
    logger.info("Serving frontend from: %s", FRONTEND_DIR)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "message": "Smart Academic Assistant v2.0 is running!",
        "features": [
            "BERT Question Answering (EN/VI/Multilingual)",
            "Semantic Plagiarism Detection",
            "Cross-submission Plagiarism Check",
            "Text Summarization (DistilBART)",
            "Named Entity Recognition",
            "Document Upload (TXT/PDF)",
            "Semantic Context Retrieval (SBERT)",
        ],
    }
