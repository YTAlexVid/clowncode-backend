class UserNotFoundError(Exception):
    """Пользователь с указанным id не найден."""


class UserAlreadyExistsError(Exception):
    """Пользователь с таким email или username уже существует."""


class InvalidCredentialsError(Exception):
    """Неверный email или пароль."""


class EmailNotVerifiedError(Exception):
    """Адрес пользователя ещё не подтверждён."""


class InvalidTokenError(Exception):
    """Токен отсутствует, просрочен или поврежден."""


class TaskNotFoundError(Exception):
    """Задача с указанным id не найдена."""


class SubmissionNotFoundError(Exception):
    """Решение с указанным id не найдено (или принадлежит другому пользователю)."""


class EmptyMessageError(Exception):
    """Сообщение чата пустое (только пробелы)."""


class MessageTooLongError(Exception):
    """Сообщение чата длиннее MAX_MESSAGE_LENGTH."""
