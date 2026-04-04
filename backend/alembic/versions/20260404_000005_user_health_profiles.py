"""add user health profiles table

Revision ID: 20260404_000005
Revises: 20260403_000004
Create Date: 2026-04-04 00:00:05.000000

"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "20260404_000005"
down_revision = "20260403_000004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "user_health_profiles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("pregnancy_stage", sa.Text(), nullable=True),
        sa.Column("weeks_pregnant", sa.Integer(), nullable=True),
        sa.Column("symptoms", postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column("medical_flags", postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column("preferences", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_user_health_profiles_user_id_users", ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_user_health_profiles"),
        sa.UniqueConstraint("user_id", name="uq_user_health_profiles_user_id"),
    )
    op.create_index("ix_user_health_profiles_user_id", "user_health_profiles", ["user_id"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_user_health_profiles_user_id", table_name="user_health_profiles")
    op.drop_table("user_health_profiles")
