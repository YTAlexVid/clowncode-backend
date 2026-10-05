import hashlib


def hash_password(password: str) -> str:
    # NOTE: SHA-256 оставлен как в исходной версии, чтобы не менять поведение.
    # В SCRUM-55 (JWT) планируется заменить на bcrypt/passlib.
    return hashlib.sha256(password.encode()).hexdigest()
