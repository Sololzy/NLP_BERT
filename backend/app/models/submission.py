"""
Submission model — student homework uploads.
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey
from app.database import Base


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    student_name = Column(String(100), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    file_path = Column(String(500), nullable=True)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    plagiarism_score = Column(Float, nullable=True)        # Teacher-checked score
    auto_plagiarism_score = Column(Float, nullable=True)   # Auto cross-check score
    is_checked = Column(Boolean, default=False)
