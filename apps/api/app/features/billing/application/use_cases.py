"""Billing use cases and the entitlement gates other features consume."""

import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.features.auth.domain.entities import Role, User
from app.features.auth.domain.ports import Clock
from app.features.billing.domain.entities import (
    CheckoutSession,
    CheckoutSessionStatus,
    Entitlements,
    Invoice,
    Plan,
    PlanCatalog,
    Subscription,
    WebhookEvent,
    period_start,
)
from app.features.billing.domain.errors import (
    AlreadyOnPlanError,
    CheckoutAlreadyCompletedError,
    CheckoutNotFoundError,
    InvoiceNotFoundError,
    PlanDoesNotAllowCertificatesError,
    PlanDoesNotAllowLevelError,
    PlanDoesNotAllowPostingError,
    PlanNotPurchasableError,
)
from app.features.billing.domain.ports import (
    CheckoutRepository,
    EvaluationCounter,
    PlanRepository,
    SubscriptionRepository,
    WebhookEventRepository,
)
from app.features.catalog.domain.entities import Level
from app.shared.errors import PermissionDeniedError, ValidationError


class UnlimitedPlan:
    """The plan an instructor or admin effectively has.

    Staff are not customers of the platform they run. Billing an instructor for
    evaluating their own activity would be absurd, and it would also make every
    course impossible to test before publishing.
    """

    @staticmethod
    def build() -> Plan:
        from uuid import UUID as _UUID

        return Plan(
            id=_UUID("00000000-0000-0000-0000-000000000000"),
            code="staff",
            name="Equipo",
            description="Sin límites: instructores y administradores no son clientes.",
            monthly_evaluations=None,
            allowed_levels=frozenset(Level),
            can_issue_certificates=True,
            can_post_in_forum=True,
        )


class GetEntitlements:
    """What this teacher can do right now.

    Every gate in the product goes through here, so the answer is computed in
    one place rather than re-derived — slightly differently — at four call sites.
    """

    def __init__(
        self,
        *,
        plans: PlanRepository,
        subscriptions: SubscriptionRepository,
        counter: EvaluationCounter,
        clock: Clock,
    ) -> None:
        self._plans = plans
        self._subscriptions = subscriptions
        self._counter = counter
        self._clock = clock

    async def execute(self, *, user: User) -> Entitlements:
        now = self._clock.now()

        if user.has_at_least(Role.INSTRUCTOR):
            return Entitlements(plan=UnlimitedPlan.build(), evaluations_used=0)

        plan = await self._resolve_plan(user.id, now)
        used = await self._counter.count_since(user_id=user.id, since=period_start(now))

        return Entitlements(plan=plan, evaluations_used=used)

    async def _resolve_plan(self, user_id: UUID, now) -> Plan:  # type: ignore[no-untyped-def]
        catalog = await self._plans.catalog()
        default = catalog.default

        subscription = await self._subscriptions.for_user(user_id)

        # An expired subscription falls back to the default plan rather than
        # locking the teacher out. Losing access to work you already did because
        # a payment lapsed is how a platform loses someone permanently.
        if subscription is not None and subscription.is_active(now):
            plan = catalog.by_code(subscription.plan_code)
            if plan is not None:
                return plan

        if default is None:
            # No plans configured at all: fall back to unlimited rather than
            # blocking everyone. A misconfiguration should degrade into a
            # generous platform, not a broken one.
            return UnlimitedPlan.build()

        return default


class ListPlans:
    def __init__(self, *, plans: PlanRepository) -> None:
        self._plans = plans

    async def execute(self) -> PlanCatalog:
        return await self._plans.catalog()


class PlanQuotaPolicy:
    """The real `QuotaPolicy` the evaluation feature runs on (PRD §11).

    Consumption is not tracked here: it is counted from the usage ledger, which
    the evaluation feature already writes for every run. Two places recording
    the same fact is two places to disagree.
    """

    def __init__(self, *, entitlements: GetEntitlements, users) -> None:  # type: ignore[no-untyped-def]
        self._entitlements = entitlements
        self._users = users

    async def remaining(self, user_id: UUID) -> int | None:
        user = await self._users.get_by_id(user_id)
        if user is None:
            return 0

        return (await self._entitlements.execute(user=user)).evaluations_remaining

    async def consume(self, user_id: UUID) -> None:
        # Nothing to do: the evaluation records its own token usage, and that
        # ledger is what the quota counts.
        return None


