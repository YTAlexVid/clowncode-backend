"""Unit-тесты TaskService, SubmissionService и PlaceholderJudge на подставных репозиториях."""
from typing import Dict, List, Optional

import pytest

from models.submission import Submission
from models.task import Task
from repositories.interfaces import ISubmissionRepository, ITaskRepository
from schemas.submission import SubmissionCreate
from schemas.task import TaskCreate
from services.exceptions import SubmissionNotFoundError, TaskNotFoundError
from services.judge import PlaceholderJudge
from services.submission_service import SubmissionService
from services.task_service import TaskService


class FakeTaskRepo(ITaskRepository):
    def __init__(self, tasks: Optional[List[Task]] = None):
        self.tasks: Dict[int, Task] = {t.id: t for t in (tasks or [])}

    def get_by_id(self, task_id):
        return self.tasks.get(task_id)

    def list(self, difficulty=None, topic=None, skip=0, limit=100):
        items = [
            t for t in self.tasks.values()
            if (difficulty is None or t.difficulty == difficulty) and (topic is None or t.topic == topic)
        ]
        return items[skip:skip + limit]

    def add(self, task):
        task.id = len(self.tasks) + 1
        self.tasks[task.id] = task
        return task


class FakeSubmissionRepo(ISubmissionRepository):
    def __init__(self):
        self.items: Dict[int, Submission] = {}

    def get_by_id(self, submission_id):
        return self.items.get(submission_id)

    def add(self, submission):
        submission.id = len(self.items) + 1
        self.items[submission.id] = submission
        return submission


def make_tasks():
    return [
        Task(id=1, title="A", description="d", difficulty="Easy", topic="Arrays"),
        Task(id=2, title="B", description="d", difficulty="Hard", topic="DP"),
        Task(id=3, title="C", description="d", difficulty="Easy", topic="DP"),
    ]


@pytest.mark.parametrize("kwargs,expected_ids", [
    ({}, [1, 2, 3]),
    ({"difficulty": "Easy"}, [1, 3]),
    ({"topic": "DP"}, [2, 3]),
    ({"difficulty": "Easy", "topic": "DP"}, [3]),
    ({"difficulty": "Medium"}, []),
    ({"skip": 1, "limit": 1}, [2]),
])
def test_task_service_list(kwargs, expected_ids):
    service = TaskService(FakeTaskRepo(make_tasks()))
    assert [t.id for t in service.list_tasks(**kwargs)] == expected_ids


def test_task_service_get_missing_raises():
    service = TaskService(FakeTaskRepo())
    with pytest.raises(TaskNotFoundError):
        service.get_task(1)


def test_task_service_create_sets_author():
    service = TaskService(FakeTaskRepo())
    task = service.create_task(TaskCreate(title="T", description="d", difficulty="Easy"), author_id=7)
    assert task.created_by == 7
    assert task.id == 1


@pytest.mark.parametrize("code,solved", [
    ("def f(a, b):\n    return a + b + 0", True),
    ("pass", False),
    ("", False),
    ("   \n  ", False),
    ("def f():\n    # TODO: write your solution here\n    pass", False),
])
def test_placeholder_judge(code, solved):
    result = PlaceholderJudge().evaluate(make_tasks()[0], "python", code)
    assert (result.status == "accepted") is solved
    assert result.total == 5
    assert (result.passed == result.total) is solved


def make_submission_service():
    return SubmissionService(FakeSubmissionRepo(), FakeTaskRepo(make_tasks()), PlaceholderJudge())


def test_submission_service_create_and_get():
    service = make_submission_service()
    data = SubmissionCreate(task_id=1, language="python", code="def f(a, b):\n    return a + b + 0")
    submission, result = service.create_submission(data, user_id=5)
    assert submission.status == "accepted"
    assert result.passed == 5
    fetched, _ = service.get_submission(submission.id, user_id=5)
    assert fetched.id == submission.id


def test_submission_service_unknown_task():
    service = make_submission_service()
    data = SubmissionCreate(task_id=99, language="python", code="x")
    with pytest.raises(TaskNotFoundError):
        service.create_submission(data, user_id=1)


def test_submission_service_foreign_submission_hidden():
    service = make_submission_service()
    data = SubmissionCreate(task_id=1, language="cpp", code="int main() { return 0; } // ok")
    submission, _ = service.create_submission(data, user_id=1)
    with pytest.raises(SubmissionNotFoundError):
        service.get_submission(submission.id, user_id=2)
