"""uom workflow fields

Revision ID: 202607050020
Revises: 202607050019
Create Date: 2026-07-05 00:20:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607050020"
down_revision: str | None = "202607050019"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("products", sa.Column("master_contains_boxes", sa.Numeric(14, 2), nullable=True))
    op.add_column("products", sa.Column("box_contains_units", sa.Numeric(14, 2), nullable=True))
    op.add_column(
        "purchase_order_lines",
        sa.Column("uom", sa.String(length=40), nullable=False, server_default="unit"),
    )
    op.add_column(
        "sales_order_lines",
        sa.Column("uom", sa.String(length=40), nullable=False, server_default="unit"),
    )
    op.alter_column("purchase_order_lines", "uom", server_default=None)
    op.alter_column("sales_order_lines", "uom", server_default=None)


def downgrade() -> None:
    op.drop_column("sales_order_lines", "uom")
    op.drop_column("purchase_order_lines", "uom")
    op.drop_column("products", "box_contains_units")
    op.drop_column("products", "master_contains_boxes")