def require_level(entitlements: Entitlements, level: Level) -> None:
    if not entitlements.can_enrol_in(level):
        raise PlanDoesNotAllowLevelError(level.value)


def require_certificates(entitlements: Entitlements) -> None:
    if not entitlements.can_issue_certificates:
        raise PlanDoesNotAllowCertificatesError()


def require_posting(entitlements: Entitlements) -> None:
    if not entitlements.can_post_in_forum:
        raise PlanDoesNotAllowPostingError()


def _plan_is_purchasable(plan: Plan | None) -> bool:
    return plan is not None and plan.price_cents is not None and plan.price_cents > 0


def _receipt_number(at: datetime) -> str:
    moment = at.astimezone(UTC)
    return f"SIM-{moment.strftime('%Y%m%d')}-{secrets.token_hex(3).upper()}"


class StartCheckout:
    """Begin a simulated checkout for a paid plan (Stripe stand-in)."""

    def __init__(
        self,
        *,
        plans: PlanRepository,
        subscriptions: SubscriptionRepository,
        checkout: CheckoutRepository,
        clock: Clock,
    ) -> None:
        self._plans = plans
        self._subscriptions = subscriptions
        self._checkout = checkout
        self._clock = clock

    async def execute(self, *, user: User, plan_code: str) -> CheckoutSession:
        if user.has_at_least(Role.INSTRUCTOR):
            raise PermissionDeniedError("Staff accounts cannot purchase plans")

        plan = await self._plans.by_code(plan_code)
        if not _plan_is_purchasable(plan):
            raise PlanNotPurchasableError(plan_code)

        assert plan is not None
        now = self._clock.now()
        subscription = await self._subscriptions.for_user(user.id)
        if (
            subscription is not None
            and subscription.is_active(now)
            and subscription.plan_code == plan_code
        ):
            raise AlreadyOnPlanError(plan_code)

        client_secret = secrets.token_urlsafe(32)
        session = CheckoutSession.create(
            user_id=user.id,
            plan_code=plan.code,
            amount_cents=plan.price_cents or 0,
            client_secret=client_secret,
        )
        invoice = Invoice.create_open(
            user_id=user.id,
            plan_code=plan.code,
            amount_cents=plan.price_cents or 0,
            receipt_number=_receipt_number(now),
            checkout_session_id=session.id,
        )
        session.invoice_id = invoice.id
        await self._checkout.create_session_with_invoice(session, invoice)
        return session


class ConfirmSimulatedCheckout:
    """Simulated payment confirmation — swaps later for a Stripe return URL."""

    def __init__(
        self,
        *,
        plans: PlanRepository,
        subscriptions: SubscriptionRepository,
        checkout: CheckoutRepository,
        webhooks: WebhookEventRepository,
        entitlements: "GetEntitlements",
        clock: Clock,
    ) -> None:
        self._plans = plans
        self._subscriptions = subscriptions
        self._checkout = checkout
        self._webhooks = webhooks
        self._entitlements = entitlements
        self._clock = clock

    async def execute(self, *, user: User, session_id: UUID) -> tuple[Entitlements, Invoice]:
        session = await self._checkout.get_session(session_id)
        if session is None or session.user_id != user.id:
            raise CheckoutNotFoundError()
        if session.status == CheckoutSessionStatus.COMPLETED:
            raise CheckoutAlreadyCompletedError()
        if session.status != CheckoutSessionStatus.PENDING:
            raise CheckoutNotFoundError()
        if session.invoice_id is None:
            raise CheckoutNotFoundError()

        now = self._clock.now()
        provider_ref = f"simulated:{session.id}"
        await self._checkout.complete_session_and_invoice(
            session_id=session.id,
            invoice_id=session.invoice_id,
            completed_at=now,
            paid_at=now,
            provider_ref=provider_ref,
        )
        await _activate_subscription(
            subscriptions=self._subscriptions,
            user_id=user.id,
            plan_code=session.plan_code,
            now=now,
        )
        payload: dict[str, object] = {
            "source": "confirm_simulated",
            "session_id": str(session.id),
            "user_id": str(user.id),
            "plan_code": session.plan_code,
        }
        event = WebhookEvent.create(
            event_type="checkout.session.completed",
            idempotency_key=f"confirm:{session.id}",
            payload=payload,
        )
        await self._webhooks.record_processed(event, processed_at=now)

        invoice = await self._checkout.get_invoice(session.invoice_id)
        if invoice is None:
            raise CheckoutNotFoundError()

        entitlements = await self._entitlements.execute(user=user)
        return entitlements, invoice


