from __future__ import annotations

from collections import defaultdict
from typing import DefaultDict

from fastapi import WebSocket


class RoomManager:
    """Manages active WebSocket connections grouped by room_id."""

    def __init__(self) -> None:
        self.rooms: DefaultDict[str, dict[str, set[WebSocket]]] = defaultdict(lambda: defaultdict(set))

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms[room_id][username].add(websocket)
        await self.broadcast(
            room_id,
            {
                "type": "user_joined",
                "room_id": room_id,
                "username": username,
            },
        )

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        room = self.rooms.get(room_id)
        if not room:
            return

        connections = room.get(username)
        if connections:
            connections.discard(websocket)
            if not connections:
                room.pop(username, None)

        if not room:
            self.rooms.pop(room_id, None)

    async def broadcast(self, room_id: str, payload: dict) -> None:
        room = self.rooms.get(room_id, {})
        for connections in list(room.values()):
            for websocket in list(connections):
                await websocket.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return sorted(self.rooms.get(room_id, {}).keys())

    def clear(self) -> None:
        self.rooms.clear()


room_manager = RoomManager()
