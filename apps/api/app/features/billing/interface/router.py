"""Plan and entitlement endpoints (PRD §11)."""

import hmac
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Header, Request
from pydantic import BaseModel

from app.core.config import get_app_settings
from app.features.auth.interface.dependencies import CurrentUser
from app.features.billing.application.use_cases import (
    ConfirmSimulatedCheckout,
    GetInvoice,
    HandleSimulatedWebhook,
    ListInvoices,
    StartCheckout,
)
from app.features.billing.domain.entities import (
    CheckoutSession,
    Entitlements,
    Invoice,
    Plan,
)
from app.features.billing.interface.dependencies import (
    PlansDep,
    get_entitlements_use_case,
)
from app.shared.errors import UnavailableError

router = APIRouter(prefix="/billing", tags=["billing"])


class PlanResponse(BaseModel):
    id: UUID
    code: str
    name: str
    description: str
    monthly_evaluations: int | None
    allowed_levels: list[str]
    can_issue_certificates: bool
    can_post_in_forum: bool
    price_cents: int | None
    is_default: bool

    @classmethod
    def from_entity(cls, plan: Plan) -> "PlanResponse":
        return cls(
            id=plan.id,
            code=plan.code,
            name=plan.name,
            description=plan.description,
            monthly_evaluations=plan.monthly_evaluations,
            allowed_levels=sorted(level.value for level in plan.allowed_levels),
            can_issue_certificates=plan.can_issue_certificates,
            can_post_in_forum=plan.can_post_in_forum,
            price_cents=plan.price_cents,
            is_default=plan.is_default,
        )


class EntitlementsResponse(BaseModel):
    plan: PlanResponse
    evaluations_used: int
    evaluations_remaining: int | None
    can_issue_certificates: bool
    can_post_in_forum: bool
    allowed_levels: list[str]

    @classmethod
    def from_entity(cls, entitlements: Entitlements) -> "EntitlementsResponse":
        return cls(
            plan=PlanResponse.from_entity(entitlements.plan),
            evaluations_used=entitlements.evaluations_used,
            evaluations_remaining=entitlements.evaluations_remaining,
            can_issue_certificates=entitlements.can_issue_certificates,
            can_post_in_forum=entitlements.can_post_in_forum,
            allowed_levels=sorted(level.value for level in entitlements.plan.allowed_levels),
        )


class StartCheckoutRequest(BaseModel):
    plan_code: str


class CheckoutSessionResponse(BaseModel):
    id: UUID
    plan_code: str
    amount_cents: int
    currency: str
    status: str
    provider: str
    client_secret: str
    simulated: bool = True

    @classmethod
    def from_entity(cls, session: CheckoutSession) -> "CheckoutSessionResponse":
        return cls(
            id=session.id,
            plan_code=session.plan_code,
            amount_cents=session.amount_cents,
            currency=session.currency,
            status=session.status.value,
            provider=session.provider,
            client_secret=session.client_secret,
        )


class InvoiceResponse(BaseModel):
    id: UUID
    plan_code: str
    amount_cents: int
    currency: str
    status: str
    provider: str
    receipt_number: str
    checkout_session_id: UUID | None
    created_at: datetime | None
    paid_at: datetime | None
    simulated: bool = True

    @classmethod
    def from_entity(cls, invoice: Invoice) -> "InvoiceResponse":
        return cls(
            id=invoice.id,
            plan_code=invoice.plan_code,
            amount_cents=invoice.amount_cents,
            currency=invoice.currency,
            status=invoice.status.value,
            provider=invoice.provider,
            receipt_number=invoice.receipt_number,
            checkout_session_id=invoice.checkout_session_id,
            created_at=invoice.created_at,
            paid_at=invoice.paid_at,
        )


class ConfirmCheckoutResponse(BaseModel):
    entitlements: EntitlementsResponse
    invoice: InvoiceResponse
    simulated: bool = True


def _billing_container(request: Request) -> dict[str, object]:
    container: dict[str, object] = request.app.state.billing
    if "checkout" not in container:
        raise UnavailableError("Billing checkout requires a configured database")
    return container


@router.get("/plans", response_model=list[PlanResponse])
async def plans(plan_repository: PlansDep) -> list[PlanResponse]:
    """Public: someone deciding whether to sign up needs to see what they get."""
    from app.features.billing.application.use_cases import ListPlans

    catalog = await ListPlans(plans=plan_repository).execute()
    return [PlanResponse.from_entity(plan) for plan in catalog.plans]


