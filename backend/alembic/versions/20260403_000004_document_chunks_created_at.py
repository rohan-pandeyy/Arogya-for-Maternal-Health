"""add created_at to document_chunks

Revision ID: 20260403_000004
Revises: 20260402_000003
Create Date: 2026-04-03 00:00:04.000000

"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "20260403_000004"
down_revision = "20260402_000003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "document_chunks",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("document_chunks", "created_at")
