# Документация проекта «ClownCode»

Оглавление документации. Новый документ попадает в таблицу в том же pull request, в котором создан.

## Документы в репозитории

| Документ | Что в нём | С релиза |
| --- | --- | :---: |
| [`requirements/traceability.md`](requirements/traceability.md) | Матрица трассируемости: бизнес-цель → история → вариант использования → требование → задача → тест | 0.4 |
| [`database.md`](database.md) | База данных: СУБД, подключение, соглашения, миграции, резервные копии | 0.2 |
| [`deployment.md`](deployment.md) | Развёртывание: требования, переменные, сервисы, типичные проблемы, работа по VPN | 0.2 |
| [`local-development.md`](local-development.md) | Запуск сервера без Docker, тесты | 0.2 |
| [`adr/`](adr/) | Архитектурные решения: [ADR-0001](adr/ADR-0001-technology-stack.md) — стек, [ADR-0002](adr/ADR-0002-layered-monolith.md) — архитектура сервера | 0.2 / 0.4 |
| [`c4/`](c4/README.md) | Архитектура C4: контекст и контейнеры (компоненты сервера — к релизу 0.6) | 0.4 |
| [`uml/`](uml/) | Варианты использования (`usecase.xml`, `usecase-diagram.png`), ER-диаграмма (`er-diagram.png`) | 0.2 |
| [`use-cases.md`](use-cases.md) | Роли и варианты использования | 0.2 |
| [`api-description.md`](api-description.md) | Описание эндпоинтов простым языком | 0.2 |
| [`swagger-guide.md`](swagger-guide.md) | Как пользоваться Swagger UI и схемой OpenAPI | 0.2 |
| [`jwt-auth.md`](jwt-auth.md) | Аутентификация по JWT | 0.2 |
| [`logging.md`](logging.md) | Журналирование (loguru, ротация) | 0.2 |
| [`chat-protocol.md`](chat-protocol.md) | Протокол WebSocket-чата | 0.4 |
| [`chat-implementation-links.md`](chat-implementation-links.md) | Где что реализовано в чате | 0.4 |
| [`task-catalog.md`](task-catalog.md) | Каталог стартовых задач и работа заглушки проверки | 0.2 |

Появятся позже: `release-plan.md` и `CHANGELOG.md` (график релизов и журнал выпусков), `runbook.md` (эксплуатация, релиз 1.0), `user-guide.md` (руководство пользователя, релиз 0.8).

Вне `docs/`:

| Файл | Что в нём |
| --- | --- |
| [`../README.md`](../README.md) | Что это и как запустить |
| [`../CONTRIBUTING.md`](../CONTRIBUTING.md) | Правила работы с репозиторием |
| [`../api/openapi.yaml`](../api/openapi.yaml) | Контракт API |
| [`../deploy/docker-compose.yml`](../deploy/docker-compose.yml) | Вся система одной командой |

## Документы в хранилище команды

Документы в формате `.docx` лежат в хранилище документов команды: **ссылка на хранилище — НУЖНО ВСТАВИТЬ перед сдачей**. Они не дублируются в репозитории.

| Документ | Что в нём |
| --- | --- |
| `01-Customer-Software-Requirements-ClownCode.docx` | Пользовательские требования |
| `01-Устав-проекта-ClownCode.docx` | Устав проекта, бизнес-цели |
| `02-UseCases-scenarios-ClownCode.docx` | Варианты использования и сценарии |
| `02-Ресурсы-проекта-ClownCode.docx` | Ссылки на ресурсы проекта |
| `03-План-управления-коммуникациями-ClownCode.docx` | План управления коммуникациями |
| `05-План-управления-рисками-ClownCode.docx` | План управления рисками |
| `Scrum-meetings-ClownCode.docx` | Отчёты по митингам (обновляется каждую неделю) |
| `Scrum-Review-Retrospective-ClownCode.docx` | Отчёт по обзору и ретроспективе спринта |
| `Scrum-Metrics-ClownCode.xlsx` | Метрики команды (обновляется каждый спринт) |

**Правило:** документ и диаграмма меняются в том же pull request, что и код, миграция или решение, которые они описывают.

**Как посмотреть диаграммы:** расширение PlantUML в IDE или `plantuml -tsvg docs/c4/*.puml`. ER-диаграмма и диаграмма вариантов использования — изображения; исходник последней (draw.io) — [`uml/usecase.xml`](uml/usecase.xml).

## Спринт 7

- [Руководство пользователя](user-guide/README.md).
