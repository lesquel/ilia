"""notifications and achievement unlock tables

Revision ID: c1a2b3c4d5e6
Revises: b3c8d4e91f20
Create Date: 2026-12-08 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c1a2b3c4d5e6"
down_revision: str | Sequence[str] | None = "b3c8d4e91f20"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "notification",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("kind", sa.String(length=40), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("body", sa.Text(), nullable=False, server_default=""),
        sa.Column("payload", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["identity.app_user.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        schema="community",
    )
    op.create_index(
        "ix_notification_user_created",
        "notification",
        ["user_id", "created_at"],
        unique=False,
        schema="community",
    )
    op.create_table(
        "achievement_unlock",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("achievement_id", sa.String(length=60), nullable=False),
        sa.Column(
            "unlocked_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["identity.app_user.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "achievement_id", name="uq_achievement_unlock_user"),
        schema="community",
    )


def downgrade() -> None:
    op.drop_table("achievement_unlock", schema="community")
    op.drop_index("ix_notification_user_created", table_name="notification", schema="community")
    op.drop_table("notification", schema="community")
