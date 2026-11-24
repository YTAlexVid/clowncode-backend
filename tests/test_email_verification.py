from urllib.parse import parse_qs, urlsplit

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from database import Base
from models.user import User
from services.email_service import EmailService


def test_verification_token_is_single_use_and_bound_to_email(capsys, monkeypatch):
    monkeypatch.delenv('SMTP_HOST', raising=False)
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        user = User(username='alex', email='alex@example.com', password_hash='x')
        db.add(user)
        db.commit()
        service = EmailService(db)
        service.issue_verification(user)
        link = capsys.readouterr().out.strip().split()[-1]
        token = parse_qs(urlsplit(link).query)['token'][0]
        assert service.verify(token)
        assert user.email_verified
        assert not service.verify(token)
        service.issue_verification(user)
        link = capsys.readouterr().out.strip().split()[-1]
        token = parse_qs(urlsplit(link).query)['token'][0]
        user.email = 'changed@example.com'
        db.commit()
        assert not service.verify(token)
