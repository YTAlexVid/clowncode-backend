from types import SimpleNamespace

import jwt
import pytest
from fastapi import HTTPException

from dependencies import require_role
from services.security import ALGORITHM, SECRET_KEY, create_access_token


def test_access_token_contains_role():
    token = create_access_token(1, role="admin")
    assert jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])["role"] == "admin"


def test_require_role_uses_current_user():
    check = require_role("admin")
    admin = SimpleNamespace(role="admin")
    assert check(admin) is admin
    with pytest.raises(HTTPException) as exc:
        check(SimpleNamespace(role="user"))
    assert exc.value.status_code == 403
