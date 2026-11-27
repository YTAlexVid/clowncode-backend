# Развёртывание ИС «ClownCode»

Инструкция для того, кто поднимает систему впервые или на новой машине. Короткий путь для разработчика — раздел «Быстрый старт» в [README](../README.md). Эксплуатация (сбои, восстановление) будет в `runbook.md` к релизу 1.0.

Основные сервисы: `db` (PostgreSQL), `backend` (FastAPI), `frontend` (nginx со сборкой клиента). В версии 0.6 добавлены MailHog и опциональный Docker-исполнитель для проверки Python.

## 1. Требования

| Что | Требование |
| --- | --- |
| ОС | Linux, macOS или Windows с WSL 2 |
| Docker | Docker с Compose v2 (Docker Desktop или Docker Engine). Проверка: `docker compose version` |
| Порты | Свободен порт 8080 (или другой, заданный в `.env` переменной `WEB_PORT`) |
| Память | Рекомендуется от 2 ГБ, выделенных Docker |
| Git | Для клонирования репозиториев |

**Docker должен быть запущен** до любых команд `docker compose`. Проверка: `docker info` печатает сведения о сервере, а не ошибку подключения.

Python, Node.js и PostgreSQL на компьютере ставить не нужно: они внутри образов.

## 2. Расположение репозиториев

```
clowncode/
├── backend/
└── frontend/
```

```bash
mkdir clowncode && cd clowncode
git clone https://github.com/YTAlexVid/clowncode-backend.git backend
git clone https://github.com/YTAlexVid/clowncode-frontend.git frontend
```

**Почему рядом и под такими именами:** `backend/deploy/docker-compose.yml` собирает образ клиента из соседней папки по относительному пути `../../frontend`.

## 3. Переменные окружения

Переменные задаются в `backend/deploy/.env`. Файл не попадает в репозиторий (`.gitignore`), образец — [`deploy/.env.example`](../deploy/.env.example).

| Переменная | Назначение | Пример | Обязательна |
| --- | --- | --- | :---: |
| `DB_PASSWORD` | Пароль пользователя `postgres`; его же получает сервер. Если не задан, Compose остановится с сообщением об ошибке | `change-me-db-password` | да |
| `SECRET_KEY` | Ключ подписи JWT. Если не задан, Compose остановится с сообщением об ошибке | длинная случайная строка | да |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Срок жизни токена, минуты | `60` | нет (по умолчанию 60) |
| `WEB_PORT` | Порт на компьютере, на котором открывается система | `8080` | нет (по умолчанию 8080) |
| `BACKEND_IMAGE`, `FRONTEND_IMAGE` | Образы вместо локальной сборки (для выпущенных версий, раздел 6) | `clowncode-backend:local` | нет |

```bash
cd backend/deploy
cp .env.example .env    # один раз; затем задайте свои значения
```

Сгенерировать ключ: `python -c "import secrets; print(secrets.token_urlsafe(48))"`.

## 4. Запуск, проверка, остановка

```bash
cd backend/deploy
docker compose up --build -d    # сборка образов и запуск в фоне
docker compose ps               # db — healthy, backend — healthy, frontend — running
```

Первый запуск включает сборку обоих образов и загрузку базовых (`postgres`, `python`, `node`, `nginx`), поэтому занимает дольше последующих. Сервер готов, когда `docker compose ps` показывает `healthy` у `backend`; клиент стартует только после этого.

**Проверка:**

| Действие | Ожидаемый результат |
| --- | --- |
| `curl http://localhost:8080/api/health` | `{"status":"UP"}` |
| Открыть http://localhost:8080 | Страница ClownCode с формой входа; индикатор «API online» в шапке зелёный |
| Открыть http://localhost:8080/api/docs | Swagger UI с описанием API |

**Остановка:**

| Команда | Что происходит |
| --- | --- |
| `docker compose down` | Контейнеры удаляются, данные БД остаются в томе `db-data` |
| `docker compose down -v` | Удаляется и том: **все данные БД теряются** |

Загрузить каталог задач (один раз после первого запуска):

