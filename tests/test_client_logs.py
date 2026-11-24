from fastapi.testclient import TestClient

from main import app


client = TestClient(app)
ENTRY = {"level": "error", "message": "Failed to load", "page": "/tasks", "time": "2026-11-23T12:00:00Z"}


def test_client_log_batch():
    response = client.post("/client-logs", json={"entries": [ENTRY]})
    assert response.status_code == 202
    assert response.json() == {"accepted": 1}


def test_client_log_validation_and_body_limit():
    assert client.post("/client-logs", json={"entries": []}).status_code == 422
    assert client.post("/client-logs", json={"entries": [{**ENTRY, "level": "fatal"}]}).status_code == 422
    assert client.post("/client-logs", content=b"x" * (64 * 1024 + 1)).status_code == 413
