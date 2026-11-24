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


def test_user_routes_require_auth_and_own_or_admin_access():
    from fastapi.testclient import TestClient
    from main import app
    from dependencies import get_current_user

    client = TestClient(app)
    previous = app.dependency_overrides.pop(get_current_user, None)
    try:
        assert client.get('/users/').status_code == 401
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=1, role='user')
        assert client.get('/users/2').status_code == 403
        assert client.put('/users/2', json={'username': 'changed'}).status_code == 403
        assert client.delete('/users/2').status_code == 403
        assert client.put('/users/1', json={'email': 'new@example.com'}).status_code == 400
    finally:
        if previous is None:
            app.dependency_overrides.pop(get_current_user, None)
        else:
            app.dependency_overrides[get_current_user] = previous
