"""
Question-Answering router — ask questions, list contexts, view history.

Improvements:
- Accepts model_key parameter (english / vietnamese / multilingual)
- Returns confidence_label and auto_selected fields
- Contexts endpoint shows all uploaded + sample documents
"""
import logging
import traceback
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.question_log import QuestionLog
from app.services.bert_qa import answer_question, get_available_contexts
from app.utils.security import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/qa", tags=["Question Answering"])


# ── Schemas (inline for simplicity) ─────────────────────
class QARequest(BaseModel):
    model_config = {"protected_namespaces": ()}
    question: str = Field(..., min_length=3)
    context_id: str = Field(default="auto")
    model_key: str = Field(default="vietnamese", pattern="^(english|vietnamese|multilingual)$")


class QAResponse(BaseModel):
    model_config = {"protected_namespaces": ()}
    answer: str
    confidence: float
    confidence_label: str
    context_used: str
    question: str
    auto_selected: bool = False
    model_used: str = "vietnamese"


class QAHistoryItem(BaseModel):
    id: int
    question: str
    answer: str
    confidence: float
    context_id: str
    asked_at: datetime

    class Config:
        from_attributes = True


class ContextInfo(BaseModel):
    id: str
    title: str
    preview: str


# ── Endpoints ────────────────────────────────────────────

@router.post("/ask", response_model=QAResponse)
def ask_question_endpoint(
    payload: QARequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        logger.info(
            "QA request from '%s' [model=%s, context=%s]: %s",
            current_user.username, payload.model_key, payload.context_id, payload.question
        )
        result = answer_question(
            question=payload.question,
            context_id=payload.context_id,
            model_key=payload.model_key,
        )
        logger.info(
            "QA answer: %s (confidence: %.3f, label: %s, auto: %s)",
            result["answer"][:80], result["confidence"],
            result["confidence_label"], result["auto_selected"]
        )
    except Exception as e:
        logger.error("QA error: %s", traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"QA processing error: {str(e)}")

    # Log the interaction
    log = QuestionLog(
        user_id=current_user.id,
        question=payload.question,
        answer=result["answer"],
        confidence=result["confidence"],
        context_id=payload.context_id,
    )
    db.add(log)
    db.commit()

    return QAResponse(**result)


@router.get("/contexts", response_model=List[ContextInfo])
def list_contexts(current_user: User = Depends(get_current_user)):
    """List all available context documents including uploaded ones."""
    return get_available_contexts()


@router.get("/history", response_model=List[QAHistoryItem])
def question_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logs = (
        db.query(QuestionLog)
        .filter(QuestionLog.user_id == current_user.id)
        .order_by(QuestionLog.asked_at.desc())
        .limit(50)
        .all()
    )
    return [QAHistoryItem.model_validate(l) for l in logs]
