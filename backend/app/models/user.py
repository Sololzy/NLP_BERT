"""
User model — supports 'student' and 'teacher' roles.
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(String(10), nullable=False, default="student")  # "student" | "teacher"
    created_at = Column(DateTime, default=datetime.utcnow)
