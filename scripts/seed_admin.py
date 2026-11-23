"""Create an administrator using explicitly supplied environment variables."""
import os

from database import SessionLocal
from models.user import User
from services.security import hash_password


def main():
    username = os.environ["ADMIN_USERNAME"]
    email = os.environ["ADMIN_EMAIL"]
    password = os.environ["ADMIN_PASSWORD"]
    if len(password) < 8:
        raise ValueError("ADMIN_PASSWORD must contain at least 8 characters")
    with SessionLocal() as db:
        existing = db.query(User).filter((User.email == email) | (User.username == username)).first()
        if existing:
            raise ValueError("User already exists; refusing to change an existing account")
        db.add(User(username=username, email=email, password_hash=hash_password(password), role="admin"))
        db.commit()


if __name__ == "__main__":
    main()
