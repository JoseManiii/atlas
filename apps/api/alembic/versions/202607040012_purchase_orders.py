"""purchase orders

Revision ID: 202607040012
Revises: 202607040011
Create Date: 2026-07-04
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202607040012"
down_revision: str | None = "202607040011"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("purchase_orders", sa.Column("payment_terms", sa.String(length=120), nullable=True))
    op.add_column(
        "purchase_orders",
        sa.Column("currency", sa.String(length=3), nullable=False, server_default="USD"),
    )
    op.add_column("purchase_orders", sa.Column("notes", sa.Text(), nullable=True))
    op.add_column("purchase_orders", sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column(
        "purchase_order_lines",
        sa.Column(
            "quantity_received",
            sa.Numeric(14, 2),
            nullable=False,
            server_default="0",
        ),
    )
    op.add_column(
        "purchase_order_lines",
        sa.Column("status", sa.String(length=80), nullable=False, server_default="open"),
    )
    op.execute("UPDATE purchase_orders SET status = 'ordered' WHERE status = 'open'")
    op.create_index("ix_purchase_orders_status", "purchase_orders", ["status"])
    op.create_index("ix_purchase_orders_ordered_at", "purchase_orders", ["ordered_at"])
    op.create_index("ix_purchase_orders_expected_at", "purchase_orders", ["expected_at"])


def downgrade() -> None:
    op.drop_index("ix_purchase_orders_expected_at", table_name="purchase_orders")
    op.drop_index("ix_purchase_orders_ordered_at", table_name="purchase_orders")
    op.drop_index("ix_purchase_orders_status", table_name="purchase_orders")
    op.execute("UPDATE purchase_orders SET status = 'open' WHERE status = 'ordered'")
    op.drop_column("purchase_order_lines", "status")
    op.drop_column("purchase_order_lines", "quantity_received")
    op.drop_column("purchase_orders", "cancelled_at")
    op.drop_column("purchase_orders", "notes")
    op.drop_column("purchase_orders", "currency")
    op.drop_column("purchase_orders", "payment_terms")
