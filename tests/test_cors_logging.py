"""CORS для клиента на другой машине и ротация файлов логов."""
import os

from fastapi.testclient import TestClient

from logging_config import logger, setup_logging
from main import app

client = TestClient(app)


def test_cors_preflight_allows_client_origin():
    response = client.options(
        "/auth/login",
        headers={
            "Origin": "http://100.64.0.2:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type,authorization",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "*"


def test_cors_header_on_simple_request():
    response = client.get("/", headers={"Origin": "http://100.64.0.2:5173"})
    assert response.headers["access-control-allow-origin"] == "*"


def test_log_rotation_creates_several_files(tmp_path):
    log_file = str(tmp_path / "log.txt")
    setup_logging(rotation="5 KB", log_file=log_file)
    try:
        for i in range(300):
            logger.debug(f"rotation test line {i} " + "x" * 40)
        logger.complete()
    finally:
        setup_logging()  # возвращаем обычную конфигурацию
    files = [f for f in os.listdir(tmp_path) if f.startswith("log") and f.endswith(".txt")]
    assert len(files) >= 2
