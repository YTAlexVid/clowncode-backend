from types import SimpleNamespace

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from dependencies import get_current_user
from main import app
from models.task import Task


def test_hidden_cases_are_restricted_to_administrators():
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    with factory() as db:
        db.add(Task(id=1, title='Task', description='Example', difficulty='Easy', test_cases=[]))
        db.commit()
    def session():
        with factory() as db:
            yield db
    previous = dict(app.dependency_overrides)
    app.dependency_overrides[get_db] = session
    client = TestClient(app)
    try:
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=1, role='user')
        assert client.get('/tasks/1/test-cases').status_code == 403
        assert client.put('/tasks/1/test-cases', json={'test_cases': []}).status_code == 403
        assert 'test_cases' not in client.get('/tasks/1').json()
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=2, role='admin')
        cases = {'test_cases': [{'input': '2 3', 'output': '5'}]}
        assert client.put('/tasks/1/test-cases', json=cases).status_code == 200
        assert client.get('/tasks/1/test-cases').json() == cases
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)
