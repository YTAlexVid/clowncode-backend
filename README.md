# ClownCode — серверная часть

[![CI](https://github.com/YTAlexVid/clowncode-backend/actions/workflows/ci.yml/badge.svg)](https://github.com/YTAlexVid/clowncode-backend/actions/workflows/ci.yml)

Серверная часть ИС «ClownCode» — веб-платформы для практики алгоритмического программирования: пользователи решают задачи из каталога прямо в браузере, отправляют решения на проверку, общаются в групповом чате.

**Стек:** Python 3.12, FastAPI, SQLAlchemy, PostgreSQL 15 — обоснование и версии в [ADR-0001](docs/adr/ADR-0001-technology-stack.md). Архитектура — [ADR-0002](docs/adr/ADR-0002-layered-monolith.md).

## Быстрый старт

Нужен только Docker (Docker Desktop или Docker Engine с Compose v2). Docker должен быть запущен.

Репозитории `backend` и `frontend` клонируются рядом в одну папку под этими именами:

```bash
mkdir clowncode && cd clowncode
git clone https://github.com/YTAlexVid/clowncode-backend.git backend
git clone https://github.com/YTAlexVid/clowncode-frontend.git frontend
```

Запуск:

```bash
cd backend/deploy
cp .env.example .env          # один раз; задайте DB_PASSWORD и SECRET_KEY
docker compose up --build
```

**Проверка:** откройте http://localhost:8080 — страница показывает форму входа ClownCode. Ответ API: `curl http://localhost:8080/api/health` → `{"status":"UP"}`. Документация API: http://localhost:8080/api/docs.

Остановить: `Ctrl+C`, затем `docker compose down`. Подробная инструкция и типичные проблемы — [`docs/deployment.md`](docs/deployment.md).

Compose собирает [образ PostgreSQL](deploy/postgres/Dockerfile), [образ API](Dockerfile)
и [образ клиента](https://github.com/YTAlexVid/clowncode-frontend/blob/main/Dockerfile).
Данные БД лежат в томе `db-data`, аватары — в `media-data`. Для проверки повторного
запуска выполните `docker compose down`, затем `docker compose up -d --wait`.
Флаг `-v` удаляет данные обоих томов.

После первого запуска загрузите примеры командой
`docker compose exec backend python scripts/seed_tasks.py`.
На Windows в CMD скопируйте настройки через `copy .env.example .env`.

## Структура репозитория

| Папка | Содержимое |
| --- | --- |
| `api/` | Контракт API [`openapi.yaml`](api/openapi.yaml) — договор между сервером и клиентом |
| `deploy/` | Docker Compose всей системы, образец переменных окружения |
| `docs/` | Документация проекта — [оглавление](docs/README.md) |
| `routers/`, `services/`, `repositories/`, `models/`, `schemas/` | Исходный код сервера: слои от HTTP до базы данных |
| `scripts/` | Загрузка каталога задач, экспорт схемы OpenAPI |
| `sql/` | SQL-скрипт создания таблиц |
| `tests/` | Автотесты |

## API и роли

JWT передаётся в `Authorization: Bearer <token>`. При проверке прав сервер
использует актуальную роль пользователя из БД; роль в JWT предназначена для клиента.

| Доступ | Операции |
| --- | --- |
| Гость | Регистрация и вход, подтверждение email, просмотр каталога и `GET /health` |
| Пользователь | Профиль, публичный список участников, собственные решения, групповой и личный чат; фильтр каталога `solved=true` |
| Администратор | Всё выше, управление пользователями и задачами, доступ к скрытым тестам задач |

Эта таблица описывает совместную сборку веток ролей, задач, подтверждения email
и личных сообщений. Список пользователей доступен после входа и содержит только
публичные поля; изменение чужого профиля и удаление пользователя требует роли
администратора. Для смены email используется отдельный маршрут подтверждения.
Роли `user` и `admin` задаются в таблице пользователей. Для существующей PostgreSQL
БД примените [`sql/001_user_roles.sql`](sql/001_user_roles.sql); `create_all` не
обновляет уже существующие таблицы. Создать администратора можно командой
`python -m scripts.seed_admin` с переменными `ADMIN_USERNAME`, `ADMIN_EMAIL` и
`ADMIN_PASSWORD`; скрипт не повышает права существующего пользователя. Созданный
оператором администратор считается подтверждённым.

Полная вертикаль задач: [`routers/tasks.py`](routers/tasks.py) →
[`schemas/task.py`](schemas/task.py) и [`services/task_service.py`](services/task_service.py) →
[`repositories/task_repository.py`](repositories/task_repository.py) →
[`models/task.py`](models/task.py). Фильтры каталога: `difficulty`, `topic`,
`search`, `solved`, `sort`, `skip`, `limit`; создание и изменение проходят
валидацию Pydantic. Сервисные и интеграционные тесты находятся в
[`tests/test_task_services.py`](tests/test_task_services.py) и
[`tests/test_integration_tasks.py`](tests/test_integration_tasks.py).

### Полнотекстовый поиск задач

`GET /tasks/search` доступен без входа. Он ищет слова по заголовку, условию,
теме, тексту публичных примеров и ограничениям. Скрытые тесты и шаблоны кода
в поиске не участвуют. PostgreSQL использует конфигурацию `simple` и индекс GIN.
Поиск не зависит от регистра, учитывает все слова запроса и работает без
привязки к морфологии одного языка.

| Параметр | Назначение |
| --- | --- |
| `q` | Поисковая строка до 200 символов. Пустая строка оставляет только фильтры. |
| `topic` | Точное название темы, например `Arrays`. |
| `author_id` | Положительный ID автора задачи. |
| `date_from`, `date_to` | Включительные даты создания в формате `YYYY-MM-DD` по UTC. Задачи без сохранённой даты исключаются при фильтрации по дате. |
| `sort` | `relevance` (по умолчанию), `newest`, `oldest`, `title`. Без поисковой строки `relevance` сортирует по свежести. |
| `skip`, `limit` | Смещение (по умолчанию 0), размер страницы (по умолчанию 20, от 1 до 100). |

Ответ содержит `items` и `total` (число совпадений до разбиения на страницы).
Для пустой выдачи API возвращает `{"items":[],"total":0}`. При неверном диапазоне
дат возвращается HTTP 422. Поле `created_at` равно `null` для старых задач без
известной даты создания. Колонка и индекс добавляются при запуске backend.

```bash
curl 'http://localhost:8080/api/tasks/search?q=sum&topic=Arrays&sort=relevance&limit=10'
```

### Язык интерфейса

`GET /preferences/language` возвращает `{"language":"en"}`, если язык ещё не задан.
`PUT /preferences/language` принимает `{"language":"ru"}` и сохраняет выбранный
язык в cookie `lang` на год. Доступные коды: `en`, `ru`, `be`. В Docker клиент
и API работают через один адрес. При запуске Vite на другом порту укажите точный
адрес клиента, например `CORS_ORIGINS=http://localhost:3000`, и используйте
одинаковое имя хоста для Vite и API.

## Разработка

Запуск без Docker, тесты и обновление контракта API — в [`docs/local-development.md`](docs/local-development.md). Кратко:

```bash
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
DATABASE_URL=sqlite:///./clowncode.db uvicorn main:app --reload    # сервер на SQLite
pytest                                                              # тесты
python scripts/export_openapi.py                                    # обновить api/openapi.yaml
```

Нужен Python 3.12: на 3.13 и новее часть зависимостей не собирается.

## Документация

- [Оглавление документации](docs/README.md)
- [Правила работы с репозиторием](CONTRIBUTING.md): ветки, коммиты, pull request, ревью, релизы
- [Контракт API](api/openapi.yaml) и [описание эндпоинтов](docs/api-description.md)
- [База данных](docs/database.md), [развёртывание](docs/deployment.md)
- [Архитектура C4](docs/c4/README.md), [матрица трассируемости](docs/requirements/traceability.md)

## Команда

| Участник | Роль |
| --- | --- |
| Сахарчук Александр | Team lead, Scrum master |
| Большакова Анна | Разработчик |
| Константинова Елизавета | Разработчик |
| Абрамчик Артём | Разработчик |

Курсовой проект по дисциплине «Технологии программирования», БГУ, ФПМИ. Репозиторий клиента: https://github.com/YTAlexVid/clowncode-frontend. Доска: https://clowncodeproject.atlassian.net.
