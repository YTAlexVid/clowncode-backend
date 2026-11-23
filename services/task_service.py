from typing import List, Optional

from logging_config import logger
from models.task import Task
from repositories.interfaces import ITaskRepository
from schemas.task import TaskCreate
from services.exceptions import TaskNotFoundError


class TaskService:
    """Бизнес-логика каталога задач."""

    def __init__(self, repository: ITaskRepository):
        self.repository = repository

    def list_tasks(
        self,
        difficulty: Optional[str] = None,
        topic: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Task]:
        logger.debug(f"Fetching tasks: difficulty={difficulty} topic={topic} skip={skip} limit={limit}")
        return self.repository.list(difficulty=difficulty, topic=topic, skip=skip, limit=limit)

    def get_task(self, task_id: int) -> Task:
        logger.debug(f"Fetching task id={task_id}")
        task = self.repository.get_by_id(task_id)
        if task is None:
            logger.warning(f"Task not found: id={task_id}")
            raise TaskNotFoundError()
        return task

    def create_task(self, data: TaskCreate, author_id: int) -> Task:
        logger.info(f"Creating task: {data.title} (author id={author_id})")
        task = Task(
            title=data.title,
            description=data.description,
            difficulty=data.difficulty,
            topic=data.topic,
            examples=[e.model_dump(exclude_none=True) for e in data.examples],
            constraints=data.constraints,
            starter_code=data.starter_code,
            test_cases=[e.model_dump(exclude_none=True) for e in data.test_cases],
            created_by=author_id,
        )
        task = self.repository.add(task)
        logger.info(f"Task created with id={task.id}")
        return task
