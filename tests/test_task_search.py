from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from database import Base, get_db
from main import app
from models.task import Task
from sqlalchemy.orm import Session
from services.task_search_schema import upgrade_task_search_schema


@pytest.fixture
def search_client(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'search.db'}")
    Base.metadata.create_all(engine)

    def get_test_db():
        with Session(engine) as session:
            yield session

    previous = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = get_test_db
    try:
        with TestClient(app) as client:
            yield client, engine
    finally:
        if previous is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous
        engine.dispose()


def test_search_matches_public_text_and_combines_filters(search_client):
    client, engine = search_client

    task = Task(
        title="Масіў", description="Пошук у даных", topic="Arrays",
        examples=[{"input": "banana"}], constraints=["ліміт"],
        test_cases=[{"input": "hidden"}],
        created_at=datetime(2026, 11, 23, 23, 59, tzinfo=timezone.utc),
    )
    with Session(engine) as session:
        session.add(task)
        session.commit()
        task_id = task.id

    response = client.get("/tasks/search", params={
        "q": "МАСІЎ banana ліміт", "topic": "Arrays",
        "date_from": "2026-11-23", "date_to": "2026-11-23", "limit": 1,
    })
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["items"]] == [task_id]
    assert response.json()["total"] == 1
    assert client.get("/tasks/search?q=hidden").json() == {"items": [], "total": 0}
    assert client.get("/tasks/search?date_from=2027-01-01&date_to=2026-01-01").status_code == 422


def test_upgrade_preserves_unknown_creation_dates():
    engine = create_engine("sqlite://")
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE tasks (id INTEGER PRIMARY KEY)"))
        connection.execute(text("INSERT INTO tasks (id) VALUES (1)"))
    upgrade_task_search_schema(engine)
    upgrade_task_search_schema(engine)
    with engine.connect() as connection:
        assert connection.execute(text("SELECT created_at FROM tasks")).scalar_one() is None
