"""
Named Entity Recognition router — extract named entities from text.
"""
import logging

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict

from app.models.user import User
from app.services.bert_ner import extract_entities
from app.utils.security import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/ner", tags=["Named Entity Recognition"])


class NERRequest(BaseModel):
    text: str = Field(..., min_length=5, description="Text to extract entities from")


class EntityItem(BaseModel):
    text: str
    label: str
    label_name: str
    score: float
    start: int
    end: int
    color: str


class NERResponse(BaseModel):
    entities: List[EntityItem]
    entity_counts: Dict[str, int]
    model_used: str
    text_length: int


@router.post("/extract", response_model=NERResponse)
def extract_entities_endpoint(
    payload: NERRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Extract named entities (persons, organizations, locations) from text.

    Uses dslim/bert-base-NER model.
    Works for any authenticated user (student or teacher).
    """
    try:
        logger.info(
            "NER request from '%s' (%d chars)",
            current_user.username, len(payload.text)
        )
        result = extract_entities(payload.text)
        return NERResponse(**result)
    except Exception as e:
        logger.error("NER error: %s", str(e))
        raise HTTPException(status_code=500, detail=f"NER processing error: {str(e)}")
