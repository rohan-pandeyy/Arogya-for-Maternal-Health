"""telegram integration mappings

Revision ID: 20260402_000003
Revises: 20260331_000002
Create Date: 2026-04-02 00:00:03.000000

"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "20260402_000003"
down_revision = "20260331_000002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "telegram_user_mappings",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("telegram_user_id", sa.String(length=255), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_telegram_user_mappings_user_id_users", ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_telegram_user_mappings"),
        sa.UniqueConstraint("telegram_user_id", name="uq_telegram_user_mappings_telegram_user_id"),
    )
    op.create_index("ix_telegram_user_mappings_telegram_user_id", "telegram_user_mappings", ["telegram_user_id"], unique=True)
    op.create_index("ix_telegram_user_mappings_user_id", "telegram_user_mappings", ["user_id"], unique=False)

    op.create_table(
        "telegram_conversation_mappings",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("telegram_chat_id", sa.String(length=255), nullable=False),
        sa.Column("telegram_user_mapping_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("conversation_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["conversation_id"],
            ["conversations.id"],
            name="fk_telegram_conversation_mappings_conversation_id_conversations",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["telegram_user_mapping_id"],
            ["telegram_user_mappings.id"],
            name="fk_tg_conv_map_tg_user_map_id",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_telegram_conversation_mappings"),
        sa.UniqueConstraint("telegram_chat_id", name="uq_telegram_conversation_mappings_telegram_chat_id"),
    )
    op.create_index(
        "ix_telegram_conversation_mappings_telegram_chat_id",
        "telegram_conversation_mappings",
        ["telegram_chat_id"],
        unique=True,
    )
    op.create_index(
        "ix_telegram_conversation_mappings_telegram_user_mapping_id",
        "telegram_conversation_mappings",
        ["telegram_user_mapping_id"],
        unique=False,
    )
    op.create_index(
        "ix_telegram_conversation_mappings_conversation_id",
        "telegram_conversation_mappings",
        ["conversation_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_telegram_conversation_mappings_conversation_id", table_name="telegram_conversation_mappings")
    op.drop_index("ix_telegram_conversation_mappings_telegram_user_mapping_id", table_name="telegram_conversation_mappings")
    op.drop_index("ix_telegram_conversation_mappings_telegram_chat_id", table_name="telegram_conversation_mappings")
    op.drop_table("telegram_conversation_mappings")

    op.drop_index("ix_telegram_user_mappings_user_id", table_name="telegram_user_mappings")
    op.drop_index("ix_telegram_user_mappings_telegram_user_id", table_name="telegram_user_mappings")
    op.drop_table("telegram_user_mappings")
