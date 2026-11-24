"""Generate one-use verification links and deliver via SMTP or console."""
import hashlib
import os
import smtplib
import uuid
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from urllib.parse import urlencode

from models.email_token import EmailToken
from models.user import User


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


class EmailService:
    def __init__(self, db):
        self.db = db

    def issue_verification(self, user):
        token = uuid.uuid4().hex + uuid.uuid4().hex
        self.db.add(EmailToken(user_id=user.id, token_hash=token_hash(token), email=user.email,
                               expires_at=datetime.now(timezone.utc) + timedelta(hours=24)))
        self.db.commit()
        base_url = os.getenv("FRONTEND_URL", "http://localhost:8080").rstrip("/")
        link = f"{base_url}/verify-email?{urlencode({'token': token})}"
        message = EmailMessage()
        message['Subject'] = 'Verify your ClownCode email'
        message['From'] = os.getenv('MAIL_FROM', 'noreply@clowncode.local')
        message['To'] = user.email
        message.set_content(f'Verify your email: {link}')
        host = os.getenv('SMTP_HOST')
        if host:
            with smtplib.SMTP(host, int(os.getenv('SMTP_PORT', '1025')), timeout=10) as smtp:
                smtp.send_message(message)
        else:
            print(f"Development verification link for {user.email}: {link}")

    def verify(self, token: str) -> bool:
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        row = self.db.query(EmailToken).filter_by(token_hash=token_hash(token)).with_for_update().first()
        if row is None or row.used_at is not None or row.expires_at <= now:
            return False
        user = self.db.query(User).filter_by(id=row.user_id).first()
        if user is None or user.email != row.email:
            return False
        user.email_verified = True
        row.used_at = now
        self.db.commit()
        return True
