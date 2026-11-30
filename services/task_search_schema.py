from pathlib import Path

from sqlalchemy import inspect

from models.task import TASK_SEARCH_INDEX


def upgrade_task_search_schema(engine):
    """Apply the search schema to volumes created before this release."""
    with engine.begin() as connection:
        if connection.dialect.name == "postgresql":
            # A separate lock serializes this small schema change across app instances.
            connection.exec_driver_sql("SELECT pg_advisory_xact_lock(738617241)")
        columns = {column["name"] for column in inspect(connection).get_columns("tasks")}
        if "created_at" not in columns:
            if connection.dialect.name == "postgresql":
                migration = Path(__file__).resolve().parents[1] / "sql" / "006_task_created_at.sql"
                connection.exec_driver_sql(migration.read_text(encoding="utf-8"))
            elif connection.dialect.name == "sqlite":
                connection.exec_driver_sql("ALTER TABLE tasks ADD COLUMN created_at DATETIME")
        if connection.dialect.name == "postgresql":
            # PostgreSQL reflection skips expression indexes, so check by name.
            exists = connection.exec_driver_sql(
                "SELECT to_regclass('ix_tasks_full_text') IS NOT NULL"
            ).scalar_one()
            if not exists:
                TASK_SEARCH_INDEX.create(connection)
