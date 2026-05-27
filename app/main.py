from __future__ import annotations

import os

from fastapi import FastAPI

from app.routers import admin, rooms, tasks, users

app = FastAPI(
    title="Tasks API with WebSocket Rooms",
    version="1.0.0",
)

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(rooms.router)


@app.get("/health", tags=["health"])
async def health() -> dict:
    return {
        "status": "ok",
        "env": os.getenv("APP_ENV", "local"),
    }
