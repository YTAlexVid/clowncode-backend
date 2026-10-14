# JWT-аутентификация в ClownCode

Аутентификация сделана по схеме: пароль проверяется один раз при входе, дальше клиент подтверждает личность JWT в заголовке `Authorization: Bearer <token>`.

## Файлы, относящиеся к аутентификации

| Файл | Роль |
|---|---|
| [`services/security.py`](../services/security.py) | Хеширование пароля (PBKDF2-HMAC-SHA256, случайная соль), создание и проверка JWT (HS256, PyJWT), настройки `SECRET_KEY` и срока жизни |
| [`services/auth_service.py`](../services/auth_service.py) | `AuthService`: `login` (проверка пароля, выдача токена) и `get_user_by_token` (токен → пользователь) |
| [`services/user_service.py`](../services/user_service.py) | Регистрация: `create_user` проверяет уникальность и сохраняет хеш пароля |
| [`services/exceptions.py`](../services/exceptions.py) | Доменные ошибки `InvalidCredentialsError`, `InvalidTokenError`, `UserAlreadyExistsError` |
| [`routers/auth.py`](../routers/auth.py) | Эндпоинты `POST /auth/register`, `POST /auth/login`, `GET /auth/me` |
| [`dependencies.py`](../dependencies.py) | `get_current_user`: достает токен из заголовка и возвращает пользователя; схема `HTTPBearer` (кнопка Authorize в Swagger) |
| [`schemas/auth.py`](../schemas/auth.py) | `LoginRequest`, `TokenResponse` |
| [`schemas/user.py`](../schemas/user.py) | `UserCreate`, `UserResponse` (без пароля) |
| [`models/user.py`](../models/user.py) | Модель `User` с полем `password_hash` |
| [`repositories/user_repository.py`](../repositories/user_repository.py), [`repositories/interfaces.py`](../repositories/interfaces.py) | Доступ к пользователям (`get_by_email`, `get_by_id`) |
| [`tests/test_auth.py`](../tests/test_auth.py), [`tests/test_user_service_param.py`](../tests/test_user_service_param.py) | Тесты регистрации, входа, токенов |

## Логика работы

1. **Регистрация** (`POST /auth/register`). Роутер передает `UserCreate` в `UserService.create_user`. Сервис проверяет, что email и username свободны, считает хеш `hash_password` (формат `salt$hash`, 120 000 итераций PBKDF2) и сохраняет пользователя. В ответе `UserResponse` без пароля. Повтор email/username → `400`.
2. **Вход** (`POST /auth/login`). `AuthService.login` находит пользователя по email и сравнивает пароль с хешем через `verify_password` (сравнение `hmac.compare_digest`, чтобы не было утечки по времени). При ошибке сообщение одно и то же для неверного email и неверного пароля → `401`. При успехе `create_access_token` собирает payload `{"sub": "<user_id>", "exp": <время>}` и подписывает его HS256 ключом `SECRET_KEY`. Клиент получает `{"access_token": "...", "token_type": "bearer"}`. Срок жизни 60 минут (`ACCESS_TOKEN_EXPIRE_MINUTES`).
3. **Защищенный запрос** (например, `GET /auth/me`). Зависимость `get_current_user` берет токен из `Authorization: Bearer ...` (`HTTPBearer`) и вызывает `AuthService.get_user_by_token`: `decode_access_token` проверяет подпись и срок действия, из `sub` берется id, пользователь загружается из БД. Нет токена, он просрочен, подпись неверна или пользователь удален → `401` с заголовком `WWW-Authenticate: Bearer`.
4. **Безопасность.** Пароль нигде не хранится и не логируется в открытом виде, email в логах репозитория скрыт. `SECRET_KEY` берется из переменной окружения; при отсутствии используется dev-ключ и в лог пишется предупреждение. Слои разделены: роутер знает про HTTP, сервис про бизнес-логику, репозиторий про БД.

## Как проверить

В Swagger UI (`/docs`): `POST /auth/register` → `POST /auth/login` → скопировать `access_token` → **Authorize** → `GET /auth/me`.
Через curl:

```bash
curl -X POST http://localhost:8000/auth/register -H "Content-Type: application/json" \
  -d '{"username":"alex","email":"alex@example.com","password":"secret123"}'
curl -X POST http://localhost:8000/auth/login -H "Content-Type: application/json" \
  -d '{"email":"alex@example.com","password":"secret123"}'
curl http://localhost:8000/auth/me -H "Authorization: Bearer <access_token>"
```
