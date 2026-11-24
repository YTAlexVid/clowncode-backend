from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    task_id = Column(Integer, ForeignKey("tasks.id", ondelete="CASCADE"))
    code = Column(Text, nullable=False)
    language = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False)
    submitted_at = Column(DateTime, server_default=func.now())
    results = relationship('SubmissionResult', cascade='all, delete-orphan', order_by='SubmissionResult.id')


class SubmissionResult(Base):
    __tablename__ = 'submission_results'
    id = Column(Integer, primary_key=True)
    submission_id = Column(Integer, ForeignKey('submissions.id', ondelete='CASCADE'), nullable=False, index=True)
    name = Column(String(100), nullable=False)
    passed = Column(Boolean, nullable=False)
    expected = Column(Text, nullable=False)
    actual = Column(Text, nullable=False)
    runtime_ms = Column(Integer, nullable=False)
