# Файлы реализации группового чата

Сводка ссылок для отчетов по спринту. Ссылки ведут на файлы в ветке `main` обоих репозиториев. Чат состоит из WebSocket-сервера и истории сообщений на backend и страницы чата на frontend. Номера задач указаны по доске Jira.


## Backend: данные и сервисы

| Файл | Что делает |
|---|---|
| [models/chat_message.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/models/chat_message.py) | Модель `ChatMessage` и таблица `chat_messages` (BE-007.3) |
| [schemas/chat.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/schemas/chat.py) | Схемы Pydantic: входящее сообщение (1-1000 символов) и ответ API (BE-007.3) |
| [repositories/chat_message_repository.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/repositories/chat_message_repository.py) | Сохранение и чтение сообщений, пагинация по `before_id` (BE-007.3, BE-007.5) |
| [services/connection_manager.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/services/connection_manager.py) | Активные WebSocket-подключения, список online, групповая рассылка (BE-007.1) |
| [services/chat_service.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/services/chat_service.py) | Проверка и сохранение сообщения, рассылка всем online, события `user_joined` / `user_left` (BE-007.4) |
| [services/chat_history_service.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/services/chat_history_service.py) | История чата: лимит и подгрузка более старых сообщений (BE-007.5) |


## Backend: API

| Файл | Что делает |
|---|---|
| [routers/chat.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/routers/chat.py) | WebSocket `/ws/chat` с проверкой JWT (BE-007.2) и `GET /chat/messages` (BE-007.5) |
| [dependencies.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/dependencies.py) | Зависимости чата: менеджер подключений, фабрика сессий, сервис истории |
| [docs/CHAT_PROTOCOL.md](https://github.com/YTAlexVid/clowncode-backend/blob/main/docs/CHAT_PROTOCOL.md) | Протокол WebSocket: кадры клиента и сервера, ошибки, коды закрытия (doc-007.1) |
| [docs/API_DESCRIPTION.md](https://github.com/YTAlexVid/clowncode-backend/blob/main/docs/API_DESCRIPTION.md) | Описание `GET /chat/messages` и `/ws/chat` (doc-007.2) |
| [docs/openapi.json](https://github.com/YTAlexVid/clowncode-backend/blob/main/docs/openapi.json) | OpenAPI-схема с эндпоинтом истории чата (doc-007.2) |
| [docs/LOGGING.md](https://github.com/YTAlexVid/clowncode-backend/blob/main/docs/LOGGING.md) | Раздел «События чата»: что и на каком уровне пишется в лог (env-007.1) |


## Backend: тесты

| Файл | Что делает |
|---|---|
| [tests/test_connection_manager.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/tests/test_connection_manager.py) | Unit-тесты `ConnectionManager` (tests-007.1) |
| [tests/test_chat_service.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/tests/test_chat_service.py) | Unit-тесты `ChatService`, включая регрессию на «призрачное» подключение (tests-007.1) |
| [tests/test_chat_ws.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/tests/test_chat_ws.py) | Интеграционные тесты `/ws/chat` через `TestClient.websocket_connect` (tests-007.2) |
| [tests/test_chat_history.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/tests/test_chat_history.py) | Интеграционные тесты `GET /chat/messages` (BE-007.5) |
| [tests/test_chat_logging.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/tests/test_chat_logging.py) | Проверка записей лога и отсутствия текста сообщений в логе (env-007.1) |
| [tests/chat_fakes.py](https://github.com/YTAlexVid/clowncode-backend/blob/main/tests/chat_fakes.py) | Поддельный WebSocket и репозиторий в памяти для unit-тестов |


## Frontend: страница и компоненты

| Файл | Что делает |
|---|---|
| [src/pages/ChatPage.jsx](https://github.com/YTAlexVid/clowncode-frontend/blob/main/src/pages/ChatPage.jsx) | Страница чата: история, события WebSocket, список online, автоскролл (FE-007.5, FE-007.9) |
| [src/pages/ChatPage.scss](https://github.com/YTAlexVid/clowncode-frontend/blob/main/src/pages/ChatPage.scss) | Стили страницы чата |
| [src/components/chat/MessageList.jsx](https://github.com/YTAlexVid/clowncode-frontend/blob/main/src/components/chat/MessageList.jsx) | Лента сообщений и системных уведомлений (FE-007.6, FE-007.7) |
| [src/components/chat/MessageBubble.jsx](https://github.com/YTAlexVid/clowncode-frontend/blob/main/src/components/chat/MessageBubble.jsx) | Пузырь сообщения: свои справа, чужие слева (FE-007.6) |
| [src/components/chat/MessageInput.jsx](https://github.com/YTAlexVid/clowncode-frontend/blob/main/src/components/chat/MessageInput.jsx) | Поле ввода с отправкой по Enter и счетчиком символов (FE-007.6) |
| [src/components/chat/Avatar.jsx](https://github.com/YTAlexVid/clowncode-frontend/blob/main/src/components/chat/Avatar.jsx) | Аватар с инициалами и цветом по имени (FE-007.6) |
| [src/components/chat/OnlineList.jsx](https://github.com/YTAlexVid/clowncode-frontend/blob/main/src/components/chat/OnlineList.jsx) | Панель Online со статусами (FE-007.7) |
| [src/components/chat/SystemMessage.jsx](https://github.com/YTAlexVid/clowncode-frontend/blob/main/src/components/chat/SystemMessage.jsx) | Системное сообщение «joined / left the chat» (FE-007.7) |
| [src/components/chat/chat.scss](https://github.com/YTAlexVid/clowncode-frontend/blob/main/src/components/chat/chat.scss) | Стили компонентов чата |


## Frontend: связь с сервером и тесты

| Файл | Что делает |
|---|---|
| [src/hooks/useChatSocket.js](https://github.com/YTAlexVid/clowncode-frontend/blob/main/src/hooks/useChatSocket.js) | Хук WebSocket-клиента: JWT, переподключение, обработка кода 4401 (FE-007.8) |
| [src/api/chatSocket.js](https://github.com/YTAlexVid/clowncode-frontend/blob/main/src/api/chatSocket.js) | Адрес WebSocket и код закрытия 4401 (FE-007.8) |
| [src/api/client.js](https://github.com/YTAlexVid/clowncode-frontend/blob/main/src/api/client.js) | `getChatHistory`: загрузка истории по HTTP (FE-007.9) |
| [docs/E2E_CHAT.md](https://github.com/YTAlexVid/clowncode-frontend/blob/main/docs/E2E_CHAT.md) | Отчет о сквозном тестировании чата со скриншотами (tests-007.3) |


## Репозитории

- Backend: https://github.com/YTAlexVid/clowncode-backend
- Frontend: https://github.com/YTAlexVid/clowncode-frontend
