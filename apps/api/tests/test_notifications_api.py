"""Notifications and achievement sync."""

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

NATIVE = {"X-Client-Platform": "native"}


@pytest.fixture
def client(settings) -> TestClient:  # type: ignore[no-untyped-def]
    return TestClient(create_app(settings))


def register(client: TestClient, email: str = "ana@colegio.edu") -> str:
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Ana Pérez", "password": "Una-clave-larga1!"},
        headers=NATIVE,
    )
    return response.json()["access_token"]  # type: ignore[no-any-return]


def auth(token: str) -> dict[str, str]:
    return {**NATIVE, "Authorization": f"Bearer {token}"}


class TestAchievementSync:
    def test_sync_unlocks_and_is_idempotent(self, client: TestClient) -> None:
        token = register(client)

        first = client.post(
            "/api/v1/achievements/sync",
            json={"completed_lessons": 5, "passed_activities": 1, "finished_courses": 1},
            headers=auth(token),
        )
        assert first.status_code == 200
        body = first.json()
        assert "primer-paso" in body["newly_unlocked"]
        assert body["notifications_created"] >= 1

        second = client.post(
            "/api/v1/achievements/sync",
            json={"completed_lessons": 5, "passed_activities": 1, "finished_courses": 1},
            headers=auth(token),
        )
        assert second.json()["newly_unlocked"] == []
        assert second.json()["notifications_created"] == 0

    def test_negative_progress_is_rejected(self, client: TestClient) -> None:
        token = register(client)
        response = client.post(
            "/api/v1/achievements/sync",
            json={"completed_lessons": -1, "passed_activities": 0, "finished_courses": 0},
            headers=auth(token),
        )
        assert response.status_code == 422


class TestNotifications:
    def test_list_mark_read_and_read_all(self, client: TestClient) -> None:
        token = register(client, "luis@colegio.edu")
        client.post(
            "/api/v1/achievements/sync",
            json={"completed_lessons": 1, "passed_activities": 0, "finished_courses": 0},
            headers=auth(token),
        )

        listing = client.get("/api/v1/notifications", headers=auth(token))
        assert listing.status_code == 200
        data = listing.json()
        assert data["unread_count"] >= 1
        notification_id = data["items"][0]["id"]

        marked = client.post(
            f"/api/v1/notifications/{notification_id}/read", headers=auth(token)
        )
        assert marked.json()["ok"] is True

        client.post(
            "/api/v1/achievements/sync",
            json={"completed_lessons": 5, "passed_activities": 1, "finished_courses": 0},
            headers=auth(token),
        )
        all_read = client.post("/api/v1/notifications/read-all", headers=auth(token))
        assert all_read.status_code == 200
        assert all_read.json()["marked"] >= 0