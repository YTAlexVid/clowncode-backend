# Работа со Swagger UI и схемой OpenAPI

Контракт API лежит в [`../api/`](../api/). Здесь — как пользоваться интерактивной документацией и сгенерированной схемой.

Документация генерируется FastAPI автоматически из кода (роутеры, Pydantic-схемы, `summary`/`description`/`responses`) и не требует отдельной поддержки.

| Что | Адрес |
|---|---|
| Swagger UI (интерактивная документация) | `http://localhost:8000/docs` |
| ReDoc (чтение без возможности отправки запросов) | `http://localhost:8000/redoc` |
| OpenAPI-схема (JSON) | `http://localhost:8000/openapi.json` |
| Копия схемы в репозитории | [`api/openapi.yaml`](../api/openapi.yaml) |

## Как пользоваться Swagger UI

1. Запустить сервер (`uvicorn main:app --reload`) и открыть `http://localhost:8000/docs`.
2. Эндпоинты сгруппированы по тегам: `auth`, `users`, `tasks`, `submissions`, `chat`. Раскройте нужный эндпоинт, чтобы увидеть описание, параметры, схему тела запроса и возможные коды ответов.
3. Нажмите **Try it out**, заполните поля (в телах запросов подставлены примеры) и нажмите **Execute**. Ниже появятся curl-команда, код и тело ответа.
4. Для защищенных эндпоинтов (например, `GET /auth/me`):
   1. выполните `POST /auth/register`, затем `POST /auth/login`;
   2. скопируйте значение `access_token` из ответа;
   3. нажмите **Authorize** (вверху справа), вставьте токен (только сам токен, без слова `Bearer`) и подтвердите;
   4. теперь запросы к защищенным эндпоинтам отправляются с заголовком `Authorization: Bearer <token>`.
5. Коды ответов: `201` создано, `204` без тела, `400` пользователь уже существует, `401` неверные данные или токен, `404` не найдено, `422` ошибка валидации.

## Как использовать сгенерированную схему

- **Обновить `api/openapi.yaml`** после изменения API: `python scripts/export_openapi.py`.
- **Импортировать в Postman или Insomnia**: Import → File (или Link `http://localhost:8000/openapi.json`). Будет создана коллекция со всеми запросами.
- **Сгенерировать клиент**: например, `npx openapi-typescript api/openapi.yaml -o src/api/schema.ts` (типы для frontend) или `openapi-generator-cli generate -i api/openapi.yaml -g typescript-axios -o generated`.
- **Описание в коде**: для нового эндпоинта достаточно задать `summary`, `description`, `response_model` и `responses` в декораторе роутера, после перезапуска он появится в Swagger UI.

![Swagger UI](img/swagger-ui.png)