```bash
docker compose exec backend python scripts/seed_tasks.py
```

## 5. Сервисы

| Сервис | Образ | Порт в сети Compose | Порт наружу | Том | Зависит от |
| --- | --- | :---: | :---: | --- | --- |
| `db` | `postgres:15` | 5432 | — | `db-data` | — |
| `backend` | собирается из `backend/Dockerfile` (Python 3.12) | 8000 | — | — | `db` (`service_healthy`) |
| `frontend` | собирается из `frontend/Dockerfile` (Node 22 → nginx 1.27) | 80 | **8080** (`WEB_PORT`) | — | `backend` (`service_healthy`) |

Снаружи открыт только порт nginx: браузер ходит на один адрес, запросы `/api/` nginx пересылает серверу (префикс `/api` отбрасывается), `/api/ws/` — WebSocket чата. Сервисы находят друг друга по имени (`db`, `backend`) в сети Compose. База данных и сервер наружу не опубликованы. Схема — [`c4/c4-container.svg`](c4/c4-container.svg).

## 6. Запуск выпущенной версии

Выберите одинаковый тег в обоих репозиториях. Для проверки кандидата используйте соответствующий тег с суффиксом `-rc.1` в обеих командах.

```bash
git -C backend fetch --tags origin
git -C frontend fetch --tags origin
git -C backend checkout v0.6.0
git -C frontend checkout v0.6.0
cd backend/deploy
cp .env.example .env   # только если файла ещё нет
```

Заполните `DB_PASSWORD` и `SECRET_KEY`. Для реальной проверки Python в версии 0.6 задайте `JUDGE_MODE=remote` и длинный случайный `JUDGE_WORKER_KEY`. Запускайте исполнитель на отдельном доверенном хосте или в виртуальной машине. Подробности в [инструкции Docker judge](docker-judge.md).

```bash
docker pull python:3.12-alpine
docker compose -p clowncode-06 --profile judge up --build -d --wait
docker compose -p clowncode-06 exec backend python scripts/seed_tasks.py
curl http://localhost:8080/api/health
```

Отдельное имя Compose создаёт отдельные тома для проверки версии. Остановите предыдущую копию или настройте другие порты `WEB_PORT`, `MAILHOG_UI_PORT` и согласуйте `FRONTEND_URL`. Для обновления существующей БД 0.4 примените SQL-файлы `001`–`005` из каталога [sql](../sql) по порядку. Для версий до 0.6 используйте настройки и команды из документации выбранного тега. В версии 0.2 общий Docker Compose ещё отсутствует.

## 7. Типичные проблемы

| Симптом | Причина | Решение |
| --- | --- | --- |
| `Cannot connect to the Docker daemon` | Docker не запущен | Запустите Docker, проверьте `docker info` |
| `port is already allocated` | Порт 8080 занят другой программой | Задайте другой порт: `WEB_PORT=8081` в `.env` и перезапустите |
| `задайте DB_PASSWORD в deploy/.env` или `задайте SECRET_KEY…` | Нет файла `.env` или в нём пустое значение | `cp .env.example .env` и заполните |
| `password authentication failed` | Пароль в `.env` изменили после первого запуска, а том хранит старый | Верните старый пароль или удалите том: `docker compose down -v` |
| Страница показывает «API offline» | Сервер не запустился или не видит БД | `docker compose logs backend` |
| `curl .../api/health` возвращает 503 | Сервер работает, но БД недоступна | `docker compose logs db` |
| Изменения в коде не видны | Запущен старый образ | `docker compose up --build` |
| Пустой каталог задач | Задачи не загружены | Команда загрузки в разделе 4 |

## 8. Клиент и сервер на разных машинах (по VPN)

Это режим разработки без Docker: сервер запущен на одном компьютере, клиент на другом, оба в одной VPN-сети (Tailscale; подойдут Radmin VPN, Hamachi, ngrok, Cloudflared — схема та же, меняется адрес).

```
Машина A (сервер)                          Машина B (клиент)
uvicorn  0.0.0.0:8000   <--- VPN-сеть --->  vite  :3000  (браузер открывает страницу)
PostgreSQL / SQLite                          запросы идут на http://<VPN-адрес A>:8000
```

