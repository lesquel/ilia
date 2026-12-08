"""Admin plan updates and LLM spend alerts (in-memory config)."""

import asyncio
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import URL

from app.core.config import Settings
from app.core.database import Base, Database
from app.features.admin.domain.entities import AuditAction
from app.features.admin.infrastructure import models as admin_models  # noqa: F401
from app.features.auth.domain.entities import Role
from app.features.auth.infrastructure import models as auth_models  # noqa: F401
from app.features.billing.infrastructure import models as billing_models  # noqa: F401
from app.features.billing.infrastructure.models import PlanModel
from app.features.notifications.infrastructure import models as notification_models  # noqa: F401
from app.features.evaluation.infrastructure import models as evaluation_models  # noqa: F401
from app.main import create_app
from sqlalchemy import select
from uuid import uuid4

NATIVE = {"X-Client-Platform": "native"}


@pytest.fixture
def client(tmp_path, settings: Settings) -> TestClient:  # type: ignore[no-untyped-def]
    database_url = URL.create(
        "sqlite+aiosqlite", database=str(tmp_path / "admin-plans.sqlite3")
    ).render_as_string(hide_password=False)
    db_settings = Settings(
        environment="local",
        database_url=database_url,
        jwt_secret=settings.jwt_secret,
        cookie_secure=False,
        llm_input_price_per_million=1.0,
        llm_output_price_per_million=1.0,
        llm_spend_alert_usd=0.01,
    )

    async def seed() -> None:
        database = Database(db_settings)
        async with database.engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        async with database.session() as session:
            session.add(
                PlanModel(
                    id=uuid4(),
                    code="free",
                    name="Gratis",
                    description="Piloto",
                    monthly_evaluations=3,
                    allowed_levels=["beginner"],
                    can_issue_certificates=False,
                    can_post_in_forum=True,
                    price_cents=None,
                    is_default=True,
                )
            )
            session.add(
                PlanModel(
                    id=uuid4(),
                    code="pro",
                    name="Pro",
                    description="Pago",
                    monthly_evaluations=None,
                    allowed_levels=["beginner", "intermediate", "advanced"],
                    can_issue_certificates=True,
                    can_post_in_forum=True,
                    price_cents=990,
                    is_default=False,
                )
            )
        await database.dispose()

    asyncio.run(seed())
    return TestClient(create_app(db_settings))


def register(client: TestClient, email: str) -> str:
    return client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Admin", "password": "Una-clave-larga1!"},
        headers=NATIVE,
    ).json()["access_token"]


def auth(token: str) -> dict[str, str]:
    return {**NATIVE, "Authorization": f"Bearer {token}"}


def promote_admin(email: str, client: TestClient) -> None:
    async def _run() -> None:
        from sqlalchemy import update

        from app.features.auth.infrastructure.models import UserModel

        database: Database = client.app.state.database  # type: ignore[attr-defined]
        async with database.session() as session:
            await session.execute(
                update(UserModel).where(UserModel.email == email).values(role=Role.ADMIN.value)
            )

    asyncio.run(_run())


class TestAdminPlansAndAlerts:
    def test_admin_can_patch_plan_and_it_is_audited(self, client: TestClient) -> None:
        token = register(client, "admin@ilia.app")
        promote_admin("admin@ilia.app", client)

        response = client.patch(
            "/api/v1/admin/plans/pro",
            json={"price_cents": 1290, "monthly_evaluations": 50},
            headers=auth(token),
        )
        assert response.status_code == 200
        assert response.json()["price_cents"] == 1290

        audit = client.get("/api/v1/admin/audit", headers=auth(token)).json()
        assert any(item["action"] == AuditAction.PLAN_UPDATED.value for item in audit["items"])

    def test_llm_spend_alert_reports_threshold(self, client: TestClient) -> None:
        token = register(client, "alert@ilia.app")
        promote_admin("alert@ilia.app", client)

        async def insert_usage() -> None:
            from app.features.auth.infrastructure.models import UserModel
            from app.features.evaluation.infrastructure.models import LlmUsageModel

            database: Database = client.app.state.database  # type: ignore[attr-defined]
            async with database.session() as session:
                user_id = (
                    await session.execute(
                        select(UserModel.id).where(UserModel.email == "alert@ilia.app")
                    )
                ).scalar_one()
                session.add(
                    LlmUsageModel(
                        id=uuid4(),
                        user_id=user_id,
                        submission_id=None,
                        provider="stub",
                        model="stub",
                        input_tokens=20_000,
                        output_tokens=0,
                        occurred_at=datetime.now(UTC),
                    )
                )

        asyncio.run(insert_usage())

        body = client.get("/api/v1/admin/alerts/llm-spend?days=30", headers=auth(token)).json()
        assert body["prices_configured"] is True
        assert body["threshold"] == pytest.approx(0.01)
        assert body["triggered"] is True