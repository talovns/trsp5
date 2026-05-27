from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_current_user, get_storage
from app.schemas import TaskCreate, TaskRead, TaskStatus, TaskStatusUpdate
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _get_owned_task_or_404(storage: TaskStorage, task_id: int, owner_id: int) -> dict:
    task = storage.get_task(task_id)
    if task is None or task["owner_id"] != owner_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return task


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    payload: TaskCreate,
    current_user: dict = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> dict:
    return storage.create_task(payload.model_dump(), owner_id=current_user["id"])


@router.get("", response_model=list[TaskRead], status_code=status.HTTP_200_OK)
async def list_tasks(
    status: TaskStatus | None = None,
    min_priority: int | None = None,
    current_user: dict = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> list[dict]:
    if min_priority is not None and not 1 <= min_priority <= 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="min_priority must be between 1 and 5",
        )

    result = [task for task in storage.tasks.values() if task["owner_id"] == current_user["id"]]
    if status is not None:
        result = [task for task in result if task["status"] == status]
    if min_priority is not None:
        result = [task for task in result if task["priority"] >= min_priority]
    return result


@router.get("/{task_id}", response_model=TaskRead, status_code=status.HTTP_200_OK)
async def get_task(
    task_id: int,
    current_user: dict = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> dict:
    return _get_owned_task_or_404(storage, task_id, current_user["id"])


@router.patch("/{task_id}/status", response_model=TaskRead, status_code=status.HTTP_200_OK)
async def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    current_user: dict = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> dict:
    task = _get_owned_task_or_404(storage, task_id, current_user["id"])
    task["status"] = payload.status
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    current_user: dict = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> Response:
    _get_owned_task_or_404(storage, task_id, current_user["id"])
    storage.delete_task(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
