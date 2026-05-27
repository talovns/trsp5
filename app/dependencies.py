from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from app.storage import TaskStorage, storage


async def get_current_user(
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
    x_user_role: Annotated[str, Header(alias="X-User-Role")] = "user",
) -> dict:
    """Read a simplified authenticated user from HTTP headers."""
    if x_user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id header is required",
        )

    try:
        user_id = int(x_user_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id must be an integer",
        ) from exc

    role = x_user_role.strip().lower() or "user"
    if role not in {"user", "admin"}:
        role = "user"

    return {"id": user_id, "role": role}


async def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """Allow access only for users with role admin."""
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin role is required",
        )
    return current_user


def get_storage() -> TaskStorage:
    """Return the shared in-memory storage instance."""
    return storage
