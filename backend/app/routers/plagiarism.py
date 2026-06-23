"""
Plagiarism Checker router — check text pairs, manage submissions.

Improvements:
- Auto cross-check against all existing submissions on submit
- Returns cross_check_results with top similar submissions
- Updates plagiarism_score automatically
"""
import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.submission import Submission
from app.services.bert_plagiarism import check_plagiarism, cross_check_submissions
from app.utils.security import get_current_user, require_role

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/plagiarism", tags=["Plagiarism Checker"])


# ── Schemas ──────────────────────────────────────────────

class PlagiarismCheckRequest(BaseModel):
    text_source: str = Field(..., min_length=10, description="Original/reference text")
    text_target: str = Field(..., min_length=10, description="Text to check for plagiarism")
    threshold: float = Field(default=0.75, ge=0.0, le=1.0)


class FlaggedPair(BaseModel):
    sentence_source: str
    sentence_target: str
    similarity: float
    source_index: int
    target_index: int


class PlagiarismCheckResponse(BaseModel):
    overall_similarity: float
    plagiarism_percentage: float
    flagged_pairs: List[FlaggedPair]
    total_sentences_source: int
    total_sentences_target: int
    threshold_used: float


class CrossCheckResult(BaseModel):
    submission_id: int
    title: str
    student_name: str
    similarity_score: float
    is_flagged: bool


class SubmissionCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    content: str = Field(..., min_length=10)


class SubmissionResponse(BaseModel):
    id: int
    student_id: int
    student_name: str
    title: str
    content: str
    submitted_at: datetime
    plagiarism_score: Optional[float]
    auto_plagiarism_score: Optional[float]
    is_checked: bool
    cross_check_results: Optional[List[CrossCheckResult]] = None

    class Config:
        from_attributes = True


# ── Endpoints ────────────────────────────────────────────

@router.post("/check", response_model=PlagiarismCheckResponse)
def check_texts(
    payload: PlagiarismCheckRequest,
    current_user: User = Depends(get_current_user),
):
    """Compare two texts for semantic plagiarism."""
    result = check_plagiarism(payload.text_source, payload.text_target, payload.threshold)
    return PlagiarismCheckResponse(**result)


@router.post("/submissions", response_model=SubmissionResponse, status_code=201)
def create_submission(
    payload: SubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Submit an assignment (student).

    Automatically runs cross-submission plagiarism check against all
    existing submissions and stores the highest similarity score.
    """
    # Get all existing submissions (excluding the current user's own old ones for fairness,
    # but teachers want to see cross-student comparison, so we check all)
    existing_subs = db.query(Submission).all()
    existing_data = [
        {
            "id": s.id,
            "title": s.title,
            "content": s.content,
            "student_name": s.student_name,
        }
        for s in existing_subs
    ]

    # Run cross-check
    cross_results = []
    auto_score = None
    if existing_data:
        try:
            cross_results = cross_check_submissions(
                new_content=payload.content,
                existing_submissions=existing_data,
                threshold=0.70,
                top_n=5,
            )
            # Auto-plagiarism score = highest similarity found
            if cross_results:
                auto_score = round(cross_results[0]["similarity_score"] * 100, 2)
                logger.info(
                    "Cross-check for '%s': highest similarity = %.1f%% (vs '%s')",
                    payload.title, auto_score, cross_results[0]["title"]
                )
        except Exception as e:
            logger.warning("Cross-check failed (non-critical): %s", e)

    # Create submission
    submission = Submission(
        student_id=current_user.id,
        student_name=current_user.full_name,
        title=payload.title,
        content=payload.content,
        auto_plagiarism_score=auto_score,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    response = SubmissionResponse.model_validate(submission)
    response.cross_check_results = [CrossCheckResult(**r) for r in cross_results]
    return response


@router.get("/submissions", response_model=List[SubmissionResponse])
def list_submissions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List submissions — students see only their own, teachers see all."""
    query = db.query(Submission)
    if current_user.role == "student":
        query = query.filter(Submission.student_id == current_user.id)
    submissions = query.order_by(Submission.submitted_at.desc()).all()
    return [SubmissionResponse.model_validate(s) for s in submissions]


@router.post("/check-submission/{submission_id}", response_model=PlagiarismCheckResponse)
def check_submission(
    submission_id: int,
    payload: PlagiarismCheckRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("teacher")),
):
    """Check a specific submission against reference text (teacher only)."""
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    result = check_plagiarism(
        payload.text_source,
        submission.content,
        payload.threshold,
    )

    # Update submission with plagiarism score
    submission.plagiarism_score = result["plagiarism_percentage"]
    submission.is_checked = True
    db.commit()

    return PlagiarismCheckResponse(**result)


@router.get("/cross-check/{submission_id}", response_model=List[CrossCheckResult])
def cross_check_submission(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("teacher")),
):
    """
    Run cross-submission check for a specific submission against all others.
    Teacher only.
    """
    target_sub = db.query(Submission).filter(Submission.id == submission_id).first()
    if not target_sub:
        raise HTTPException(status_code=404, detail="Submission not found")

    # All other submissions
    other_subs = db.query(Submission).filter(Submission.id != submission_id).all()
    existing_data = [
        {
            "id": s.id,
            "title": s.title,
            "content": s.content,
            "student_name": s.student_name,
        }
        for s in other_subs
    ]

    results = cross_check_submissions(
        new_content=target_sub.content,
        existing_submissions=existing_data,
        threshold=0.60,
        top_n=10,
    )
    return [CrossCheckResult(**r) for r in results]
