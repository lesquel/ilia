from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID

from app.features.billing.domain.entities import (
    CheckoutSession,
    Invoice,
    Plan,
    PlanCatalog,
    Subscription,
    WebhookEvent,
)
from app.features.catalog.domain.entities import Level


@dataclass(frozen=True)
class PlanPatch:
    price_cents: int | None | object = ...
    monthly_evaluations: int | None | object = ...
    name: str | object = ...
    description: str | object = ...
    can_issue_certificates: bool | object = ...
    can_post_in_forum: bool | object = ...
    allowed_levels: frozenset[Level] | object = ...


class PlanRepository(Protocol):
    async def catalog(self) -> PlanCatalog: ...

    async def by_code(self, code: str) -> Plan | None: ...

    async def update(self, code: str, patch: PlanPatch) -> Plan | None: ...


class SubscriptionRepository(Protocol):
    async def for_user(self, user_id: UUID) -> Subscription | None: ...

    async def upsert(self, subscription: Subscription) -> None: ...


class CheckoutRepository(Protocol):
    async def create_session_with_invoice(
        self, session: CheckoutSession, invoice: Invoice
    ) -> None: ...

    async def get_session(self, session_id: UUID) -> CheckoutSession | None: ...

    async def complete_session_and_invoice(
        self,
        *,
        session_id: UUID,
        invoice_id: UUID,
        completed_at: datetime,
        paid_at: datetime,
        provider_ref: str | None,
    ) -> None: ...

    async def get_invoice(self, invoice_id: UUID) -> Invoice | None: ...

    async def list_invoices_for_user(self, user_id: UUID) -> list[Invoice]: ...


class WebhookEventRepository(Protocol):
    async def by_idempotency_key(self, key: str) -> WebhookEvent | None: ...

    async def record_processed(self, event: WebhookEvent, *, processed_at: datetime) -> None: ...


class EvaluationCounter(Protocol):
    async def count_since(self, *, user_id: UUID, since: datetime) -> int:
        """Evaluations this teacher has spent in the period.

        Counted from the usage ledger rather than tracked in a counter column:
        a counter drifts the first time a write is lost, and the ledger is the
        thing the bill is reconciled against anyway.
        """
        ...
