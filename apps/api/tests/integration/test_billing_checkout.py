"""Simulated checkout: start → confirm → pro entitlements; webhook idempotency."""

import asyncio
import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.core.config import Settings
from app.core.database import Base, Database
from app.main import create_app

TEST_DATABASE_URL = os.getenv("ILIA_TEST_DATABASE_URL")

pytestmark = pytest.mark.skipif(
    not TEST_DATABASE_URL,
    reason="ILIA_TEST_DATABASE_URL is not set (run `docker compose up -d` first)",
)

NATIVE = {"X-Client-Platform": "native"}
WEBHOOK_SECRET = "dev-simulated-webhook"

TABLES = (
    "billing.webhook_event, billing.invoice, billing.checkout_session, "
    "billing.subscription, audit.audit_log, identity.app_user, billing.plan"
)

PLANS = """
INSERT INTO billing.plan (id, code, name, description, monthly_evaluations, allowed_levels,
                  can_issue_certificates, can_post_in_forum, price_cents, is_default)
VALUES
 (gen_random_uuid(), 'free', 'Gratis', '', 2, '["beginner"]', false, false, 0, true),
 (gen_random_uuid(), 'pro', 'Completo', '', 200,
  '["beginner","intermediate","expert"]', true, true, 1999, false)
"""


async def _run_sql(statements: list[str], create_schema: bool = False) -> None:
    db = Database(Settings(database_url=TEST_DATABASE_URL, jwt_secret="x" * 32))
    try:
        async with db.engine.begin() as connection:
            if create_schema:
                await connection.run_sync(Base.metadata.create_all)
            for statement in statements:
                await connection.execute(text(statement))
    finally:
        await db.dispose()


def sql(statements: list[str], create_schema: bool = False) -> None:
    asyncio.run(_run_sql(statements, create_schema=create_schema))


@pytest.fixture
def client() -> Iterator[TestClient]:
    sql([f"TRUNCATE {TABLES} CASCADE", PLANS], create_schema=True)

    settings = Settings(
        environment="local",
        database_url=TEST_DATABASE_URL,
        jwt_secret="test-secret-long-enough-for-hmac-sha256",
        cookie_secure=False,
        billing_webhook_secret=WEBHOOK_SECRET,
    )

    with TestClient(create_app(settings)) as test_client:
        yield test_client

    sql([f"TRUNCATE {TABLES} CASCADE"])


def register(client: TestClient, email: str) -> dict:  # type: ignore[type-arg]
    return client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Ana Pérez", "password": "Una-clave-larga1"},
        headers=NATIVE,
    ).json()


def auth(token: str) -> dict[str, str]:
    return {**NATIVE, "Authorization": f"Bearer {token}"}


class TestSimulatedCheckout:
    def test_free_plan_not_purchasable(self, client: TestClient) -> None:
        token = register(client, "free@test.com")["access_token"]
        response = client.post(
            "/api/v1/billing/checkout",
            json={"plan_code": "free"},
            headers=auth(token),
        )
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "plan_not_purchasable"

    def test_checkout_confirm_grants_pro(self, client: TestClient) -> None:
        token = register(client, "pro@test.com")["access_token"]
        headers = auth(token)

        before = client.get("/api/v1/billing/me", headers=headers).json()
        assert before["plan"]["code"] == "free"

        session = client.post(
            "/api/v1/billing/checkout",
            json={"plan_code": "pro"},
            headers=headers,
        ).json()
        assert session["provider"] == "simulated"
        assert session["simulated"] is True
        assert session["status"] == "pending"

        confirmed = client.post(
            f"/api/v1/billing/checkout/{session['id']}/confirm",
            headers=headers,
        ).json()
        assert confirmed["simulated"] is True
        assert confirmed["invoice"]["status"] == "paid"
        assert confirmed["entitlements"]["plan"]["code"] == "pro"

        after = client.get("/api/v1/billing/me", headers=headers).json()
        assert after["plan"]["code"] == "pro"

        invoices = client.get("/api/v1/billing/invoices", headers=headers).json()
        assert len(invoices) >= 1
        assert invoices[0]["receipt_number"].startswith("SIM-")

    def test_webhook_idempotency(self, client: TestClient) -> None:
        registered = register(client, "webhook@test.com")
        user_id = str(registered["user"]["id"])
        headers = {"X-Ilia-Webhook-Secret": WEBHOOK_SECRET}
        payload = {
            "idempotency_key": "test-key-once",
            "user_id": user_id,
            "plan_code": "pro",
        }
        first = client.post("/api/v1/billing/webhooks/simulated", json=payload, headers=headers)
        second = client.post("/api/v1/billing/webhooks/simulated", json=payload, headers=headers)
        assert first.status_code == 200
        assert second.status_code == 200
        assert first.json()["status"] == "processed"
        assert second.json()["status"] == "already_processed"

        token = registered["access_token"]
        me = client.get("/api/v1/billing/me", headers=auth(token)).json()
        assert me["plan"]["code"] == "pro"
