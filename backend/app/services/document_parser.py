"""
Document Parser Service.

Handles uploading and parsing of TXT and PDF context documents.
Parsed documents are saved as JSON files in CONTEXT_DIR so they can be
loaded by the QA service as context for BERT question answering.
"""
import json
import logging
import os
import re
import uuid
from datetime import datetime
from typing import Optional

from app.config import CONTEXT_DIR, UPLOAD_DIR
from app.utils.text_preprocess import clean_text

logger = logging.getLogger(__name__)


def _parse_txt(file_bytes: bytes) -> str:
    """Decode a plain-text file, trying UTF-8 then latin-1 as fallback."""
    try:
        return file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return file_bytes.decode("latin-1", errors="replace")


def _parse_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF using pdfplumber."""
    try:
        import pdfplumber
        import io
        pages_text = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(page_text)
        return "\n\n".join(pages_text)
    except ImportError:
        raise RuntimeError(
            "pdfplumber is not installed. Run: pip install pdfplumber"
        )
    except Exception as e:
        raise RuntimeError(f"Failed to parse PDF: {e}")


def parse_document(
    file_bytes: bytes,
    filename: str,
    title: Optional[str] = None,
) -> dict:
    """
    Parse a document (TXT or PDF) and return a context dict.

    Parameters
    ----------
    file_bytes : raw bytes of the uploaded file
    filename   : original filename (used to detect extension)
    title      : optional human-readable title; defaults to filename stem

    Returns
    -------
    dict with keys: id, title, content, filename, word_count, created_at
    """
    ext = os.path.splitext(filename)[1].lower()
    if ext == ".pdf":
        raw_text = _parse_pdf(file_bytes)
    elif ext in (".txt", ".text", ".md"):
        raw_text = _parse_txt(file_bytes)
    else:
        raise ValueError(f"Unsupported file type: {ext}. Allowed: .txt, .pdf")

    # Clean the extracted text
    content = clean_text(raw_text)

    if not content or len(content) < 20:
        raise ValueError("Document appears to be empty or too short after parsing.")

    # Generate unique doc ID
    doc_id = str(uuid.uuid4())[:8]
    stem = os.path.splitext(filename)[0]
    # Sanitize stem for use as ID
    safe_stem = re.sub(r"[^a-zA-Z0-9_-]", "_", stem)[:40]
    doc_id = f"{safe_stem}_{doc_id}"

    doc_title = title or stem.replace("_", " ").replace("-", " ").title()
    word_count = len(content.split())

    return {
        "id": doc_id,
        "title": doc_title,
        "content": content,
        "filename": filename,
        "word_count": word_count,
        "created_at": datetime.utcnow().isoformat(),
    }


def save_document(doc: dict) -> str:
    """
    Save a parsed document dict as a JSON file in CONTEXT_DIR.

    Returns the path to the saved file.
    """
    safe_id = re.sub(r"[^a-zA-Z0-9_-]", "_", doc["id"])
    json_path = os.path.join(CONTEXT_DIR, f"{safe_id}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    logger.info("Saved document '%s' → %s (%d words)", doc["title"], json_path, doc["word_count"])
    return json_path


def list_saved_documents() -> list[dict]:
    """
    List all documents saved in CONTEXT_DIR (both uploaded and sample).

    Returns a list of metadata dicts (id, title, filename, word_count, created_at).
    """
    docs = []

    # Load from individual JSON files (uploaded documents)
    for fname in os.listdir(CONTEXT_DIR):
        if not fname.endswith(".json"):
            continue
        fpath = os.path.join(CONTEXT_DIR, fname)
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Handle both array format (sample_contexts.json) and single dict
            if isinstance(data, list):
                for item in data:
                    docs.append({
                        "id": item.get("id", fname),
                        "title": item.get("title", fname),
                        "filename": fname,
                        "word_count": len(item.get("content", "").split()),
                        "created_at": item.get("created_at", ""),
                        "is_sample": True,
                    })
            elif isinstance(data, dict) and "content" in data:
                docs.append({
                    "id": data.get("id", fname),
                    "title": data.get("title", fname),
                    "filename": data.get("filename", fname),
                    "word_count": data.get("word_count", len(data.get("content", "").split())),
                    "created_at": data.get("created_at", ""),
                    "is_sample": False,
                })
        except Exception as e:
            logger.warning("Failed to read %s: %s", fpath, e)

    # Deduplicate by id
    seen = set()
    result = []
    for d in docs:
        if d["id"] not in seen:
            seen.add(d["id"])
            result.append(d)

    return sorted(result, key=lambda x: x.get("created_at", ""), reverse=True)


def delete_document(doc_id: str) -> bool:
    """
    Delete a document JSON file from CONTEXT_DIR.

    Returns True if deleted, False if not found.
    Cannot delete sample_contexts.json entries via this function.
    """
    # Find the file that contains this doc_id
    for fname in os.listdir(CONTEXT_DIR):
        if not fname.endswith(".json"):
            continue
        if fname == "sample_contexts.json":
            continue  # Protect sample data
        fpath = os.path.join(CONTEXT_DIR, fname)
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and data.get("id") == doc_id:
                os.remove(fpath)
                logger.info("Deleted document '%s' (file: %s)", doc_id, fname)
                return True
        except Exception:
            continue
    return False
