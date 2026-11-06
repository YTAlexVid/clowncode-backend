# ClownCode — Backend

Бэкенд веб-платформы для практики алгоритмического программирования **ClownCode** — русскоязычного аналога LeetCode.

## Описание проекта

ClownCode позволяет пользователям решать алгоритмические задачи прямо в браузере с автоматической проверкой решений. Платформа поддерживает несколько языков программирования и ведёт историю решений каждого пользователя.

## Стек технологий

| Технология | Версия | Назначение |
|---|---|---|
| Python | 3.11 | Язык разработки |
| FastAPI | 0.111 | Web-фреймворк |
| SQLAlchemy | 2.0 | ORM |
| PostgreSQL | 15 | База данных |
| Pydantic | 2.7 | Валидация данных |
| Loguru | 0.7 | Логирование |
| Docker | latest | Контейнеризация |
| Judge0 API | — | Выполнение кода |

## Роли пользователей и варианты использования

### Гость
- Регистрация в системе
- Вход в систему
- Просмотр каталога задач

### Авторизованный пользователь
- Вход в систему
- Просмотр каталога задач с фильтрацией
- Решение задачи (Python, JavaScript, Java, C++)
- Просмотр личного профиля и статистики
- Добавление собственных задач

### Администратор
- Удаление задач
- Управление пользователями
- Модерация пользовательских задач

### Диаграмма вариантов использования

![Use Case Diagram](docs/usecase-diagram.png)

## Схема БД — ER диаграмма

![ER Diagram](docs/er-diagram.png)

**Таблицы:**
- `users` — пользователи (id, username, email, password_hash, created_at)
- `tasks` — задачи (id, title, description, difficulty, topic, examples, constraints, starter_code, created_by)
- `submissions` — решения (id, user_id, task_id, code, language, status, submitted_at)

SQL-скрипты для генерации таблиц: [`sql/init.sql`](sql/init.sql)

## API

Полное описание эндпоинтов: [API_DESCRIPTION.md](docs/API_DESCRIPTION.md)

### Основные эндпоинты

| Метод | Путь | Описание |
|---|---|---|
| POST | `/users/` | Создать пользователя |
| GET | `/users/` | Получить список пользователей |
| GET | `/users/{id}` | Получить пользователя по ID |
| PUT | `/users/{id}` | Обновить пользователя |
| DELETE | `/users/{id}` | Удалить пользователя |
| POST | `/auth/register` | Регистрация |
| POST | `/auth/login` | Вход (JWT) |
| GET | `/auth/me` | Текущий пользователь (нужен JWT) |
| GET | `/tasks/` | Каталог задач (фильтры `difficulty`, `topic`, пагинация `skip`/`limit`) |
| GET | `/tasks/{id}` | Задача по ID |
| POST | `/tasks/` | Создать задачу (нужен JWT) |
| POST | `/submissions/` | Отправить решение (нужен JWT) |
| GET | `/submissions/{id}` | Статус и результат решения (нужен JWT, только автор) |
| GET | `/chat/messages` | История группового чата (нужен JWT, параметры `limit`, `before_id`) |
| WS | `/ws/chat?token=<JWT>` | Групповой чат в реальном времени ([протокол](docs/CHAT_PROTOCOL.md)) |

После запуска интерактивная документация доступна по адресу: `http://localhost:8000/docs`

## Документация API: Swagger / OpenAPI

Документация генерируется FastAPI автоматически из кода (роутеры, Pydantic-схемы, `summary`/`description`/`responses`) и не требует отдельной поддержки.

| Что | Адрес |
|---|---|
| Swagger UI (интерактивная документация) | `http://localhost:8000/docs` |
| ReDoc (чтение без возможности отправки запросов) | `http://localhost:8000/redoc` |
| OpenAPI-схема (JSON) | `http://localhost:8000/openapi.json` |
| Копия схемы в репозитории | [`docs/openapi.json`](docs/openapi.json) |

### Как пользоваться Swagger UI

1. Запустить сервер (`uvicorn main:app --reload`) и открыть `http://localhost:8000/docs`.
2. Эндпоинты сгруппированы по тегам: `auth`, `users`, `tasks`, `submissions`, `chat`. Раскройте нужный эндпоинт, чтобы увидеть описание, параметры, схему тела запроса и возможные коды ответов.
3. Нажмите **Try it out**, заполните поля (в телах запросов подставлены примеры) и нажмите **Execute**. Ниже появятся curl-команда, код и тело ответа.
4. Для защищенных эндпоинтов (например, `GET /auth/me`):
   1. выполните `POST /auth/register`, затем `POST /auth/login`;
   2. скопируйте значение `access_token` из ответа;
   3. нажмите **Authorize** (вверху справа), вставьте токен (только сам токен, без слова `Bearer`) и подтвердите;
   4. теперь запросы к защищенным эндпоинтам отправляются с заголовком `Authorization: Bearer <token>`.
