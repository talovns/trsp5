from __future__ import annotations


def payload(title: str, status: str = "todo", priority: int = 3):
    return {
        "title": title,
        "description": None,
        "status": status,
        "priority": priority,
    }


def test_users_me_returns_current_user(client):
    response = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})

    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}


def test_user_without_header_receives_401(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_regular_user_receives_403_for_admin_stats(client):
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})

    assert response.status_code == 403


def test_admin_receives_stats_for_all_tasks(client):
    client.post("/tasks", json=payload("Task one", status="todo"), headers={"X-User-Id": "10"})
    client.post("/tasks", json=payload("Task two", status="done"), headers={"X-User-Id": "20"})
    client.post("/tasks", json=payload("Task three", status="in_progress"), headers={"X-User-Id": "20"})

    response = client.get("/admin/stats", headers={"X-User-Id": "1", "X-User-Role": "admin"})

    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 3,
        "by_status": {"todo": 1, "in_progress": 1, "done": 1},
    }


def test_regular_user_cannot_delete_foreign_task_via_tasks_router(client):
    created = client.post("/tasks", json=payload("Foreign task"), headers={"X-User-Id": "20"}).json()

    response = client.delete(f"/tasks/{created['id']}", headers={"X-User-Id": "10"})

    assert response.status_code == 404


def test_admin_can_delete_foreign_task_via_admin_router(client):
    created = client.post("/tasks", json=payload("Foreign task"), headers={"X-User-Id": "20"}).json()

    response = client.delete(
        f"/admin/tasks/{created['id']}",
        headers={"X-User-Id": "1", "X-User-Role": "admin"},
    )
    check = client.get(f"/tasks/{created['id']}", headers={"X-User-Id": "20"})

    assert response.status_code == 204
    assert check.status_code == 404


def test_swagger_routes_are_grouped_by_tags(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    assert schema["paths"]["/tasks"]["post"]["tags"] == ["tasks"]
    assert schema["paths"]["/users/me"]["get"]["tags"] == ["users"]
    assert schema["paths"]["/admin/stats"]["get"]["tags"] == ["admin"]
