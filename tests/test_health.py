from fastapi.testclient import TestClient

import main
from main import app

client = TestClient(app)


def test_health_up():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "UP"}


def test_health_down_when_database_unavailable(monkeypatch):
    class BrokenEngine:
        def connect(self):
            raise RuntimeError("database is down")

    monkeypatch.setattr(main, "engine", BrokenEngine())
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json() == {"status": "DOWN"}
