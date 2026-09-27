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
- `tasks` — задачи (id, title, description, difficulty, created_by)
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
| GET | `/tasks/` | Каталог задач |
| POST | `/tasks/` | Создать задачу |
| POST | `/submissions/` | Отправить решение |
| GET | `/submissions/{id}` | Статус решения |

После запуска интерактивная документация доступна по адресу: `http://localhost:8000/docs`

## Запуск

```bash
# Установить зависимости
pip install -r requirements.txt

# Создать .env файл
cp .env.example .env

# Применить схему БД
psql -U postgres -d clowncode -f sql/init.sql

# Запустить сервер
uvicorn main:app --reload
```

## Тесты

```bash
pytest tests/ -v
```

## Ссылки

- Репозиторий backend: https://github.com/YTAlexVid/clowncode-backend
- Репозиторий frontend: https://github.com/YTAlexVid/clowncode-frontend
- Jira: https://clowncodeproject.atlassian.net