**1. Общая VPN-сеть (обе машины).** Установить Tailscale (https://tailscale.com/download), войти в один аккаунт или пригласить второго участника (Admin console → Users → Invite, либо Share node). Адрес сервера вида `100.x.y.z`: `tailscale ip -4` на машине A. Проверка с машины B: `ping 100.x.y.z`.

**2. Сервер (машина A).**

```bash
cd backend
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
cp .env.example .env     # DATABASE_URL, SECRET_KEY; для быстрой проверки: DATABASE_URL=sqlite:///./clowncode.db
# при необходимости ограничить источники: CORS_ORIGINS=http://100.x.y.w:3000 (адрес машины B)
uvicorn main:app --host 0.0.0.0 --port 8000
```

- `--host 0.0.0.0` обязателен: по умолчанию uvicorn слушает только `127.0.0.1`.
- Брандмауэр: разрешить входящие на порт 8000. Windows: `New-NetFirewallRule -DisplayName "ClownCode API" -Direction Inbound -Protocol TCP -LocalPort 8000 -Action Allow` (PowerShell от администратора). macOS: при первом запросе нажать «Разрешить».
- Пользователя создают через Swagger `http://100.x.y.z:8000/docs` → `POST /auth/register` или `python cli.py create --username alex --email alex@example.com --password secret123`.
- Проверка с машины B: `curl http://100.x.y.z:8000/health` должен вернуть `{"status":"UP"}`.

**3. Клиент (машина B).**

```bash
cd frontend
npm install
cp .env.example .env
```

В `.env`: `VITE_USE_MOCK=false` и `VITE_API_URL=http://100.x.y.z:8000` (VPN-адрес машины A). Перед первым запуском на машине A один раз загрузите задачи: `python scripts/seed_tasks.py`. Запуск: `npm start` (откроется http://localhost:3000). После изменения `.env` dev-сервер нужно перезапустить.

**4. Как убедиться, что это работает по сети.**

1. В шапке страницы зелёный индикатор «API online»; красный «API offline» означает, что клиент не достучался до сервера.
2. После входа в шапке видны первые буквы имени пользователя, при наведении — email: данные пришли с сервера по JWT (`GET /auth/me`).
3. Открыть каталог, выбрать задачу, отправить решение: в журнале машины A появятся `GET /tasks/ -> 200`, `GET /tasks/1 -> 200`, `POST /submissions/ -> 201`.
4. Неверный пароль → «Incorrect email or password» (401). Остановить сервер → «Cannot reach the server at …».

**Если не работает:**

| Симптом | Причина и решение |
| --- | --- |
| «Cannot reach the server» в клиенте | Сервер не запущен или запущен без `--host 0.0.0.0`; брандмауэр блокирует порт 8000; неверный `VITE_API_URL`; машины не в одной VPN-сети (`ping`). После правки `.env` перезапустите `npm start` |
| Ошибка CORS в консоли браузера | Адрес клиента не входит в `CORS_ORIGINS` на сервере (по умолчанию разрешены все источники) |
| «API online», но вход не проходит | Пользователь не создан на сервере или неверный пароль (минимум 8 символов в форме) |
| Страница клиента не открывается с третьего устройства | Dev-сервер слушает все интерфейсы (`host: true`), нужно разрешить порт 3000 в брандмауэре |
| Вместо Tailscale используется ngrok | На машине A: `ngrok http 8000`, адрес вида `https://xxxx.ngrok-free.app` указать в `VITE_API_URL` |
# Почта для разработки

Compose запускает MailHog, который принимает сообщения по SMTP на `mailhog:1025`
внутри сети Compose. Просмотреть письма можно на том же компьютере по адресу
`http://localhost:8025` (порт задаётся `MAILHOG_UI_PORT`). Настройки сервера:
`SMTP_HOST`, `SMTP_PORT` и `MAIL_FROM` в `deploy/.env`. MailHog предназначен
для разработки и не доставляет письма реальным получателям.

