"""
Dashboard router — statistics and analytics for teachers.
"""
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.submission import Submission
from app.models.question_log import QuestionLog
from app.utils.security import get_current_user, require_role

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/stats")
def get_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("teacher")),
):
    """Overall statistics for the teacher dashboard."""
    total_questions = db.query(QuestionLog).count()
    total_submissions = db.query(Submission).count()
    checked_submissions = db.query(Submission).filter(Submission.is_checked == True).count()

    avg_plagiarism = (
        db.query(func.avg(Submission.plagiarism_score))
        .filter(Submission.is_checked == True)
        .scalar()
    ) or 0.0

    total_students = db.query(User).filter(User.role == "student").count()
    total_teachers = db.query(User).filter(User.role == "teacher").count()

    return {
        "total_questions": total_questions,
        "total_submissions": total_submissions,
        "checked_submissions": checked_submissions,
        "unchecked_submissions": total_submissions - checked_submissions,
        "avg_plagiarism_score": round(avg_plagiarism, 2),
        "total_students": total_students,
        "total_teachers": total_teachers,
    }


@router.get("/top-questions")
def top_questions(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("teacher")),
):
    """Top 10 most frequently asked questions."""
    results = (
        db.query(
            QuestionLog.question,
            func.count(QuestionLog.id).label("count"),
            func.avg(QuestionLog.confidence).label("avg_confidence"),
        )
        .group_by(QuestionLog.question)
        .order_by(func.count(QuestionLog.id).desc())
        .limit(10)
        .all()
    )
    return [
        {
            "question": r.question,
            "count": r.count,
            "avg_confidence": round(r.avg_confidence, 4) if r.avg_confidence else 0,
        }
        for r in results
    ]


@router.get("/recent-activity")
def recent_activity(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("teacher")),
):
    """Recent activity feed — latest questions and submissions."""
    recent_questions = (
        db.query(QuestionLog)
        .order_by(QuestionLog.asked_at.desc())
        .limit(10)
        .all()
    )
    recent_submissions = (
        db.query(Submission)
        .order_by(Submission.submitted_at.desc())
        .limit(10)
        .all()
    )

    activities = []
    for q in recent_questions:
        user = db.query(User).filter(User.id == q.user_id).first()
        activities.append({
            "type": "question",
            "user": user.full_name if user else "Unknown",
            "content": q.question[:100],
            "timestamp": q.asked_at.isoformat(),
        })
    for s in recent_submissions:
        activities.append({
            "type": "submission",
            "user": s.student_name,
            "content": s.title,
            "timestamp": s.submitted_at.isoformat(),
        })

    # Sort by timestamp descending
    activities.sort(key=lambda x: x["timestamp"], reverse=True)
    return activities[:15]
