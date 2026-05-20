"""
FastAPI application entry point.

Serves both the API and the static frontend files.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import init_db
from app.routers import auth, qa, plagiarism, dashboard

# ── Logging ─────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(levelname)-7s │ %(name)s │ %(message)s",
)
logger = logging.getLogger(__name__)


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
    # answer_question("warmup", "academic_regulations")
    # check_plagiarism("warmup sentence.", "warmup sentence.")

    yield  # application runs here

    logger.info("Shutting down …")


# ── App ─────────────────────────────────────────────────
app = FastAPI(
    title="Smart Academic Assistant",
    description="BERT-powered QA and Plagiarism Detection system",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow frontend served from file:// or different port
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register routers ────────────────────────────────────
app.include_router(auth.router)
app.include_router(qa.router)
app.include_router(plagiarism.router)
app.include_router(dashboard.router)

# ── Serve frontend static files ─────────────────────────
import os

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "frontend")
FRONTEND_DIR = os.path.abspath(FRONTEND_DIR)

if os.path.isdir(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
    logger.info("Serving frontend from: %s", FRONTEND_DIR)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "Smart Academic Assistant is running!"}
