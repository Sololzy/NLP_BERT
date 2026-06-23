"""
Text Summarization router — summarize academic texts using DistilBART.
"""
import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.models.user import User
from app.services.bert_summarize import summarize_text
from app.utils.security import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/summarize", tags=["Text Summarization"])


class SummarizeRequest(BaseModel):
    text: str = Field(..., min_length=50, description="Text to summarize (minimum 50 characters)")
    max_length: int = Field(default=150, ge=30, le=500, description="Maximum summary length in tokens")
    min_length: int = Field(default=40, ge=10, le=200, description="Minimum summary length in tokens")


class SummarizeResponse(BaseModel):
    summary: str
    compression_ratio: float
    word_count_original: int
    word_count_summary: int
    model_used: str


@router.post("/", response_model=SummarizeResponse)
def summarize_endpoint(
    payload: SummarizeRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Summarize academic text using DistilBART (abstractive summarization).

    Returns a concise summary along with compression statistics.
    Works for any authenticated user (student or teacher).
    """
    try:
        logger.info(
            "Summarization request from '%s' (%d chars)",
            current_user.username, len(payload.text)
        )
        result = summarize_text(
            text=payload.text,
            max_length=payload.max_length,
            min_length=payload.min_length,
        )
        return SummarizeResponse(**result)
    except Exception as e:
        logger.error("Summarization error: %s", str(e))
        raise HTTPException(status_code=500, detail=f"Summarization error: {str(e)}")
