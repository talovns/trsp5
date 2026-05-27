from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage
from app.websocket_manager import room_manager


@pytest.fixture(autouse=True)
def clean_state() -> None:
    storage.clear()
    room_manager.clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
