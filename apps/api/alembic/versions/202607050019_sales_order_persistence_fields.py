"""sales order persistence fields

Revision ID: 202607050019
Revises: 202607050018
Create Date: 2026-07-05 00:19:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607050019"
down_revision: str | None = "202607050018"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("sales_orders", sa.Column("payment_terms", sa.String(length=120), nullable=True))
    op.add_column(
        "sales_orders",
        sa.Column("currency", sa.String(length=3), nullable=False, server_default="USD"),
    )
    op.add_column("sales_orders", sa.Column("notes", sa.Text(), nullable=True))
    op.add_column("sales_orders", sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column(
        "sales_order_lines",
        sa.Column("quantity_fulfilled", sa.Numeric(14, 2), nullable=False, server_default="0"),
    )
    op.add_column(
        "sales_order_lines",
        sa.Column("status", sa.String(length=80), nullable=False, server_default="open"),
    )
    op.alter_column("sales_orders", "currency", server_default=None)
    op.alter_column("sales_order_lines", "quantity_fulfilled", server_default=None)
    op.alter_column("sales_order_lines", "status", server_default=None)


def downgrade() -> None:
    op.drop_column("sales_order_lines", "status")
    op.drop_column("sales_order_lines", "quantity_fulfilled")
    op.drop_column("sales_orders", "cancelled_at")
    op.drop_column("sales_orders", "notes")
    op.drop_column("sales_orders", "currency")
    op.drop_column("sales_orders", "payment_terms")
