"""
Question-Answering router — ask questions, list contexts, view history.
"""
import logging
import traceback
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.question_log import QuestionLog
from app.schemas.qa import QARequest, QAResponse, QAHistoryItem, ContextInfo
from app.services.bert_qa import answer_question, get_available_contexts
from app.utils.security import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/qa", tags=["Question Answering"])


@router.post("/ask", response_model=QAResponse)
def ask_question_endpoint(
    payload: QARequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        logger.info("QA request from user %s: %s", current_user.username, payload.question)
        result = answer_question(payload.question, payload.context_id)
        logger.info("QA answer: %s (confidence: %s)", result["answer"], result["confidence"])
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
