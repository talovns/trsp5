from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class TaskStorage:
    """Simple in-memory task storage for demo and integration tests."""

    tasks: Dict[int, dict] = field(default_factory=dict)
    next_id: int = 1

    def create_task(self, payload: dict, owner_id: int) -> dict:
        task = {
            "id": self.next_id,
            **payload,
            "owner_id": owner_id,
        }
        self.tasks[self.next_id] = task
        self.next_id += 1
        return task

    def get_task(self, task_id: int) -> dict | None:
        return self.tasks.get(task_id)

    def delete_task(self, task_id: int) -> bool:
        if task_id not in self.tasks:
            return False
        del self.tasks[task_id]
        return True

    def clear(self) -> None:
        self.tasks.clear()
        self.next_id = 1


storage = TaskStorage()