@router.get("/me", response_model=EntitlementsResponse)
async def my_entitlements(request: Request, user: CurrentUser) -> EntitlementsResponse:
    """My plan and what is left of my quota this month."""
    use_case = get_entitlements_use_case(request)

    if use_case is None:
        raise UnavailableError("Plans require a configured database")

    return EntitlementsResponse.from_entity(await use_case.execute(user=user))


@router.post("/checkout", response_model=CheckoutSessionResponse)
async def start_checkout(
    request: Request,
    user: CurrentUser,
    body: StartCheckoutRequest,
) -> CheckoutSessionResponse:
    container = _billing_container(request)
    session = await StartCheckout(
        plans=container["plans"],  # type: ignore[arg-type]
        subscriptions=container["subscriptions"],  # type: ignore[arg-type]
        checkout=container["checkout"],  # type: ignore[arg-type]
        clock=request.app.state.auth["clock"],
    ).execute(user=user, plan_code=body.plan_code)
    return CheckoutSessionResponse.from_entity(session)


@router.post("/checkout/{session_id}/confirm", response_model=ConfirmCheckoutResponse)
async def confirm_checkout(
    request: Request,
    user: CurrentUser,
    session_id: UUID,
) -> ConfirmCheckoutResponse:
    container = _billing_container(request)
    entitlements_uc = get_entitlements_use_case(request)
    if entitlements_uc is None:
        raise UnavailableError("Plans require a configured database")

    entitlements, invoice = await ConfirmSimulatedCheckout(
        plans=container["plans"],  # type: ignore[arg-type]
        subscriptions=container["subscriptions"],  # type: ignore[arg-type]
        checkout=container["checkout"],  # type: ignore[arg-type]
        webhooks=container["webhooks"],  # type: ignore[arg-type]
        entitlements=entitlements_uc,
        clock=request.app.state.auth["clock"],
    ).execute(user=user, session_id=session_id)

    return ConfirmCheckoutResponse(
        entitlements=EntitlementsResponse.from_entity(entitlements),
        invoice=InvoiceResponse.from_entity(invoice),
    )


@router.get("/invoices", response_model=list[InvoiceResponse])
async def list_invoices(request: Request, user: CurrentUser) -> list[InvoiceResponse]:
    container = _billing_container(request)
    invoices = await ListInvoices(checkout=container["checkout"]).execute(user=user)  # type: ignore[arg-type]
    return [InvoiceResponse.from_entity(item) for item in invoices]


@router.get("/invoices/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice(
    request: Request,
    user: CurrentUser,
    invoice_id: UUID,
) -> InvoiceResponse:
    container = _billing_container(request)
    invoice = await GetInvoice(checkout=container["checkout"]).execute(  # type: ignore[arg-type]
        user=user,
        invoice_id=invoice_id,
    )
    return InvoiceResponse.from_entity(invoice)


class SimulatedWebhookPayload(BaseModel):
    idempotency_key: str
    user_id: str
    plan_code: str
    checkout_session_id: str | None = None
    event_type: str | None = None


@router.post("/webhooks/simulated")
async def simulated_webhook(
    request: Request,
    body: SimulatedWebhookPayload,
    x_ilia_webhook_secret: str | None = Header(default=None, alias="X-Ilia-Webhook-Secret"),
) -> dict[str, object]:
    settings = get_app_settings(request)
    if not settings.billing_webhook_secret:
        raise UnavailableError("Simulated billing webhooks are disabled")
    if not hmac.compare_digest(
        (x_ilia_webhook_secret or "").encode(), settings.billing_webhook_secret.encode()
    ):
        from app.shared.errors import AuthenticationError

        raise AuthenticationError("Invalid webhook secret")

    container = _billing_container(request)
    return await HandleSimulatedWebhook(
        plans=container["plans"],  # type: ignore[arg-type]
        subscriptions=container["subscriptions"],  # type: ignore[arg-type]
        checkout=container["checkout"],  # type: ignore[arg-type]
        webhooks=container["webhooks"],  # type: ignore[arg-type]
        clock=request.app.state.auth["clock"],
    ).execute(payload=body.model_dump(exclude_none=True))
