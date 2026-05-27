from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_storage, require_admin
from app.schemas import AdminStats
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStats, status_code=status.HTTP_200_OK)
async def get_stats(
    _admin: dict = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage),
) -> dict:
    by_status = {"todo": 0, "in_progress": 0, "done": 0}
    for task in storage.tasks.values():
        by_status[task["status"]] += 1
    return {
        "total_tasks": len(storage.tasks),
        "by_status": by_status,
    }


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_task(
    task_id: int,
    _admin: dict = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage),
) -> Response:
    if not storage.delete_task(task_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