5. Коды ответов: `201` создано, `204` без тела, `400` пользователь уже существует, `401` неверные данные или токен, `404` не найдено, `422` ошибка валидации.

### Как использовать сгенерированную схему

- **Обновить `docs/openapi.json`** после изменения API: `python scripts/export_openapi.py`.
- **Импортировать в Postman или Insomnia**: Import → File (или Link `http://localhost:8000/openapi.json`). Будет создана коллекция со всеми запросами.
- **Сгенерировать клиент**: например, `npx openapi-typescript docs/openapi.json -o src/api/schema.ts` (типы для frontend) или `openapi-generator-cli generate -i docs/openapi.json -g typescript-axios -o generated`.
- **Описание в коде**: для нового эндпоинта достаточно задать `summary`, `description`, `response_model` и `responses` в декораторе роутера, после перезапуска он появится в Swagger UI.

![Swagger UI](docs/swagger-ui.png)

## Аутентификация (JWT)

Подробно: [docs/JWT_AUTH.md](docs/JWT_AUTH.md).

## Логирование

Подробно: [docs/LOGGING.md](docs/LOGGING.md). Кратко: loguru, файл `log/log.txt` с ротацией по размеру; папка `log/` в `.gitignore` и в репозиторий не попадает.

## Запуск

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

## Работа с клиентом на другой машине

Сервер запускается с `--host 0.0.0.0`, порт 8000 открывается в брандмауэре, клиент указывает адрес сервера в `VITE_API_URL`. Машины объединены VPN (Tailscale). Подробная пошаговая инструкция: [NETWORK.md в репозитории frontend](https://github.com/YTAlexVid/clowncode-frontend/blob/main/docs/NETWORK.md). CORS настраивается переменной `CORS_ORIGINS`.

## Групповой чат

Чат поддержки работает на WebSocket: клиент подключается к `ws://<host>:8000/ws/chat?token=<JWT>`, сообщения рассылаются всем, кто online, и сохраняются в таблицу `chat_messages`. При открытии страницы клиент загружает историю запросом `GET /chat/messages` (последние 50 сообщений, `before_id` для подгрузки старых).

- Протокол кадров (`presence`, `user_joined`, `user_left`, `message`, `error`) и коды закрытия: [docs/CHAT_PROTOCOL.md](docs/CHAT_PROTOCOL.md).
- Описание HTTP-эндпоинта истории: [docs/API_DESCRIPTION.md](docs/API_DESCRIPTION.md#чат-chat-и-wschat).
- В Swagger UI виден только `GET /chat/messages` (тег `chat`), WebSocket Swagger не показывает.
- Проверить вручную: войти через `POST /auth/login`, открыть два клиента на `/ws/chat?token=...` и отправить `{"type": "message", "text": "hi"}`.

## Каталог задач и проверка решений

- `GET /tasks/` отдает каталог из БД. Стартовые данные загружает `python scripts/seed_tasks.py` (идемпотентно: новые задачи добавляются, у существующих обновляются условие, примеры, ограничения и шаблоны кода). Задачи описаны в `scripts/task_catalog.py` в стиле LeetCode: условие, примеры с пояснениями, ограничения и шаблон решения на Python, JavaScript, Java и C++ с сигнатурой под конкретную задачу.
- Если БД создана раньше, ничего вручную менять не нужно: `seed_tasks.py` сам добавляет недостающие колонки (`topic`, `examples`, `constraints`, `starter_code`). Для PostgreSQL тип колонок JSON (в `sql/init.sql` JSONB).
- `POST /submissions/` сохраняет решение и возвращает результат проверки. Проверку выполняет `PlaceholderJudge` (`services/judge.py`): это **учебная заглушка**, код не запускается. Решение, совпадающее с шаблоном задачи, с маркером `TODO` или почти пустое считается `wrong_answer`, остальные принимаются (`accepted`). Реальный запуск тестов (Judge0 из стека проекта) подключается заменой реализации интерфейса `IJudge`, роутеры и сервис менять не нужно.
- Чужие решения недоступны: `GET /submissions/{id}` возвращает `404`, если решение принадлежит другому пользователю.

## Тесты

```bash
pytest tests/ -v
```

В наборе: unit-тесты сервисов (включая параметризованные), интеграционные тесты `/auth`, `/tasks`, `/submissions` через TestClient на SQLite (`tests/test_integration_tasks.py`), тесты чата: unit-тесты `ConnectionManager` и `ChatService` на поддельном WebSocket (`tests/test_connection_manager.py`, `tests/test_chat_service.py`), интеграционные тесты `/ws/chat` через `TestClient.websocket_connect` (`tests/test_chat_ws.py`) и `GET /chat/messages` (`tests/test_chat_history.py`).

## Ссылки

- Репозиторий backend: https://github.com/YTAlexVid/clowncode-backend
- Репозиторий frontend: https://github.com/YTAlexVid/clowncode-frontend
- Jira: https://clowncodeproject.atlassian.net
