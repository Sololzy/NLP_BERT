"""
Pydantic schemas for Plagiarism Checker module.
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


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
    is_checked: bool

    class Config:
        from_attributes = True
