"""ORM mapping for plans and subscriptions."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    Uuid,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.schemas import DbSchema


class PlanModel(Base):
    """A plan, as data.

    Quotas and prices are rows, not constants: PRD open question 4 leaves the
    numbers open, and a limit hardcoded in Python needs a deploy to move.
    """

    __tablename__ = "plan"
    __table_args__ = ({"schema": DbSchema.BILLING.value},)

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    code: Mapped[str] = mapped_column(String(40), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, server_default="", default="")

    # NULL means unlimited. 0 means none at all — a different thing, and
    # conflating them is how a paid plan silently stops working.
    monthly_evaluations: Mapped[int | None] = mapped_column(Integer, nullable=True)
    allowed_levels: Mapped[list] = mapped_column(  # type: ignore[type-arg]
        JSON, nullable=False, server_default='["beginner"]', default=list
    )
    can_issue_certificates: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="false", default=False
    )
    can_post_in_forum: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="false", default=False
    )
    # NULL while pricing is undecided. Showing a price nobody agreed to is
    # worse than showing none.
    price_cents: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_default: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="false", default=False
    )


class SubscriptionModel(Base):
    __tablename__ = "subscription"
    __table_args__ = (
        Index(
            "uq_subscription_active_user",
            "user_id",
            unique=True,
            postgresql_where=text("ended_at IS NULL"),
        ),
        {"schema": DbSchema.BILLING.value},
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    # Historical rows are retained; a partial unique index allows one current
    # row while preserving earlier plan periods.
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("identity.app_user.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    plan_code: Mapped[str] = mapped_column(
        String(40), ForeignKey("billing.plan.code", ondelete="RESTRICT"), nullable=False
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    # NULL means it does not expire, which is what the free plan is.
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class CheckoutSessionModel(Base):
    __tablename__ = "checkout_session"
    __table_args__ = ({"schema": DbSchema.BILLING.value},)

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("identity.app_user.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    plan_code: Mapped[str] = mapped_column(
        String(40), ForeignKey("billing.plan.code", ondelete="RESTRICT"), nullable=False
    )
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(
        String(3), nullable=False, server_default="USD", default="USD"
    )
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    provider: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default="simulated", default="simulated"
    )
    client_secret: Mapped[str] = mapped_column(String(255), nullable=False)
    invoice_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("billing.invoice.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class InvoiceModel(Base):
    __tablename__ = "invoice"
    __table_args__ = ({"schema": DbSchema.BILLING.value},)

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("identity.app_user.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    plan_code: Mapped[str] = mapped_column(
        String(40), ForeignKey("billing.plan.code", ondelete="RESTRICT"), nullable=False
    )
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(
        String(3), nullable=False, server_default="USD", default="USD"
    )
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    provider: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default="simulated", default="simulated"
    )
    provider_ref: Mapped[str | None] = mapped_column(String(255), nullable=True, unique=True)
    checkout_session_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("billing.checkout_session.id", ondelete="SET NULL"),
        nullable=True,
    )
    receipt_number: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class WebhookEventModel(Base):
    __tablename__ = "webhook_event"
    __table_args__ = ({"schema": DbSchema.BILLING.value},)

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    provider: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default="simulated", default="simulated"
    )
    event_type: Mapped[str] = mapped_column(String(120), nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    payload: Mapped[dict[str, object]] = mapped_column(JSON, nullable=False)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
