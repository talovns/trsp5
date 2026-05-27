from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

TaskStatus = Literal["todo", "in_progress", "done"]
UserRole = Literal["user", "admin"]


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=80)
    description: str | None = None
    status: TaskStatus = "todo"
    priority: int = Field(..., ge=1, le=5)


class TaskRead(TaskCreate):
    id: int
    owner_id: int


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class UserRead(BaseModel):
    id: int
    role: UserRole


class AdminStats(BaseModel):
    total_tasks: int
    by_status: dict[str, int]


class RoomUsers(BaseModel):
    room_id: str
    users: list[str]
