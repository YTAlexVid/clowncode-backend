"""Общие тексты ошибок API (чтобы не дублировать строки в роутерах)."""
USER_NOT_FOUND = "User not found"
USER_EXISTS = "User with this email or username already exists"
BAD_CREDENTIALS = "Incorrect email or password"
INVALID_TOKEN = "Invalid or missing token"
NOT_IMPLEMENTED = "Not implemented yet"

ERR_VALIDATION = {"description": "Ошибка валидации входных данных"}
ERR_NOT_FOUND = {"description": USER_NOT_FOUND}
ERR_UNAUTHORIZED = {"description": INVALID_TOKEN}
ERR_NOT_IMPLEMENTED = {"description": NOT_IMPLEMENTED}
TASK_NOT_FOUND = "Task not found"
SUBMISSION_NOT_FOUND = "Submission not found"

ERR_TASK_NOT_FOUND = {"description": TASK_NOT_FOUND}
ERR_SUBMISSION_NOT_FOUND = {"description": SUBMISSION_NOT_FOUND}
