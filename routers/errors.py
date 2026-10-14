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
