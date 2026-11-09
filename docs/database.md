# База данных ИС «ClownCode»

Файл описывает всё, что нужно для работы с базой данных: какая СУБД, как подключиться, как называть таблицы, как создаётся схема, где хранятся данные и как сделать резервную копию.

## Где что описано

| Где | Что | Статус |
| --- | --- | --- |
| [`uml/er-diagram.png`](uml/er-diagram.png) | Логическая схема (ER): таблицы, ключи, связи | Рисунок; исходника `.puml` нет, диаграмма нарисована вручную |
| Этот документ | СУБД, подключение, соглашения, миграции, резервные копии | — |
| [`../sql/init.sql`](../sql/init.sql) | SQL-скрипт создания таблиц для PostgreSQL | Справочный: схему при запуске создаёт сервер (см. ниже) |
| [`../models/`](../models/) | ORM-модели SQLAlchemy | Схема в коде |

**Состояние в текущем релизе:** инструмента миграций пока нет. Таблицы создаёт сервер при старте командой `Base.metadata.create_all(bind=engine)` в `main.py`; эта команда добавляет отсутствующие таблицы, но не изменяет существующие. Если ER-диаграмма и модели расходятся, права модели в коде, диаграмма исправляется в том же pull request.

## Таблицы

![ER-диаграмма](uml/er-diagram.png)

- `users` — пользователи (id, username, email, password_hash, created_at)
- `tasks` — задачи (id, title, description, difficulty, topic, examples, constraints, starter_code, created_by)
- `submissions` — решения (id, user_id, task_id, code, language, status, submitted_at)
- `chat_messages` — сообщения группового чата (id, user_id, username, text, created_at)

## СУБД

- **PostgreSQL 15** — выбор и альтернативы в [ADR-0001](adr/ADR-0001-technology-stack.md). Решающий довод: строгая реляционная модель и тип JSONB для примеров, ограничений и шаблонов кода задач.
- Версия закреплена в `deploy/docker-compose.yml` (`postgres:15`).
- Автотесты (`pytest`) работают на SQLite, а не на PostgreSQL: это быстрее и не требует Docker. Различия типов (`JSON` и `JSONB`) учтены в моделях; полную проверку на PostgreSQL выполняет запуск системы через Docker Compose.

## Подключение

| Параметр | Значение |
| --- | --- |
| База | `clowncode` |
| Пользователь | `postgres` |
| Пароль | Переменная `DB_PASSWORD` из `deploy/.env` |
| Адрес из других контейнеров | `db:5432` |
| Адрес с компьютера разработчика | Порт наружу не открыт; для подключения с хоста используйте `docker compose exec` (ниже) |

Сервер получает параметры из переменной окружения `DATABASE_URL` (формат `postgresql://пользователь:пароль@хост:порт/база`). В Docker Compose она собирается из `DB_PASSWORD`. Для запуска сервера без Docker есть два пути:

- PostgreSQL на своём компьютере: `DATABASE_URL=postgresql://postgres:postgres@localhost:5432/clowncode`;
- быстрая проверка без PostgreSQL: `DATABASE_URL=sqlite:///./clowncode.db`.

Подробнее — [`local-development.md`](local-development.md).

Консоль PostgreSQL в работающей системе:

```bash
cd backend/deploy
docker compose exec db psql -U postgres -d clowncode
```

## Соглашения об именах

- Таблицы и столбцы — английские слова в `snake_case`; имена таблиц во множественном числе: `users`, `tasks`, `submissions`, `chat_messages`.
- Первичный ключ — `id` (целое, автоинкремент); внешний ключ — `<сущность>_id` (`user_id`, `task_id`, `created_by` для автора задачи).
- Время создания — столбец `created_at` (для решений — `submitted_at`) со значением по умолчанию `CURRENT_TIMESTAMP`.
- Перечисления хранятся строками с проверкой: `difficulty` — `Easy`, `Medium`, `Hard`.
- Правила удаления: решения и сообщения пользователя удаляются вместе с ним (`ON DELETE CASCADE`); задача при удалении автора остаётся (`ON DELETE SET NULL`).
- Имена `user` и `order` не используются как имена таблиц: это зарезервированные слова PostgreSQL.

## Миграции

Инструмента миграций сейчас нет. Пока схема меняется так:

1. изменить модель в `models/` и скрипт `sql/init.sql`;
2. обновить ER-диаграмму `uml/er-diagram.png` и этот документ в том же pull request;
3. для существующей базы изменение применяют вручную (`ALTER TABLE …`) или пересоздают её: `docker compose down -v` удаляет том с данными.

Для выбора инструмента миграций (Alembic или аналог) будет написан отдельный ADR. После его принятия миграция станет источником истины, а этот раздел будет переписан.

## Хранение данных и резервные копии

Данные лежат в именованном томе Docker `db-data`. Он переживает `docker compose down`; удаляется только командой `docker compose down -v`.

```bash
cd backend/deploy
docker compose exec -T db pg_dump -U postgres -d clowncode > backup.sql      # копия
docker compose exec -T db psql -U postgres -d clowncode < backup.sql         # восстановление
```

Регулярное резервное копирование не настроено: проект учебный. Порядок восстановления для эксплуатации будет описан в `runbook.md` к релизу 1.0.
