from typing import List, Optional

from logging_config import logger
from models.task import Task
from repositories.interfaces import ITaskRepository
from schemas.task import TaskCreate, TaskSearchFilters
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
        search: Optional[str] = None,
        solved_by: Optional[int] = None,
        sort: str = 'id',
    ) -> List[Task]:
        logger.debug(f"Fetching tasks: difficulty={difficulty} topic={topic} skip={skip} limit={limit}")
        options = dict(difficulty=difficulty, topic=topic, skip=skip, limit=limit)
        if search is not None: options['search'] = search
        if solved_by is not None: options['solved_by'] = solved_by
        if sort != 'id': options['sort'] = sort
        return self.repository.list(**options)

    def search_tasks(self, filters: TaskSearchFilters) -> tuple[List[Task], int]:
        return self.repository.search(**filters.model_dump())

    def get_task(self, task_id: int) -> Task:
        logger.debug(f"Fetching task id={task_id}")
        task = self.repository.get_by_id(task_id)
        if task is None:
            logger.warning(f"Task not found: id={task_id}")
            raise TaskNotFoundError()
        return task

    def update_task(self, task_id: int, data: TaskCreate) -> Task:
        task = self.get_task(task_id)
        for key, value in data.model_dump().items():
            setattr(task, key, value)
        return self.repository.update(task)

    def delete_task(self, task_id: int) -> None:
        self.repository.delete(self.get_task(task_id))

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
