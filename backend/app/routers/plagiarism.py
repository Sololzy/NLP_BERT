"""
Plagiarism Checker router — check text pairs, manage submissions.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.submission import Submission
from app.schemas.plagiarism import (
    PlagiarismCheckRequest,
    PlagiarismCheckResponse,
    SubmissionCreate,
    SubmissionResponse,
)
from app.services.bert_plagiarism import check_plagiarism
from app.utils.security import get_current_user, require_role

router = APIRouter(prefix="/api/plagiarism", tags=["Plagiarism Checker"])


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
    """Submit an assignment (student)."""
    submission = Submission(
        student_id=current_user.id,
        student_name=current_user.full_name,
        title=payload.title,
        content=payload.content,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return SubmissionResponse.model_validate(submission)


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
