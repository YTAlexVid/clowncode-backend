"""Экспорт OpenAPI-схемы в api/openapi.yaml (запуск из корня backend).

К схеме, сгенерированной FastAPI, добавляются: базовый адрес `/api` (так
сервер виден снаружи через nginx), единый формат ошибок и примеры тел.
"""
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app  # noqa: E402

ERROR_REF = {"$ref": "#/components/schemas/Error"}


def error_response(description: str, detail: str) -> dict:
    return {
        "description": description,
        "content": {"application/json": {"schema": ERROR_REF, "example": {"detail": detail}}},
    }


ERRORS = {
    ("post", "/auth/register"): {"400": ("Пользователь уже существует", "User with this email or username already exists")},
    ("post", "/auth/login"): {"401": ("Неверный email или пароль", "Incorrect email or password")},
    ("get", "/auth/me"): {"401": ("Нет или неверный токен", "Invalid or missing token")},
    ("post", "/users/"): {"400": ("Пользователь уже существует", "User with this email or username already exists")},
    ("get", "/users/{user_id}"): {"404": ("Пользователь не найден", "User not found")},
    ("put", "/users/{user_id}"): {"404": ("Пользователь не найден", "User not found")},
    ("delete", "/users/{user_id}"): {"404": ("Пользователь не найден", "User not found")},
    ("post", "/tasks/"): {"401": ("Нет или неверный токен", "Invalid or missing token")},
    ("get", "/tasks/{task_id}"): {"404": ("Задача не найдена", "Task not found")},
    ("post", "/submissions/"): {
        "401": ("Нет или неверный токен", "Invalid or missing token"),
        "404": ("Задача не найдена", "Task not found"),
    },
    ("get", "/submissions/{submission_id}"): {
        "401": ("Нет или неверный токен", "Invalid or missing token"),
        "404": ("Решение не найдено", "Submission not found"),
    },
    ("get", "/chat/messages"): {"401": ("Нет или неверный токен", "Invalid or missing token")},
}

REQUEST_EXAMPLES = {
    ("post", "/auth/register"): {"username": "alex", "email": "alex@example.com", "password": "Secret123"},
    ("post", "/auth/login"): {"email": "alex@example.com", "password": "Secret123"},
    ("post", "/users/"): {"username": "ann", "email": "ann@example.com", "password": "Secret123"},
    ("put", "/users/{user_id}"): {"username": "ann_b"},
    ("post", "/tasks/"): {
        "title": "Two Sum",
        "description": "Найдите два числа массива с заданной суммой.",
        "difficulty": "Easy",
        "topic": "Arrays",
        "examples": [{"input": "nums = [2,7,11,15], target = 9", "output": "[0, 1]", "explanation": "2 + 7 = 9"}],
        "constraints": ["2 <= nums.length <= 10^4"],
        "starter_code": {"python": "def two_sum(nums, target):\n    pass"},
    },
    ("post", "/submissions/"): {"task_id": 1, "language": "python", "code": "def two_sum(nums, target):\n    return [0, 1]"},
}

RESPONSE_EXAMPLES = {
    ("post", "/auth/login", "200"): {"access_token": "eyJhbGciOiJIUzI1NiIs...", "token_type": "bearer"},
    ("post", "/auth/register", "201"): {"id": 1, "username": "alex", "email": "alex@example.com", "created_at": "2026-10-20T10:15:00"},
    ("get", "/auth/me", "200"): {"id": 1, "username": "alex", "email": "alex@example.com", "created_at": "2026-10-20T10:15:00"},
    ("get", "/chat/messages", "200"): [
        {"id": 1, "user_id": 1, "username": "alex", "text": "Привет!", "created_at": "2026-10-20T10:20:00"}
    ],
    ("post", "/submissions/", "201"): {
        "id": 1, "task_id": 1, "user_id": 1, "language": "python", "status": "accepted",
        "submitted_at": "2026-10-20T10:30:00", "passed": 2, "total": 2, "runtime_ms": 12,
        "tests": [{"name": "Test 1", "passed": True, "expected": "[0, 1]", "actual": "[0, 1]"}],
    },
    ("get", "/health", "200"): {"status": "UP"},
}


def build() -> dict:
    spec = app.openapi()
    spec["servers"] = [{"url": "/api", "description": "Через nginx (docker compose). Напрямую сервер слушает порт 8000 без префикса /api"}]
    spec["components"]["schemas"]["Error"] = {
        "type": "object",
        "required": ["detail"],
        "properties": {"detail": {"type": "string", "description": "Текст ошибки"}},
        "example": {"detail": "Task not found"},
    }
    for path, item in spec["paths"].items():
        for method, op in item.items():
            responses = op["responses"]
            for code, (desc, detail) in ERRORS.get((method, path), {}).items():
                responses[code] = error_response(desc, detail)
            if (method, path) in REQUEST_EXAMPLES:
                content = op.get("requestBody", {}).get("content", {}).get("application/json")
                if content is not None:
                    content["example"] = REQUEST_EXAMPLES[(method, path)]
            for (m, p, code), example in RESPONSE_EXAMPLES.items():
                if (m, p) == (method, path) and code in responses:
                    content = responses[code].setdefault("content", {}).setdefault("application/json", {})
                    content["example"] = example
    return spec


if __name__ == "__main__":
    path = os.path.join("api", "openapi.yaml")
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(build(), f, allow_unicode=True, sort_keys=False, width=100)
    print(f"Схема сохранена в {path}")
