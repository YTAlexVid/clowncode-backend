from typing import List, Optional

from sqlalchemy.orm import Session

from logging_config import logger
from models.task import Task
from repositories.interfaces import ITaskRepository


class SqlAlchemyTaskRepository(ITaskRepository):
    """Реализация ITaskRepository поверх SQLAlchemy."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, task_id: int) -> Optional[Task]:
        logger.trace(f"DB query: tasks WHERE id={task_id}")
        return self.db.query(Task).filter(Task.id == task_id).first()

    def list(
        self,
        difficulty: Optional[str] = None,
        topic: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Task]:
        logger.debug(f"DB query: tasks difficulty={difficulty} topic={topic} OFFSET {skip} LIMIT {limit}")
        query = self.db.query(Task)
        if difficulty:
            query = query.filter(Task.difficulty == difficulty)
        if topic:
            query = query.filter(Task.topic == topic)
        return query.order_by(Task.id).offset(skip).limit(limit).all()

    def add(self, task: Task) -> Task:
        logger.debug(f"DB insert: task {task.title}")
        try:
            self.db.add(task)
            self.db.commit()
        except Exception:
            self.db.rollback()
            logger.exception(f"DB insert failed for task {task.title}")
            raise
        self.db.refresh(task)
        return task
