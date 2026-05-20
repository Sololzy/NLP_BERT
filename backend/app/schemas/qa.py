"""
Pydantic schemas for Question Answering module.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class QARequest(BaseModel):
    question: str = Field(..., min_length=3)
    context_id: str = Field(default="general")


class QAResponse(BaseModel):
    answer: str
    confidence: float
    context_used: str
    question: str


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
