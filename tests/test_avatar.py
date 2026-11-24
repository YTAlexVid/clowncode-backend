from io import BytesIO
from PIL import Image
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app
from models.user import User
from routers import users


def test_avatar_upload_rejects_invalid_and_deletes(tmp_path, monkeypatch):
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    def session():
        with factory() as db:
            yield db
    previous = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = session
    monkeypatch.setattr(users, 'MEDIA_DIR', tmp_path)
    try:
        client = TestClient(app)
        client.post('/auth/register', json={'username': 'alex', 'email': 'alex@example.com', 'password': 'password123'})
        if hasattr(User, 'email_verified'):
            with factory() as db:
                db.query(User).filter_by(email='alex@example.com').one().email_verified = True
                db.commit()
        token = client.post('/auth/login', json={'email': 'alex@example.com', 'password': 'password123'}).json()['access_token']
        headers = {'Authorization': f'Bearer {token}'}
        assert client.post('/users/me/avatar', headers=headers, files={'file': ('bad.png', b'not an image', 'image/png')}).status_code == 422
        data = BytesIO()
        Image.new('RGB', (2, 2)).save(data, format='PNG')
        response = client.post('/users/me/avatar', headers=headers, files={'file': ('avatar.png', data.getvalue(), 'image/png')})
        assert response.status_code == 200
        assert len(list(tmp_path.iterdir())) == 1
        assert client.delete('/users/me/avatar', headers=headers).json()['avatar_url'] is None
        assert not list(tmp_path.iterdir())
    finally:
        if previous is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous
