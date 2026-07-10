"""add warehouse persistence fields

Revision ID: 202607050015
Revises: 202607050014
Create Date: 2026-07-05
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202607050015"
down_revision: str | None = "202607050014"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("warehouses", sa.Column("type", sa.String(length=80), nullable=True))
    op.add_column("warehouses", sa.Column("capacity", sa.Numeric(14, 2), nullable=True))


def downgrade() -> None:
    op.drop_column("warehouses", "capacity")
    op.drop_column("warehouses", "type")
