from datetime import date
from abc import ABC, abstractmethod
from typing import List, Optional

from models.chat_message import ChatMessage
from models.private_message import PrivateMessage
from models.submission import Submission
from models.task import Task
from models.user import User


class IUserRepository(ABC):
    """Интерфейс доступа к данным пользователей.

    Сервисный слой зависит только от этого интерфейса, а не от SQLAlchemy,
    поэтому реализацию хранилища можно заменить (например, на заглушку в тестах).
    """

    @abstractmethod
    def get_by_id(self, user_id: int) -> Optional[User]:
        ...

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        ...

    @abstractmethod
    def get_by_email_or_username(self, email: str, username: str) -> Optional[User]:
        ...

    @abstractmethod
    def list(self, skip: int = 0, limit: int = 100) -> List[User]:
        ...

    @abstractmethod
    def add(self, user: User) -> User:
        ...

    @abstractmethod
    def update(self, user: User) -> User:
        ...

    @abstractmethod
    def delete(self, user: User) -> None:
        ...


class ITaskRepository(ABC):
    """Интерфейс доступа к данным задач."""

    @abstractmethod
    def get_by_id(self, task_id: int) -> Optional[Task]:
        ...

    @abstractmethod
    def list(
        self,
        difficulty: Optional[str] = None,
        topic: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Task]:
        ...

    def search(
        self, *, q: str, topic: Optional[str], author_id: Optional[int],
        date_from: Optional[date], date_to: Optional[date], sort: str, skip: int, limit: int,
    ) -> tuple[List[Task], int]:
        raise NotImplementedError

    @abstractmethod
    def add(self, task: Task) -> Task:
        ...


class ISubmissionRepository(ABC):
    """Интерфейс доступа к данным решений."""

    @abstractmethod
    def get_by_id(self, submission_id: int) -> Optional[Submission]:
        ...

    @abstractmethod
    def add(self, submission: Submission) -> Submission:
        ...


class IChatMessageRepository(ABC):
    """Интерфейс доступа к сообщениям чата."""

    @abstractmethod
    def add(self, message: ChatMessage) -> ChatMessage:
        ...

    @abstractmethod
    def list_recent(self, limit: int = 50, before_id: Optional[int] = None) -> List[ChatMessage]:
        """Последние сообщения от старых к новым."""
        ...


class IPrivateMessageRepository(ABC):
    @abstractmethod
    def add(self, message: PrivateMessage) -> PrivateMessage:
        ...

    @abstractmethod
    def list_conversation(self, user_id: int, other_id: int, limit: int = 50) -> List[PrivateMessage]:
        ...

