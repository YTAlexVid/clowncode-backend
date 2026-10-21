from typing import Optional

from sqlalchemy.orm import Session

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
