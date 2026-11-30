"""Загрузка стартового каталога задач в БД.

Запуск из корня backend:  python scripts/seed_tasks.py
Скрипт идемпотентный: новые задачи добавляются, у существующих (по названию)
обновляются условие, примеры, ограничения и шаблоны кода. Недостающие колонки
таблицы tasks (examples, constraints, starter_code) создаются автоматически.
Сами задачи описаны в scripts/task_catalog.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import inspect, text  # noqa: E402

from database import Base, SessionLocal, engine  # noqa: E402
import models  # noqa: E402,F401 — регистрирует ORM-модели
from logging_config import logger  # noqa: E402
from models.task import Task  # noqa: E402
from scripts.task_catalog import CATALOG  # noqa: E402
from services.task_search_schema import upgrade_task_search_schema  # noqa: E402

TASKS = CATALOG
NEW_COLUMNS = ("topic VARCHAR(30)", "examples JSON", "constraints JSON", "starter_code JSON", "test_cases JSON NOT NULL DEFAULT '[]'")


def ensure_columns() -> None:
    """Добавляет колонки, появившиеся после первой версии таблицы tasks (простая миграция)."""
    existing = {col["name"] for col in inspect(engine).get_columns("tasks")}
    with engine.begin() as conn:
        for definition in NEW_COLUMNS:
            name = definition.split()[0]
            if name not in existing:
                conn.execute(text(f"ALTER TABLE tasks ADD COLUMN {definition}"))
                logger.info(f"Seed: added column tasks.{name}")


def seed() -> int:
    Base.metadata.create_all(bind=engine)
    ensure_columns()
    upgrade_task_search_schema(engine)
    added = 0
    with SessionLocal() as db:
        existing = {task.title: task for task in db.query(Task).all()}
        for item in TASKS:
            task = existing.get(item["title"])
            if task is None:
                db.add(Task(**item))
                added += 1
                continue
            for field, value in item.items():
                setattr(task, field, value)
            logger.debug(f"Seed: task updated: {item['title']}")
        db.commit()
    logger.info(f"Seed finished: added {added} of {len(TASKS)} tasks")
    return added


if __name__ == "__main__":
    print(f"Added tasks: {seed()}")
