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
| topic | string | Фильтр по теме: `Arrays`, `Strings`, `Stack`, `Trees`, `DP` |
| skip | int | Пропустить N записей (по умолчанию 0) |
| limit | int | Максимум записей (1-200, по умолчанию 100) |

**Ответ 200:**
```json
[
  {
    "id": 1,
    "title": "Two Sum",
    "description": "Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
    "difficulty": "Easy",
    "topic": "Arrays",
    "examples": [{"input": "nums = [2,7,11,15], target = 9", "output": "[0,1]", "explanation": "Because nums[0] + nums[1] == 9, we return [0, 1]."}],
    "constraints": ["2 ≤ nums.length ≤ 10⁴", "Only one valid answer exists."],
    "starter_code": {"python": "class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:\n        pass\n", "javascript": "...", "java": "...", "cpp": "..."},
    "created_by": null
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
  "description": "Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
  "difficulty": "Easy",
  "topic": "Arrays",
  "examples": [{"input": "nums = [2,7,11,15], target = 9", "output": "[0,1]", "explanation": "..."}],
  "constraints": ["2 ≤ nums.length ≤ 10⁴"],
  "starter_code": {"python": "...", "javascript": "...", "java": "...", "cpp": "..."},
  "created_by": null
}
```

Поля `examples` (список `{input, output, explanation}`), `constraints` (список строк) и `starter_code` (шаблон решения по языкам `python`, `javascript`, `java`, `cpp`) могут быть пустыми для задач, созданных без них.

**Ошибки:** `404` — задача не найдена

---

### POST /tasks/
Создать новую задачу. 🔒 Требует авторизации.

**Тело запроса:**
```json
{
  "title": "Two Sum",
  "description": "Найдите два числа, сумма которых равна target.",
  "difficulty": "Easy",
  "topic": "Arrays",
  "examples": [{"input": "nums = [2,7], target = 9", "output": "[0,1]"}],
  "constraints": ["2 ≤ nums.length ≤ 10⁴"],
  "starter_code": {"python": "class Solution:\n    def twoSum(self, nums, target):\n        pass\n"}
}
```

Поля `examples`, `constraints` и `starter_code` необязательные.

**Ответ 201:** созданный объект задачи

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
  "status": "accepted",
  "submitted_at": "2026-09-27T22:00:00",
  "passed": 5,
  "total": 5,
  "runtime_ms": 56,
  "tests": [
    {"name": "Test case 1", "passed": true, "expected": "expected output", "actual": "expected output"}
  ]
}
```

Проверка выполняется учебной заглушкой (`PlaceholderJudge`): код не запускается, решение с маркером `TODO` или почти пустое получает `wrong_answer`.

**Ошибки:** `401` — нет токена, `404` — задача не найдена, `422` — неверный язык или пустой код

---

### GET /submissions/{submission_id}
Получить результат проверки решения. 🔒 Требует авторизации, доступно только автору решения.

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

**Статусы:** `accepted`, `wrong_answer` (остальные статусы — после подключения реального запуска кода)

---

## Чат `/chat` и `/ws/chat`

Групповой чат: сообщения пишутся по WebSocket, а история загружается обычным HTTP-запросом. Протокол WebSocket-кадров подробно описан в [chat-protocol.md](chat-protocol.md).

### GET /chat/messages
История чата: последние сообщения от старых к новым. 🔒 Требует авторизации.

Клиент вызывает этот запрос при открытии страницы чата, а новые сообщения получает по WebSocket.

**Параметры запроса:**

| Параметр | Тип | По умолчанию | Описание |
|---|---|---|---|
| `limit` | int, 1-100 | 50 | Сколько сообщений вернуть |
| `before_id` | int, от 1 | не задан | Вернуть только сообщения с `id` меньше этого (подгрузка более старых) |

**Ответ 200:**
```json
[
  {
    "id": 14,
    "user_id": 2,
    "username": "ann",
    "text": "Hello, I need help",
    "created_at": "2026-11-05T12:03:12"
  },
  {
    "id": 15,
    "user_id": 1,
    "username": "alex",
    "text": "Hi, what happened?",
    "created_at": "2026-11-05T12:03:40"
  }
]
```

Чтобы подгрузить предыдущую страницу, передайте `before_id` равным `id` самого старого из уже загруженных сообщений. Пустой массив означает, что более старых сообщений нет.

**Ошибки:** `401` - нет токена или он неверный, `422` - `limit` вне диапазона 1-100 или `before_id` меньше 1

---

### WebSocket /ws/chat
Подключение к групповому чату. Swagger UI WebSocket не показывает.

```
ws://localhost:8000/ws/chat?token=<JWT>
```

JWT берется из `POST /auth/login`. Если токена нет или он неверный, соединение закрывается с кодом `4401`.

**Клиент отправляет:**
```json
{"type": "message", "text": "Hello, I need help"}
```

**Сервер присылает** (типы кадров): `presence` (кто online, только подключившемуся), `user_joined`, `user_left`, `message` (сообщение всем online) и `error` (только отправителю). Формат каждого кадра, коды закрытия и пример клиента: [chat-protocol.md](chat-protocol.md).

Ограничения: текст сообщения 1-1000 символов, пробелы по краям обрезаются.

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
