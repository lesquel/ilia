"""simulated checkout tables

Revision ID: b3c8d4e91f20
Revises: 9021ee13c234
Create Date: 2026-12-08 00:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "b3c8d4e91f20"
down_revision: str | Sequence[str] | None = "9021ee13c234"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "checkout_session",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("plan_code", sa.String(length=40), nullable=False),
        sa.Column("amount_cents", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(length=3), server_default="USD", nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("provider", sa.String(length=32), server_default="simulated", nullable=False),
        sa.Column("client_secret", sa.String(length=255), nullable=False),
        sa.Column("invoice_id", sa.Uuid(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["plan_code"], ["billing.plan.code"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["identity.app_user.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        schema="billing",
    )
    op.create_index(
        op.f("ix_billing_checkout_session_user_id"),
        "checkout_session",
        ["user_id"],
        unique=False,
        schema="billing",
    )

    op.create_table(
        "invoice",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("plan_code", sa.String(length=40), nullable=False),
        sa.Column("amount_cents", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(length=3), server_default="USD", nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("provider", sa.String(length=32), server_default="simulated", nullable=False),
        sa.Column("provider_ref", sa.String(length=255), nullable=True),
        sa.Column("checkout_session_id", sa.Uuid(), nullable=True),
        sa.Column("receipt_number", sa.String(length=64), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["checkout_session_id"], ["billing.checkout_session.id"], ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(["plan_code"], ["billing.plan.code"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["identity.app_user.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("provider_ref"),
        sa.UniqueConstraint("receipt_number"),
        schema="billing",
    )
    op.create_index(
        op.f("ix_billing_invoice_user_id"),
        "invoice",
        ["user_id"],
        unique=False,
        schema="billing",
    )

    op.create_foreign_key(
        "fk_checkout_session_invoice_id",
        "checkout_session",
        "invoice",
        ["invoice_id"],
        ["id"],
        source_schema="billing",
        referent_schema="billing",
        ondelete="SET NULL",
    )

    op.create_table(
        "webhook_event",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("provider", sa.String(length=32), server_default="simulated", nullable=False),
        sa.Column("event_type", sa.String(length=120), nullable=False),
        sa.Column("idempotency_key", sa.String(length=255), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
        schema="billing",
    )

    op.execute(
        sa.text(
            "UPDATE billing.plan SET price_cents = 1999 "
            "WHERE code = 'pro' AND price_cents IS NULL"
        )
    )


def downgrade() -> None:
    op.drop_table("webhook_event", schema="billing")
    op.drop_constraint(
        "fk_checkout_session_invoice_id", "checkout_session", schema="billing", type_="foreignkey"
    )
    op.drop_index(op.f("ix_billing_invoice_user_id"), table_name="invoice", schema="billing")
    op.drop_table("invoice", schema="billing")
    op.drop_index(
        op.f("ix_billing_checkout_session_user_id"),
        table_name="checkout_session",
        schema="billing",
    )
    op.drop_table("checkout_session", schema="billing")