class HandleSimulatedWebhook:
    """Idempotent simulated provider webhook (audit + subscription activation)."""

    def __init__(
        self,
        *,
        plans: PlanRepository,
        subscriptions: SubscriptionRepository,
        checkout: CheckoutRepository,
        webhooks: WebhookEventRepository,
        clock: Clock,
    ) -> None:
        self._plans = plans
        self._subscriptions = subscriptions
        self._checkout = checkout
        self._webhooks = webhooks
        self._clock = clock

    async def execute(self, *, payload: dict[str, object]) -> dict[str, object]:
        idempotency_key = payload.get("idempotency_key")
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValidationError("idempotency_key is required")

        existing = await self._webhooks.by_idempotency_key(idempotency_key)
        if existing is not None:
            return {"status": "already_processed", "simulated": True}

        user_raw = payload.get("user_id")
        plan_code = payload.get("plan_code")
        if not isinstance(user_raw, str) or not isinstance(plan_code, str):
            raise ValidationError("user_id and plan_code are required")

        try:
            user_id = UUID(user_raw)
        except ValueError as exc:
            raise ValidationError("user_id must be a UUID") from exc

        plan = await self._plans.by_code(plan_code)
        if not _plan_is_purchasable(plan):
            raise PlanNotPurchasableError(plan_code)

        now = self._clock.now()
        await _activate_subscription(
            subscriptions=self._subscriptions,
            user_id=user_id,
            plan_code=plan_code,
            now=now,
        )

        session_raw = payload.get("checkout_session_id")
        if isinstance(session_raw, str):
            try:
                session_id = UUID(session_raw)
                session = await self._checkout.get_session(session_id)
                if session is not None and session.invoice_id is not None:
                    await self._checkout.complete_session_and_invoice(
                        session_id=session_id,
                        invoice_id=session.invoice_id,
                        completed_at=now,
                        paid_at=now,
                        provider_ref=f"simulated-webhook:{idempotency_key}",
                    )
            except ValueError:
                pass

        event = WebhookEvent.create(
            event_type=str(payload.get("event_type") or "billing.subscription.activated"),
            idempotency_key=idempotency_key,
            payload=payload,
        )
        await self._webhooks.record_processed(event, processed_at=now)
        return {"status": "processed", "simulated": True}


class ListInvoices:
    def __init__(self, *, checkout: CheckoutRepository) -> None:
        self._checkout = checkout

    async def execute(self, *, user: User) -> list[Invoice]:
        return await self._checkout.list_invoices_for_user(user.id)


class GetInvoice:
    def __init__(self, *, checkout: CheckoutRepository) -> None:
        self._checkout = checkout

    async def execute(self, *, user: User, invoice_id: UUID) -> Invoice:
        invoice = await self._checkout.get_invoice(invoice_id)
        if invoice is None or invoice.user_id != user.id:
            raise InvoiceNotFoundError()
        return invoice


async def _activate_subscription(
    *,
    subscriptions: SubscriptionRepository,
    user_id: UUID,
    plan_code: str,
    now: datetime,
) -> None:
    # Simulated pro renews monthly; swap for Stripe period end later.
    expires_at = now + timedelta(days=30)
    subscription = Subscription.create(
        user_id=user_id,
        plan_code=plan_code,
        started_at=now,
        expires_at=expires_at,
    )
    await subscriptions.upsert(subscription)
