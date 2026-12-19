import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def activity_data():
    return {
        "Robotics & Chess": {
            "description": "Test activity",
            "schedule": "Monday",
            "max_participants": 10,
            "participants": ["student+test@example.com", "other@example.com"],
        },
        "Other Activity": {
            "description": "Another test activity",
            "schedule": "Tuesday",
            "max_participants": 10,
            "participants": ["student+test@example.com"],
        },
    }


@pytest.fixture
def client(monkeypatch, activity_data):
    monkeypatch.setattr(app_module, "activities", activity_data)
    with TestClient(app_module.app) as test_client:
        yield test_client
