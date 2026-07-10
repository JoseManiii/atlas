"""vendor master record

Revision ID: 202607040010
Revises: 202607040009
Create Date: 2026-07-04
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202607040010"
down_revision: str | None = "202607040009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("vendors", sa.Column("tax_id", sa.String(length=120), nullable=True))
    op.add_column("vendors", sa.Column("currency", sa.String(length=3), nullable=True))
    op.add_column("vendors", sa.Column("preferred_warehouse", sa.String(length=160), nullable=True))
    op.add_column("vendors", sa.Column("street", sa.String(length=255), nullable=True))
    op.add_column("vendors", sa.Column("city", sa.String(length=120), nullable=True))
    op.add_column("vendors", sa.Column("state", sa.String(length=120), nullable=True))
    op.add_column("vendors", sa.Column("country", sa.String(length=2), nullable=True))
    op.add_column("vendors", sa.Column("postal_code", sa.String(length=40), nullable=True))
    op.add_column("vendors", sa.Column("website", sa.String(length=255), nullable=True))
    op.add_column("vendors", sa.Column("industry", sa.String(length=160), nullable=True))
    op.execute("UPDATE vendors SET currency = 'USD' WHERE currency IS NULL")


def downgrade() -> None:
    op.drop_column("vendors", "industry")
    op.drop_column("vendors", "website")
    op.drop_column("vendors", "postal_code")
    op.drop_column("vendors", "country")
    op.drop_column("vendors", "state")
    op.drop_column("vendors", "city")
    op.drop_column("vendors", "street")
    op.drop_column("vendors", "preferred_warehouse")
    op.drop_column("vendors", "currency")
    op.drop_column("vendors", "tax_id")
