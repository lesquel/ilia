"""PostgreSQL implementations of the billing ports."""

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import func, select

from app.core.database import Database
from app.features.billing.domain.entities import (
    CheckoutSession,
    CheckoutSessionStatus,
    Invoice,
    InvoiceStatus,
    Plan,
    PlanCatalog,
    Subscription,
    WebhookEvent,
)
from app.features.billing.domain.ports import PlanPatch
from app.features.catalog.domain.entities import Level
from app.features.evaluation.infrastructure.models import LlmUsageModel, SubmissionModel

from .models import (
    CheckoutSessionModel,
    InvoiceModel,
    PlanModel,
    SubscriptionModel,
    WebhookEventModel,
)


def _to_plan(row: PlanModel) -> Plan:
    # An unrecognized level in the JSON is dropped rather than fatal: a plan
    # written by a newer version must not break an older worker.
    levels = frozenset(Level(value) for value in (row.allowed_levels or []) if value in set(Level))

    return Plan(
        id=row.id,
        code=row.code,
        name=row.name,
        description=row.description,
        monthly_evaluations=row.monthly_evaluations,
        allowed_levels=levels,
        can_issue_certificates=row.can_issue_certificates,
        can_post_in_forum=row.can_post_in_forum,
        price_cents=row.price_cents,
        is_default=row.is_default,
    )


class SqlAlchemyPlanRepository:
    def __init__(self, database: Database) -> None:
        self._db = database

    async def catalog(self) -> PlanCatalog:
        async with self._db.session() as session:
            rows = (
                (await session.execute(select(PlanModel).order_by(PlanModel.price_cents)))
                .scalars()
                .all()
            )

        return PlanCatalog(plans=[_to_plan(row) for row in rows])

    async def by_code(self, code: str) -> Plan | None:
        async with self._db.session() as session:
            result = await session.execute(select(PlanModel).where(PlanModel.code == code))
            row = result.scalar_one_or_none()

        return _to_plan(row) if row else None

    async def update(self, code: str, patch: PlanPatch) -> Plan | None:
        async with self._db.session() as session:
            result = await session.execute(select(PlanModel).where(PlanModel.code == code))
            row = result.scalar_one_or_none()
            if row is None:
                return None

            if patch.price_cents is not ...:
                row.price_cents = patch.price_cents  # type: ignore[assignment]
            if patch.monthly_evaluations is not ...:
                row.monthly_evaluations = patch.monthly_evaluations  # type: ignore[assignment]
            if patch.name is not ...:
                row.name = patch.name  # type: ignore[assignment]
            if patch.description is not ...:
                row.description = patch.description  # type: ignore[assignment]
            if patch.can_issue_certificates is not ...:
                row.can_issue_certificates = patch.can_issue_certificates  # type: ignore[assignment]
            if patch.can_post_in_forum is not ...:
                row.can_post_in_forum = patch.can_post_in_forum  # type: ignore[assignment]
            if patch.allowed_levels is not ...:
                row.allowed_levels = sorted(level.value for level in patch.allowed_levels)  # type: ignore[union-attr]

        return await self.by_code(code)


class SqlAlchemySubscriptionRepository:
    def __init__(self, database: Database) -> None:
        self._db = database

    async def for_user(self, user_id: UUID) -> Subscription | None:
        async with self._db.session() as session:
            result = await session.execute(
                select(SubscriptionModel)
                .where(SubscriptionModel.user_id == user_id, SubscriptionModel.ended_at.is_(None))
                .order_by(SubscriptionModel.started_at.desc())
                .limit(1)
            )
            row = result.scalar_one_or_none()

        if row is None:
            return None

        return Subscription(
            id=row.id,
            user_id=row.user_id,
            plan_code=row.plan_code,
            started_at=row.started_at,
            expires_at=row.expires_at,
            ended_at=row.ended_at,
        )

    async def upsert(self, subscription: Subscription) -> None:
        async with self._db.session() as session:
            # Lock the account so concurrent plan changes cannot create two
            # current subscriptions and each transition keeps its own history.
            from app.features.auth.infrastructure.models import UserModel

            await session.execute(
                select(UserModel.id).where(UserModel.id == subscription.user_id).with_for_update()
            )
            current = await session.execute(
                select(SubscriptionModel)
                .where(
                    SubscriptionModel.user_id == subscription.user_id,
                    SubscriptionModel.ended_at.is_(None),
                )
                .with_for_update()
            )
            prior = current.scalar_one_or_none()
            started_at = subscription.started_at or datetime.now(UTC)
            if prior is not None:
                if started_at <= prior.started_at:
                    started_at = datetime.now(UTC)
                    if started_at <= prior.started_at:
                        from datetime import timedelta

                        started_at = prior.started_at + timedelta(microseconds=1)
                prior.ended_at = started_at
            session.add(
                SubscriptionModel(
                    id=subscription.id,
                    user_id=subscription.user_id,
                    plan_code=subscription.plan_code,
                    started_at=started_at,
                    expires_at=subscription.expires_at,
                    ended_at=None,
                )
            )


