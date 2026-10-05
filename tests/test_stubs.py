"""Заготовки роутеров auth/tasks/submissions подключены и отвечают 501."""
import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("method,path", [
    ("post", "/auth/register"),
    ("post", "/auth/login"),
    ("get", "/tasks/"),
    ("get", "/tasks/1"),
    ("post", "/tasks/"),
    ("post", "/submissions/"),
    ("get", "/submissions/1"),
])
def test_stub_returns_501(method, path):
    response = getattr(client, method)(path)
    assert response.status_code == 501
