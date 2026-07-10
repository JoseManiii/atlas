"""product persistence fields

Revision ID: 202607050013
Revises: 202607040012
Create Date: 2026-07-05
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202607050013"
down_revision: str | None = "202607040012"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("products", sa.Column("vendor", sa.String(length=255), nullable=True))
    op.add_column("products", sa.Column("average_cost", sa.Numeric(12, 2), nullable=True))
    op.add_column("products", sa.Column("last_cost", sa.Numeric(12, 2), nullable=True))
    op.add_column("products", sa.Column("selling_price", sa.Numeric(12, 2), nullable=True))
    op.add_column("products", sa.Column("tax_class", sa.String(length=80), nullable=True))


def downgrade() -> None:
    op.drop_column("products", "tax_class")
    op.drop_column("products", "selling_price")
    op.drop_column("products", "last_cost")
    op.drop_column("products", "average_cost")
    op.drop_column("products", "vendor")