class SqlEvaluationCounter:
    """Counts evaluations already spent **and** already committed.

    The usage ledger is what the bill is reconciled against, so it is the base.
    But a row only appears once the evaluation finishes, and an evaluation takes
    seconds against a real provider — so counting the ledger alone lets two
    submissions sent at the same moment both pass a quota of one, and the
    platform pays for both. Measured, not theorised: quota 1, two submissions
    fired together, two rows billed.

    An in-flight submission is a commitment: it will produce exactly one usage
    row. Counting it now is what makes the limit a limit.
    """

    def __init__(self, database: Database) -> None:
        self._db = database

    async def count_since(self, *, user_id: UUID, since: datetime) -> int:
        async with self._db.session() as session:
            spent = await session.execute(
                select(func.count(LlmUsageModel.id)).where(
                    LlmUsageModel.user_id == user_id,
                    LlmUsageModel.occurred_at >= since,
                )
            )

            # Submissions still being evaluated, which have not written their
            # usage row yet. `failed` is excluded: those never produced usage,
            # and charging for our own outage is what the attempt count already
            # refuses to do.
            committed = await session.execute(
                select(func.count(SubmissionModel.id)).where(
                    SubmissionModel.user_id == user_id,
                    SubmissionModel.created_at >= since,
                    SubmissionModel.status.in_(["pending", "running"]),
                )
            )

            return int(spent.scalar_one()) + int(committed.scalar_one())


def _to_checkout_session(row: CheckoutSessionModel) -> CheckoutSession:
    return CheckoutSession(
        id=row.id,
        user_id=row.user_id,
        plan_code=row.plan_code,
        amount_cents=row.amount_cents,
        currency=row.currency,
        status=CheckoutSessionStatus(row.status),
        provider=row.provider,
        client_secret=row.client_secret,
        invoice_id=row.invoice_id,
        created_at=row.created_at,
        completed_at=row.completed_at,
    )


def _to_invoice(row: InvoiceModel) -> Invoice:
    return Invoice(
        id=row.id,
        user_id=row.user_id,
        plan_code=row.plan_code,
        amount_cents=row.amount_cents,
        currency=row.currency,
        status=InvoiceStatus(row.status),
        provider=row.provider,
        receipt_number=row.receipt_number,
        checkout_session_id=row.checkout_session_id,
        provider_ref=row.provider_ref,
        created_at=row.created_at,
        paid_at=row.paid_at,
    )


def _to_webhook_event(row: WebhookEventModel) -> WebhookEvent:
    return WebhookEvent(
        id=row.id,
        provider=row.provider,
        event_type=row.event_type,
        idempotency_key=row.idempotency_key,
        payload=row.payload,
        processed_at=row.processed_at,
        created_at=row.created_at,
    )


class SqlAlchemyCheckoutRepository:
    def __init__(self, database: Database) -> None:
        self._db = database

    async def create_session_with_invoice(
        self, session: CheckoutSession, invoice: Invoice
    ) -> None:
        async with self._db.session() as db_session:
            checkout_row = CheckoutSessionModel(
                id=session.id,
                user_id=session.user_id,
                plan_code=session.plan_code,
                amount_cents=session.amount_cents,
                currency=session.currency,
                status=session.status.value,
                provider=session.provider,
                client_secret=session.client_secret,
            )
            db_session.add(checkout_row)
            await db_session.flush()
            db_session.add(
                InvoiceModel(
                    id=invoice.id,
                    user_id=invoice.user_id,
                    plan_code=invoice.plan_code,
                    amount_cents=invoice.amount_cents,
                    currency=invoice.currency,
                    status=invoice.status.value,
                    provider=invoice.provider,
                    receipt_number=invoice.receipt_number,
                    checkout_session_id=session.id,
                )
            )
            await db_session.flush()
            checkout_row.invoice_id = invoice.id

    async def get_session(self, session_id: UUID) -> CheckoutSession | None:
        async with self._db.session() as db_session:
            row = await db_session.get(CheckoutSessionModel, session_id)
        return _to_checkout_session(row) if row else None

    async def complete_session_and_invoice(
        self,
        *,
        session_id: UUID,
        invoice_id: UUID,
        completed_at: datetime,
        paid_at: datetime,
        provider_ref: str | None,
    ) -> None:
        async with self._db.session() as db_session:
            checkout_row = await db_session.get(CheckoutSessionModel, session_id)
            invoice_row = await db_session.get(InvoiceModel, invoice_id)
            if checkout_row is None or invoice_row is None:
                return
            checkout_row.status = CheckoutSessionStatus.COMPLETED.value
            checkout_row.completed_at = completed_at
            invoice_row.status = InvoiceStatus.PAID.value
            invoice_row.paid_at = paid_at
            if provider_ref is not None:
                invoice_row.provider_ref = provider_ref

    async def get_invoice(self, invoice_id: UUID) -> Invoice | None:
        async with self._db.session() as db_session:
            row = await db_session.get(InvoiceModel, invoice_id)
        return _to_invoice(row) if row else None

    async def list_invoices_for_user(self, user_id: UUID) -> list[Invoice]:
        async with self._db.session() as db_session:
            result = await db_session.execute(
                select(InvoiceModel)
                .where(InvoiceModel.user_id == user_id)
                .order_by(InvoiceModel.created_at.desc())
            )
            rows = result.scalars().all()
        return [_to_invoice(row) for row in rows]


class SqlAlchemyWebhookEventRepository:
    def __init__(self, database: Database) -> None:
        self._db = database

    async def by_idempotency_key(self, key: str) -> WebhookEvent | None:
        async with self._db.session() as db_session:
            result = await db_session.execute(
                select(WebhookEventModel).where(WebhookEventModel.idempotency_key == key)
            )
            row = result.scalar_one_or_none()
        return _to_webhook_event(row) if row else None

    async def record_processed(self, event: WebhookEvent, *, processed_at: datetime) -> None:
        async with self._db.session() as db_session:
            db_session.add(
                WebhookEventModel(
                    id=event.id,
                    provider=event.provider,
                    event_type=event.event_type,
                    idempotency_key=event.idempotency_key,
                    payload=event.payload,
                    processed_at=processed_at,
                )
            )
