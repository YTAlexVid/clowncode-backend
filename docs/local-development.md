# Локальная разработка без Docker

Запуск сервера на своей машине без контейнеров. Запуск всей системы в Docker — в [`deployment.md`](deployment.md).

```bash
# Создать окружение (нужен Python 3.11-3.12, на 3.13/3.14 часть зависимостей не собирается)
uv venv --python 3.12
uv pip install -r requirements.txt   # или: pip install -r requirements.txt

# Создать .env файл
cp .env.example .env

# Применить схему БД
psql -U postgres -d clowncode -f sql/init.sql

# Загрузить стартовый каталог задач (12 задач, скрипт можно запускать повторно)
python scripts/seed_tasks.py

# Запустить сервер (0.0.0.0 - чтобы клиент с другой машины мог подключиться)
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Переменные окружения (`.env`): `DATABASE_URL`, `SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `CORS_ORIGINS` (адреса клиентов через запятую, по умолчанию `*`), `LOG_ROTATION` (по умолчанию `1 MB`).
Для локальной проверки без PostgreSQL: `DATABASE_URL=sqlite:///./clowncode.db`.

## Тесты

```bash
pytest tests/ -v
```

В наборе: unit-тесты сервисов (включая параметризованные), интеграционные тесты `/auth`, `/tasks`, `/submissions` через TestClient на SQLite (`tests/test_integration_tasks.py`), тесты чата: unit-тесты `ConnectionManager` и `ChatService` на поддельном WebSocket (`tests/test_connection_manager.py`, `tests/test_chat_service.py`), интеграционные тесты `/ws/chat` через `TestClient.websocket_connect` (`tests/test_chat_ws.py`) и `GET /chat/messages` (`tests/test_chat_history.py`).
