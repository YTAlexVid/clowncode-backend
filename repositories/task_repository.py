import sqlite3
from datetime import date, datetime, time, timedelta, timezone
from typing import List, Optional

from sqlalchemy import event, func
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session


from logging_config import logger
from models.task import Task
from models.task_search import SEARCH_CONFIG, sqlite_search_rank, task_search_vector
from models.submission import Submission
from repositories.interfaces import ITaskRepository



@event.listens_for(Engine, "connect")
def _register_sqlite_search(connection, _):
    if isinstance(connection, sqlite3.Connection):
        connection.create_function("task_search_rank", 6, sqlite_search_rank, deterministic=True)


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
        search: Optional[str] = None,
        solved_by: Optional[int] = None,
        sort: str = 'id',
    ) -> List[Task]:
        logger.debug(f"DB query: tasks difficulty={difficulty} topic={topic} OFFSET {skip} LIMIT {limit}")
        query = self.db.query(Task)
        if difficulty:
            query = query.filter(Task.difficulty == difficulty)
        if topic:
            query = query.filter(Task.topic == topic)
        if search:
            query = query.filter(Task.title.ilike(f'%{search}%'))
        if solved_by is not None:
            query = query.filter(Task.id.in_(self.db.query(Submission.task_id).filter_by(user_id=solved_by, status='accepted')))
        order = {'id': Task.id, 'title': Task.title, 'difficulty': Task.difficulty}[sort]
        return query.order_by(order, Task.id).offset(skip).limit(limit).all()

    def search(
        self, *, q: str, topic: Optional[str], author_id: Optional[int],
        date_from: Optional[date], date_to: Optional[date], sort: str, skip: int, limit: int,
    ) -> tuple[List[Task], int]:
        query = self.db.query(Task)
        rank = None
        if q:
            if self.db.get_bind().dialect.name == "postgresql":
                vector = task_search_vector(Task)
                terms = func.plainto_tsquery(SEARCH_CONFIG, q)
                query = query.filter(vector.bool_op("@@")(terms))
                rank = func.ts_rank(vector, terms)
            else:
                rank = func.task_search_rank(
                    q, Task.title, Task.description, Task.topic, Task.examples, Task.constraints
                )
                query = query.filter(rank > 0)
        if topic:
            query = query.filter(Task.topic == topic)
        if author_id is not None:
            query = query.filter(Task.created_by == author_id)
        if date_from:
            query = query.filter(Task.created_at >= datetime.combine(date_from, time.min, timezone.utc))
        if date_to and date_to < date.max:
            end = datetime.combine(date_to + timedelta(days=1), time.min, timezone.utc)
            query = query.filter(Task.created_at < end)
        elif date_to:
            query = query.filter(Task.created_at.is_not(None))

        newest = Task.created_at.desc().nulls_last()
        order = {
            "relevance": [rank.desc(), newest] if rank is not None else [newest],
            "newest": [newest],
            "oldest": [Task.created_at.asc().nulls_last()],
            "title": [Task.title.asc()],
        }
        total = query.count()
        items = query.order_by(*order[sort], Task.id).offset(skip).limit(limit).all()
        return items, total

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

    def update(self, task):
        self.db.commit()
        self.db.refresh(task)
        return task

    def delete(self, task):
        self.db.delete(task)
        self.db.commit()
