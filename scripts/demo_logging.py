"""Демонстрация ротации логов.

Запуск из корня backend:
    python scripts/demo_logging.py

Включает маленький порог ротации (20 KB) и пишет сообщения всех уровней
(trace, debug, info, warning, error, critical/fatal). В папке log/ появляется
несколько файлов: log.txt и log.<дата-время>.txt. Их можно приложить к отчету.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from logging_config import logger, setup_logging  # noqa: E402

setup_logging(rotation="20 KB")

for i in range(400):
    logger.trace(f"trace: детали шага {i}")
    logger.debug(f"debug: параметры запроса skip={i}, limit=100")
    logger.info(f"info: пользователь id={i} выполнил действие")
    if i % 7 == 0:
        logger.warning(f"warning: повторная попытка входа, попытка {i}")
    if i % 25 == 0:
        logger.error(f"error: не удалось обработать запрос id={i}")
    if i % 200 == 0:
        logger.critical(f"fatal: потеряно соединение с БД, проверка {i}")

print("Готово, смотрите папку log/")
