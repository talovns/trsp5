## Структура проекта

```text
app/
  __init__.py
  main.py
  dependencies.py
  schemas.py
  storage.py
  websocket_manager.py
  routers/
    __init__.py
    tasks.py
    users.py
    admin.py
    rooms.py
tests/
  conftest.py
  test_tasks.py
  test_websocket.py
  test_dependencies_and_routing.py
Dockerfile
docker-compose.yml
.dockerignore
.gitignore
requirements.txt
README.md
```

## Локальный запуск

Создать виртуальное окружение:

```bash
python -m venv .venv
```

Активировать окружение.

Windows PowerShell:

```bash
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

Установить зависимости:

```bash
pip install -r requirements.txt
```

Запустить приложение локально:

```bash
uvicorn app.main:app --reload
```

После запуска API будет доступно по адресу:

```text
http://localhost:8000
```

Swagger UI:

```text
http://localhost:8000/docs
```

## Запуск тестов

```bash
pytest
```

Тесты проверяют:

- создание, получение, фильтрацию, изменение и удаление задач;
- ошибки `401`, `403`, `404`, `422`;
- доступ пользователя только к своим задачам;
- административные маршруты;
- группировку маршрутов в Swagger по тегам;
- WebSocket-комнаты и обмен сообщениями;
- маршрут `/health`.

## Docker-запуск

Собрать и запустить контейнер:

```bash
docker compose up --build
```

Проверить API:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
```

Ожидаемый ответ для пустого списка задач:

```json
[]
```

Проверить состояние приложения:

```bash
curl http://localhost:8000/health
```

При запуске через Docker ожидаемый ответ:

```json
{
  "status": "ok",
  "env": "docker"
}
```

## Основные HTTP-маршруты

### Задачи

Все маршруты `/tasks` используют заголовок авторизации:

```text
X-User-Id: 10
```

Создание задачи:

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 10" \
  -d '{
    "title": "Подготовить тесты",
    "description": "Написать интеграционные тесты для основных сценариев",
    "status": "todo",
    "priority": 4
  }'
```

Список задач текущего пользователя:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
```

Фильтрация:

```bash
curl "http://localhost:8000/tasks?status=todo&min_priority=4" -H "X-User-Id: 10"
```

Получение одной задачи:

```bash
curl http://localhost:8000/tasks/1 -H "X-User-Id: 10"
```

Изменение статуса:

```bash
curl -X PATCH http://localhost:8000/tasks/1/status \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 10" \
  -d '{"status": "done"}'
```

Удаление задачи:

```bash
curl -X DELETE http://localhost:8000/tasks/1 -H "X-User-Id: 10"
```

### Пользователи

Текущий пользователь:

```bash
curl http://localhost:8000/users/me -H "X-User-Id: 10"
```

### Администратор

Для административных маршрутов нужен заголовок:

```text
X-User-Role: admin
```

Статистика:

```bash
curl http://localhost:8000/admin/stats \
  -H "X-User-Id: 1" \
  -H "X-User-Role: admin"
```

Администраторское удаление любой задачи:

```bash
curl -X DELETE http://localhost:8000/admin/tasks/1 \
  -H "X-User-Id: 1" \
  -H "X-User-Role: admin"
```

## WebSocket-комнаты

WebSocket-маршрут:

```text
/ws/rooms/{room_id}?username=alice
```

Пример:

```text
ws://localhost:8000/ws/rooms/python?username=alice
```

Сообщение от клиента:

```json
{
  "type": "message",
  "text": "Всем привет"
}
```

Ответ сервера всем пользователям комнаты:

```json
{
  "type": "message",
  "room_id": "python",
  "username": "alice",
  "text": "Всем привет"
}
```

Если сообщение длиннее 300 символов, отправителю возвращается ошибка:

```json
{
  "type": "error",
  "detail": "Message is too long"
}
```

Проверить активных пользователей комнаты:

```bash
curl http://localhost:8000/rooms/python/users
```