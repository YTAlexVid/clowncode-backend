# Протокол группового чата (WebSocket)

Чат работает по WebSocket: клиент подключается к `/ws/chat`, отправляет текстовые сообщения, а сервер
рассылает каждое сообщение всем пользователям, которые сейчас online (групповая рассылка, часть 1).
Все кадры - JSON в текстовом формате. Swagger UI WebSocket не показывает, поэтому протокол описан здесь.

## Подключение

```
ws://<host>:8000/ws/chat?token=<JWT>
```

JWT берется из `POST /auth/login` (поле `access_token`). Браузерный `WebSocket` не умеет задавать заголовок
`Authorization`, поэтому токен передается в query-параметре `token`.

Если токена нет или он неверный/просрочен, сервер принимает соединение и сразу закрывает его с кодом **4401**
(`Token required` или `Invalid or expired token`).

| Код закрытия | Значение |
|---|---|
| 1000 / 1001 | Обычное закрытие клиентом |
| 4401 | Нет токена или токен неверный/просрочен |

## Сообщения клиента

### `message` - отправить сообщение всем

```json
{"type": "message", "text": "Hello, I need help"}
```

Длина `text` - не более 1000 символов. Пробелы по краям обрезаются, текст из одних пробелов отклоняется.

## Сообщения сервера

### `presence` - кто online

Приходит одному клиенту сразу после подключения.

```json
{"type": "presence", "users": [{"user_id": 1, "username": "alex"}, {"user_id": 2, "username": "ann"}]}
```

### `user_joined` / `user_left` - вход и выход

Рассылается остальным, когда пользователь подключился (первое подключение) или ушел (закрыто последнее).
Если у одного пользователя открыто несколько вкладок, события приходят только для первой и последней.

```json
{"type": "user_joined", "user_id": 2, "username": "ann", "online": 2}
{"type": "user_left", "user_id": 2, "username": "ann", "online": 1}
```

`online` - сколько пользователей online после события.

### `message` - сообщение чата

Рассылается всем online, включая отправителя. Сообщение сохраняется в таблицу `chat_messages`.

```json
{
  "type": "message",
  "id": 15,
  "user_id": 1,
  "username": "alex",
  "text": "Hello, I need help",
  "created_at": "2026-10-31T21:03:12"
}
```

### `error` - ошибка запроса

Приходит только отправителю, соединение остается открытым.

```json
{"type": "error", "detail": "Message is empty"}
```

| detail | Причина |
|---|---|
| `Invalid JSON` | Кадр не является JSON |
| `Unknown message type` | `type` не равен `message` или кадр не объект |
| `Message is empty` | Текст состоит только из пробелов |
| `Message must be 1-1000 characters` | Нет поля `text` или его длина больше 1000 символов |

## Пример клиента (JavaScript)

```js
const socket = new WebSocket(`ws://localhost:8000/ws/chat?token=${token}`);

socket.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type === 'message') console.log(`${data.username}: ${data.text}`);
};

socket.onopen = () => socket.send(JSON.stringify({ type: 'message', text: 'Hello!' }));
```
