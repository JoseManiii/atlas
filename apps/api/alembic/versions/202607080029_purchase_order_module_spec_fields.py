"""purchase order module spec fields

Revision ID: 202607080029
Revises: 202607080028
Create Date: 2026-07-08 00:29:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607080029"
down_revision: str | None = "202607080028"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("purchase_orders", sa.Column("buyer", sa.String(length=160), nullable=True))
    op.add_column(
        "purchase_orders",
        sa.Column("vendor_reference_number", sa.String(length=120), nullable=True),
    )
    op.add_column("purchase_order_lines", sa.Column("vendor_sku", sa.String(length=120), nullable=True))
    op.add_column("purchase_order_lines", sa.Column("description", sa.String(length=255), nullable=True))
    op.add_column(
        "purchase_order_lines",
        sa.Column("discount", sa.Numeric(12, 2), server_default="0", nullable=False),
    )
    op.add_column(
        "purchase_order_lines",
        sa.Column("tax", sa.Numeric(12, 2), server_default="0", nullable=False),
    )


def downgrade() -> None:
    op.drop_column("purchase_order_lines", "tax")
    op.drop_column("purchase_order_lines", "discount")
    op.drop_column("purchase_order_lines", "description")
    op.drop_column("purchase_order_lines", "vendor_sku")
    op.drop_column("purchase_orders", "vendor_reference_number")
    op.drop_column("purchase_orders", "buyer")
