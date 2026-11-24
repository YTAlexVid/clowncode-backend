"""Настройка логирования (loguru).

Логи пишутся в консоль (INFO и выше) и в файл ``log/log.txt`` (TRACE и выше).
Файл ротируется по размеру: при достижении LOG_ROTATION текущий файл
переименовывается в ``log.<дата-время>.txt``, а запись продолжается в новый
``log.txt``. Старые файлы удаляются через LOG_RETENTION.

Папка ``log/`` добавлена в .gitignore, в репозиторий логи не попадают.
"""
import os
import sys

from loguru import logger

LOG_DIR = os.getenv("LOG_DIR", "log")
LOG_FILE = os.path.join(LOG_DIR, "log.txt")
LOG_ROTATION = os.getenv("LOG_ROTATION", "1 MB")
LOG_RETENTION = os.getenv("LOG_RETENTION", "7 days")

CONSOLE_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
)
FILE_FORMAT = "{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} - {message}"


def setup_logging(rotation: str = LOG_ROTATION, log_file: str = LOG_FILE) -> None:
    """Пересоздает обработчики loguru. Вызывается при импорте модуля."""
    logger.remove()
    logger.add(sys.stdout, format=CONSOLE_FORMAT, level="INFO")
    logger.add(
        log_file,
        rotation=rotation,
        retention=LOG_RETENTION,
        format=FILE_FORMAT,
        level="TRACE",
        encoding="utf-8",
    )
    logger.add(
        os.path.join(os.path.dirname(log_file), "client.log"),
        rotation=rotation,
        retention=LOG_RETENTION,
        format=FILE_FORMAT,
        level="INFO",
        encoding="utf-8",
        filter=lambda record: record["extra"].get("client_log", False),
    )


setup_logging()
