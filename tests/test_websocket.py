from __future__ import annotations

import queue
import threading
import time

import pytest
from starlette.websockets import WebSocketDisconnect


def drain_join_event(ws, username: str, room_id: str):
    event = ws.receive_json()
    assert event == {"type": "user_joined", "room_id": room_id, "username": username}


def test_connect_to_room_with_valid_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        drain_join_event(ws, "alice", "python")
        response = client.get("/rooms/python/users")
        assert response.json() == {"room_id": "python", "users": ["alice"]}


def test_connect_without_username_is_closed_with_1008(client):
    with pytest.raises(WebSocketDisconnect) as exc_info:
        with client.websocket_connect("/ws/rooms/python"):
            pass

    assert exc_info.value.code == 1008


def test_send_message_and_receive_response(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        drain_join_event(ws, "alice", "python")
        ws.send_json({"type": "message", "text": "Всем привет"})

        assert ws.receive_json() == {
            "type": "message",
            "room_id": "python",
            "username": "alice",
            "text": "Всем привет",
        }


def test_two_clients_in_same_room_receive_same_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        drain_join_event(alice, "alice", "python")
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob:
            drain_join_event(alice, "bob", "python")
            drain_join_event(bob, "bob", "python")

            alice.send_json({"type": "message", "text": "Hello"})

            expected = {"type": "message", "room_id": "python", "username": "alice", "text": "Hello"}
            assert alice.receive_json() == expected
            assert bob.receive_json() == expected


def test_users_from_different_rooms_do_not_receive_foreign_messages(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        drain_join_event(alice, "alice", "python")
        with client.websocket_connect("/ws/rooms/js?username=bob") as bob:
            drain_join_event(bob, "bob", "js")

            alice.send_json({"type": "message", "text": "Only python"})
            assert alice.receive_json() == {
                "type": "message",
                "room_id": "python",
                "username": "alice",
                "text": "Only python",
            }

            received = queue.Queue()

            def try_receive():
                try:
                    received.put(bob.receive_json())
                except Exception as exc:  # noqa: BLE001 - test helper stores close exceptions too
                    received.put(exc)

            thread = threading.Thread(target=try_receive, daemon=True)
            thread.start()
            time.sleep(0.15)

            assert received.empty()
            bob.close()
            thread.join(timeout=1)


def test_too_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        drain_join_event(ws, "alice", "python")
        ws.send_json({"type": "message", "text": "x" * 301})

        assert ws.receive_json() == {"type": "error", "detail": "Message is too long"}


def test_disconnected_user_is_not_returned_by_users_route(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        drain_join_event(ws, "alice", "python")
        assert client.get("/rooms/python/users").json()["users"] == ["alice"]

    assert client.get("/rooms/python/users").json() == {"room_id": "python", "users": []}
