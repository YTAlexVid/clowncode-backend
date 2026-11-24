from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import case, distinct, func

from logging_config import logger
from models.submission import Submission
from repositories.interfaces import ISubmissionRepository


class SqlAlchemySubmissionRepository(ISubmissionRepository):
    """Реализация ISubmissionRepository поверх SQLAlchemy."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, submission_id: int) -> Optional[Submission]:
        logger.trace(f"DB query: submissions WHERE id={submission_id}")
        return self.db.query(Submission).filter(Submission.id == submission_id).first()

    def add(self, submission: Submission) -> Submission:
        logger.debug(f"DB insert: submission user={submission.user_id} task={submission.task_id}")
        try:
            self.db.add(submission)
            self.db.commit()
        except Exception:
            self.db.rollback()
            logger.exception("DB insert failed for submission")
            raise
        self.db.refresh(submission)
        return submission

    def history(self, user_id, status=None, task_id=None, language=None, since=None, until=None, skip=0, limit=50):
        query = self.db.query(Submission).filter(Submission.user_id == user_id)
        if status: query = query.filter(Submission.status == status)
        if task_id: query = query.filter(Submission.task_id == task_id)
        if language: query = query.filter(Submission.language == language)
        if since: query = query.filter(Submission.submitted_at >= since)
        if until: query = query.filter(Submission.submitted_at <= until)
        total = query.count()
        return total, query.order_by(Submission.submitted_at.desc(), Submission.id.desc()).offset(skip).limit(limit).all()

    def statistics(self, user_id):
        total, accepted, solved = self.db.query(
            func.count(Submission.id),
            func.sum(case((Submission.status == 'accepted', 1), else_=0)),
            func.count(distinct(case((Submission.status == 'accepted', Submission.task_id)))),
        ).filter(Submission.user_id == user_id).one()
        accepted = accepted or 0
        return {'total': total, 'accepted': accepted, 'solved_tasks': solved, 'success_rate': accepted / total if total else 0.0}
