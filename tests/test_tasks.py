from __future__ import annotations


def task_payload(**overrides):
    payload = {
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты для основных сценариев",
        "status": "todo",
        "priority": 4,
    }
    payload.update(overrides)
    return payload


def test_create_task_success(client):
    response = client.post("/tasks", json=task_payload(), headers={"X-User-Id": "10"})

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты для основных сценариев",
        "status": "todo",
        "priority": 4,
        "owner_id": 10,
    }


def test_create_task_title_too_short_returns_422(client):
    response = client.post("/tasks", json=task_payload(title="ab"), headers={"X-User-Id": "10"})

    assert response.status_code == 422


def test_create_task_without_user_header_returns_401(client):
    response = client.post("/tasks", json=task_payload())

    assert response.status_code == 401


def test_user_sees_only_own_tasks(client):
    client.post("/tasks", json=task_payload(title="Задача пользователя 10"), headers={"X-User-Id": "10"})
    client.post("/tasks", json=task_payload(title="Задача пользователя 20"), headers={"X-User-Id": "20"})

    response = client.get("/tasks", headers={"X-User-Id": "10"})

    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["owner_id"] == 10
    assert tasks[0]["title"] == "Задача пользователя 10"


def test_filter_tasks_by_status_and_min_priority(client):
    headers = {"X-User-Id": "10"}
    client.post("/tasks", json=task_payload(title="Низкий todo", status="todo", priority=2), headers=headers)
    client.post("/tasks", json=task_payload(title="Высокий todo", status="todo", priority=5), headers=headers)
    client.post("/tasks", json=task_payload(title="Высокий done", status="done", priority=5), headers=headers)

    response = client.get("/tasks?status=todo&min_priority=4", headers=headers)

    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Высокий todo"


def test_update_task_status_success(client):
    headers = {"X-User-Id": "10"}
    created = client.post("/tasks", json=task_payload(), headers=headers).json()

    response = client.patch(f"/tasks/{created['id']}/status", json={"status": "done"}, headers=headers)

    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_get_foreign_or_missing_task_returns_404(client):
    created = client.post("/tasks", json=task_payload(), headers={"X-User-Id": "10"}).json()

    foreign_response = client.get(f"/tasks/{created['id']}", headers={"X-User-Id": "20"})
    missing_response = client.get("/tasks/999", headers={"X-User-Id": "10"})

    assert foreign_response.status_code == 404
    assert missing_response.status_code == 404


def test_delete_task_success(client):
    headers = {"X-User-Id": "10"}
    created = client.post("/tasks", json=task_payload(), headers=headers).json()

    delete_response = client.delete(f"/tasks/{created['id']}", headers=headers)
    get_response = client.get(f"/tasks/{created['id']}", headers=headers)

    assert delete_response.status_code == 204
    assert get_response.status_code == 404


def test_health_route(client, monkeypatch):
    monkeypatch.setenv("APP_ENV", "docker")

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "env": "docker"}
