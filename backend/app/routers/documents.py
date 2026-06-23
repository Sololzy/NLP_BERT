"""
Documents router — upload, list, and delete context documents.

Teachers can upload TXT or PDF files to add them as QA context sources.
Students and teachers can list available documents.
"""
import logging
from typing import List

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from app.models.user import User
from app.services.document_parser import (
    parse_document,
    save_document,
    list_saved_documents,
    delete_document,
)
from app.services.bert_qa import reload_contexts
from app.utils.security import get_current_user, require_role

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/documents", tags=["Document Management"])

ALLOWED_EXTENSIONS = {".txt", ".text", ".md", ".pdf"}
MAX_FILE_SIZE_MB = 10


class DocumentInfo(BaseModel):
    id: str
    title: str
    filename: str
    word_count: int
    created_at: str
    is_sample: bool = False


@router.post("/upload", status_code=201)
async def upload_document(
    file: UploadFile = File(..., description="TXT or PDF file to upload as context"),
    title: str = Form(default="", description="Optional custom title for the document"),
    current_user: User = Depends(require_role("teacher")),
):
    """
    Upload a TXT or PDF document to use as a QA context source.
    Teacher role required.
    """
    # Validate file extension
    import os
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # Read file content
    file_bytes = await file.read()

    # Check file size
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=413,
            detail=f"File too large ({size_mb:.1f} MB). Maximum allowed: {MAX_FILE_SIZE_MB} MB",
        )

    # Parse document
    try:
        doc = parse_document(
            file_bytes=file_bytes,
            filename=file.filename or "uploaded_document.txt",
            title=title.strip() or None,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Save to CONTEXT_DIR
    try:
        save_document(doc)
    except Exception as e:
        logger.error("Failed to save document: %s", e)
        raise HTTPException(status_code=500, detail=f"Failed to save document: {e}")

    # Reload contexts in QA service
    reload_contexts()

    logger.info(
        "Teacher '%s' uploaded document: '%s' (%d words)",
        current_user.username, doc["title"], doc["word_count"]
    )

    return {
        "message": f"Document '{doc['title']}' uploaded successfully.",
        "document": {
            "id": doc["id"],
            "title": doc["title"],
            "filename": doc["filename"],
            "word_count": doc["word_count"],
            "created_at": doc["created_at"],
        },
    }


@router.get("/", response_model=List[DocumentInfo])
def list_documents(current_user: User = Depends(get_current_user)):
    """List all available context documents (both sample and uploaded)."""
    docs = list_saved_documents()
    return [DocumentInfo(**d) for d in docs]


@router.delete("/{doc_id}")
def delete_document_endpoint(
    doc_id: str,
    current_user: User = Depends(require_role("teacher")),
):
    """
    Delete an uploaded context document.
    Teacher role required. Sample documents cannot be deleted.
    """
    deleted = delete_document(doc_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail=f"Document '{doc_id}' not found or cannot be deleted (sample documents are protected).",
        )

    # Reload contexts in QA service
    reload_contexts()

    logger.info("Teacher '%s' deleted document: '%s'", current_user.username, doc_id)
    return {"message": f"Document '{doc_id}' deleted successfully."}
