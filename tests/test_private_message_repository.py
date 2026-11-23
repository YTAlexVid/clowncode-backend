from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from database import Base
from models.private_message import PrivateMessage
from models.user import User
from repositories.private_message_repository import SqlAlchemyPrivateMessageRepository


def test_private_conversation_is_scoped_and_ordered():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add_all([User(id=i, username=f"user{i}", email=f"{i}@example.com", password_hash="x") for i in range(1, 4)])
        db.commit()
        repo = SqlAlchemyPrivateMessageRepository(db)
        repo.add(PrivateMessage(sender_id=1, recipient_id=2, text="one"))
        repo.add(PrivateMessage(sender_id=3, recipient_id=2, text="private"))
        repo.add(PrivateMessage(sender_id=2, recipient_id=1, text="two"))
        assert [m.text for m in repo.list_conversation(1, 2)] == ["one", "two"]
        assert [m.text for m in repo.list_conversation(1, 2, limit=1)] == ["two"]
