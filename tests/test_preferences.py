from fastapi.testclient import TestClient

from main import app


def test_language_cookie_is_remembered_and_invalid_values_are_rejected():
    with TestClient(app) as client:
        assert client.get("/preferences/language").json() == {"language": "en"}
        client.cookies.set("lang", "unsupported")
        assert client.get("/preferences/language").json() == {"language": "en"}
        client.cookies.clear()
        response = client.put("/preferences/language", json={"language": "be"})
        assert response.json() == {"language": "be"}
        assert "HttpOnly" in response.headers["set-cookie"]
        assert response.headers["cache-control"] == "no-store"
        assert client.put("/preferences/language", json={"language": "es"}).status_code == 422
        assert client.get("/preferences/language").json() == {"language": "be"}
