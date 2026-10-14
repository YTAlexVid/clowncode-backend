"""Экспорт OpenAPI-схемы в docs/openapi.json (запуск из корня backend)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app  # noqa: E402

path = os.path.join("docs", "openapi.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(app.openapi(), f, ensure_ascii=False, indent=2)
print(f"Схема сохранена в {path}")
