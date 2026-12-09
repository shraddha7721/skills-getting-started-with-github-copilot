import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def test_activity(monkeypatch):
    activity = {
        "description": "A test activity",
        "schedule": "Mondays, 3:00 PM",
        "max_participants": 10,
        "participants": ["existing@example.com"],
    }
    monkeypatch.setitem(activities, "Test Activity", activity)
    return activity


def test_get_activities_returns_activity(client, test_activity):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json()["Test Activity"] == test_activity


def test_signup_adds_participant(client, test_activity):
    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": "new@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {"message": "Signed up new@example.com for Test Activity"}
    assert "new@example.com" in test_activity["participants"]


def test_signup_rejects_duplicate_participant(client, test_activity):
    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": "existing@example.com"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_signup_rejects_unknown_activity(client):
    response = client.post(
        "/activities/Unknown%20Activity/signup",
        params={"email": "new@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(client, test_activity):
    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": "existing@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Unregistered existing@example.com from Test Activity"
    }
    assert "existing@example.com" not in test_activity["participants"]


def test_unregister_rejects_unregistered_participant(client, test_activity):
    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": "missing@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_rejects_unknown_activity(client):
    response = client.delete(
        "/activities/Unknown%20Activity/signup",
        params={"email": "missing@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
