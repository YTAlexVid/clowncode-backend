"""Run against a disposable PostgreSQL database via TEST_POSTGRES_URL."""
import os
from datetime import datetime, timezone
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from database import Base
import models  # noqa: F401
from models.task import Task
from models.user import User
from repositories.task_repository import SqlAlchemyTaskRepository
from services.task_search_schema import upgrade_task_search_schema


@pytest.fixture
def postgres_search():
    url = os.getenv("TEST_POSTGRES_URL")
    if not url:
        pytest.skip("Set TEST_POSTGRES_URL to a disposable PostgreSQL database")
    admin = create_engine(url)
    assert admin.dialect.name == "postgresql"
    schema = f"search_test_{uuid4().hex}"
    with admin.begin() as conn:
        conn.execute(text(f"CREATE SCHEMA {schema}"))
    engine = create_engine(url, connect_args={"options": f"-csearch_path={schema}"})
    try:
        Base.metadata.create_all(engine)
        upgrade_task_search_schema(engine)
        with Session(engine) as session:
            yield SqlAlchemyTaskRepository(session)
    finally:
        engine.dispose()
        with admin.begin() as conn:
            conn.execute(text(f"DROP SCHEMA {schema} CASCADE"))
        admin.dispose()


def test_index_filters_and_refresh(postgres_search):
    repo = postgres_search
    day = datetime(2026, 12, 1, 23, 59, tzinfo=timezone.utc)
    author = User(username="search_author", email="search@example.org", password_hash="test")
    repo.db.add(author)
    repo.db.flush()
    a = repo.add(Task(title="Масіў", description="Пошук значэння", topic="Arrays",
                      examples=[{"input": "banana"}], test_cases=[{"input": "privatecheckvalue"}],
                      created_at=day, created_by=author.id))
    b = repo.add(Task(title="Another", description="banana", topic="Strings"))

    def search(**kwargs):
        filters = dict(q="", topic=None, author_id=None, date_from=None, date_to=None,
                       sort="relevance", skip=0, limit=20)
        return repo.search(**(filters | kwargs))

    items, total = search(q="МАСІЎ banana", topic="Arrays", author_id=author.id,
                          date_from=day.date(), date_to=day.date())
    assert total == 1 and [item.id for item in items] == [a.id]
    items, total = search(q="banana", sort="title", skip=1, limit=1)
    assert total == 2 and [item.id for item in items] == [a.id]
    assert search(q="privatecheckvalue") == ([], 0)
    b.description = "palindrome"
    repo.update(b)
    assert search(q="palindrome")[0][0].id == b.id
    assert repo.db.execute(text("SELECT to_regclass('ix_tasks_full_text') IS NOT NULL")).scalar_one()
