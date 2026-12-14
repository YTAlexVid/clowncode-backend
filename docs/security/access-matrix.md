# Матрица доступа ClownCode

Срез — backend main после SCRUM-150. Роли проверяются по данным БД. «Только свои» относится к объектам и диалогам текущего пользователя. Без входа защищённый маршрут возвращает 401, при неподходящей роли — 403, для чужого закрытого объекта — 403 или 404.

| Операция из OpenAPI | Гость | Пользователь | Администратор | Тест или способ проверки |
| --- | --- | --- | --- | --- |
| GET / | да | да | да | Swagger |
| GET /health | да | да | да | test_health.py |
| POST /auth/register | да | да | да | test_auth.py |
| POST /auth/login | да | да | да | test_auth.py |
| GET /auth/me | нет | только свои | только свои | test_guest_protected_operation |
| GET /auth/verify-email | да | да | да | test_email_verification.py |
| POST /auth/resend-verification | да | да | да | test_email_verification.py |
| PUT /auth/email | нет | только свои | только свои | test_guest_protected_operation |
| GET /users/ | нет | да, публичные поля | да | test_guest_protected_operation |
| POST /users/ | нет | нет | да | test_member_admin_operation |
| GET /users/{user_id} | нет | только свои | да | test_member_other_user |
| PUT /users/{user_id} | нет | только свои | да | test_member_other_user |
| DELETE /users/{user_id} | нет | нет | да | test_member_admin_operation |
| POST /users/me/avatar | нет | только свои | только свои | test_guest_cannot_upload_avatar |
| DELETE /users/me/avatar | нет | только свои | только свои | test_guest_protected_operation |
| GET /tasks/ | да, публичный каталог | да | да | test_task_catalog.py |
| GET /tasks/?solved=true | нет | только свои | только свои | test_guest_protected_operation |
| GET /tasks/search | да | да | да | test_task_search.py |
| GET /tasks/{task_id} | да | да | да | test_integration_tasks.py |
| GET /tasks/{task_id}/test-cases | нет | нет | да | test_member_admin_operation |
| PUT /tasks/{task_id}/test-cases | нет | нет | да | test_member_admin_operation |
| POST /tasks/ | нет | нет | да | test_member_admin_operation |
| PUT /tasks/{task_id} | нет | нет | да | test_member_admin_operation |
| DELETE /tasks/{task_id} | нет | нет | да | test_member_admin_operation |
| POST /submissions/ | нет | только свои | только свои | test_guest_protected_operation |
| GET /submissions/{submission_id} | нет | только свои | только свои | test_submission_and_dialog_scope |
| GET /submissions/me/history | нет | только свои | только свои | test_submission_and_dialog_scope |
| GET /submissions/me/stats | нет | только свои | только свои | test_guest_protected_operation |
| GET /chat/messages | нет | да | да | test_guest_protected_operation |
| GET /chat/dialogs | нет | только свои | только свои | test_guest_protected_operation |
| GET /chat/dialogs/{other_id}/messages | нет | только свои | только свои | test_submission_and_dialog_scope |
| POST /chat/dialogs/{other_id}/read | нет | только свои | только свои | test_guest_protected_operation |
| GET /preferences/language | да | да | да | test_preferences.py |
| PUT /preferences/language | да | да | да | test_preferences.py |
| POST /client-logs | да | да | да | test_client_logs.py |

Вне OpenAPI REST: WebSocket `/ws/chat` требует токен (test_chat_ws.py).
Файлы аватаров по `/media/{file}` доступны публично по URL. Отметить при согласовании матрицы как отдельное замечание, если требование к файлам распространяется на аватары. API загрузки и удаления действует только для своего аватара. Раздача аватаров и проверка доступа к объектам требуют отдельного решения по политике продукта.

Для решений и истории чата используются только перечисленные методы API. Сценарии изменения или удаления чужого решения применимы при появлении соответствующих маршрутов.
