class UserNotFoundError(Exception):
    """Пользователь с указанным id не найден."""


class UserAlreadyExistsError(Exception):
    """Пользователь с таким email или username уже существует."""
