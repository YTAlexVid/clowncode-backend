# ClownCode API Description

Базовый URL: `http://localhost:8000`

Интерактивная документация (Swagger): `http://localhost:8000/docs`

Все запросы и ответы в формате **JSON**.

---

## Аутентификация

Защищённые эндпоинты требуют JWT-токен в заголовке:

```
Authorization: Bearer <token>
```

Токен получается при входе (`POST /auth/login`).

---

## Пользователи `/users`

### POST /users/
Создать нового пользователя.

**Тело запроса:**
```json
{
  "username": "alex123",
  "email": "alex@example.com",
  "password": "secret123"
}
```

**Ответ 201:**
```json
{
  "id": 1,
  "username": "alex123",
  "email": "alex@example.com",
  "created_at": "2026-09-27T22:00:00"
}
```

**Ошибки:** `400` — пользователь с таким email или username уже существует

---

### GET /users/
Получить список всех пользователей.

**Параметры запроса:**
| Параметр | Тип | По умолчанию | Описание |
|---|---|---|---|
| skip | int | 0 | Пропустить N записей |
| limit | int | 100 | Максимум записей |

**Ответ 200:**
```json
[
  {
    "id": 1,
    "username": "alex123",
    "email": "alex@example.com",
    "created_at": "2026-09-27T22:00:00"
  }
]
```

---

### GET /users/{user_id}
Получить пользователя по ID.

**Ответ 200:**
```json
{
  "id": 1,
  "username": "alex123",
  "email": "alex@example.com",
  "created_at": "2026-09-27T22:00:00"
}
```

**Ошибки:** `404` — пользователь не найден

---

### PUT /users/{user_id}
Обновить данные пользователя.

**Тело запроса** (все поля опциональны):
```json
{
  "username": "new_name",
  "email": "new@example.com"
}
```

**Ответ 200:** обновлённый объект пользователя

**Ошибки:** `404` — пользователь не найден

---

### DELETE /users/{user_id}
Удалить пользователя.

**Ответ:** `204 No Content`

**Ошибки:** `404` — пользователь не найден

---

## Авторизация `/auth`

### POST /auth/register
Регистрация нового пользователя.

**Тело запроса:**
```json
{
  "username": "alex123",
  "email": "alex@example.com",
  "password": "secret123"
}
```

**Ответ 201:**
```json
{
  "id": 1,
  "username": "alex123",
  "email": "alex@example.com",
  "created_at": "2026-09-27T22:00:00"
}
```

---

### POST /auth/login
Вход в систему, возвращает JWT-токен.

**Тело запроса:**
```json
{
  "email": "alex@example.com",
  "password": "secret123"
}
```

**Ответ 200:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Ошибки:** `401` — неверный email или пароль

---

## Задачи `/tasks`

### GET /tasks/
Получить каталог задач с фильтрацией.

**Параметры запроса:**
| Параметр | Тип | Описание |
|---|---|---|
| difficulty | string | Фильтр: `Easy`, `Medium`, `Hard` |
| skip | int | Пропустить N записей |
| limit | int | Максимум записей |

**Ответ 200:**
```json
[
  {
    "id": 1,
    "title": "Two Sum",
    "description": "Найдите два числа, сумма которых равна target.",
    "difficulty": "Easy",
    "created_by": 1
  }
]
```

---

### GET /tasks/{task_id}
Получить задачу по ID.

**Ответ 200:**
```json
{
  "id": 1,
  "title": "Two Sum",
  "description": "Найдите два числа, сумма которых равна target.",
  "difficulty": "Easy",
  "created_by": 1
}
```

**Ошибки:** `404` — задача не найдена

---

### POST /tasks/
Создать новую задачу. 🔒 Требует авторизации.

**Тело запроса:**
```json
{
  "title": "Two Sum",
  "description": "Найдите два числа, сумма которых равна target.",
  "difficulty": "Easy"
}
```

**Ответ 201:** созданный объект задачи

---

### DELETE /tasks/{task_id}
Удалить задачу. 🔒 Только для администратора.

**Ответ:** `204 No Content`

---

## Решения `/submissions`

### POST /submissions/
Отправить решение задачи. 🔒 Требует авторизации.

**Тело запроса:**
```json
{
  "task_id": 1,
  "code": "def solution(nums, target):\n    ...",
  "language": "python"
}
```

**Доступные языки:** `python`, `javascript`, `java`, `cpp`

**Ответ 201:**
```json
{
  "id": 1,
  "task_id": 1,
  "user_id": 1,
  "code": "def solution(nums, target):\n    ...",
  "language": "python",
  "status": "pending",
  "submitted_at": "2026-09-27T22:00:00"
}
```

---

### GET /submissions/{submission_id}
Получить результат проверки решения. 🔒 Требует авторизации.

**Ответ 200:**
```json
{
  "id": 1,
  "task_id": 1,
  "user_id": 1,
  "language": "python",
  "status": "accepted",
  "submitted_at": "2026-09-27T22:00:00"
}
```

**Статусы:** `pending`, `accepted`, `wrong_answer`, `time_limit_exceeded`, `runtime_error`

---

## Профиль `/profile`

### GET /profile/
Получить профиль текущего пользователя. 🔒 Требует авторизации.

**Ответ 200:**
```json
{
  "id": 1,
  "username": "alex123",
  "email": "alex@example.com",
  "created_at": "2026-09-27T22:00:00",
  "total_submissions": 15,
  "accepted_submissions": 10,
  "solved_tasks": 8
}
```

---

## Коды ошибок

| Код | Описание |
|---|---|
| 400 | Bad Request — неверные данные запроса |
| 401 | Unauthorized — не авторизован |
| 403 | Forbidden — нет прав доступа |
| 404 | Not Found — ресурс не найден |
| 422 | Unprocessable Entity — ошибка валидации |
| 500 | Internal Server Error — ошибка сервера |
