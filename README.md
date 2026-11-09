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
