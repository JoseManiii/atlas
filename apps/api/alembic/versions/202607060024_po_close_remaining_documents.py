"""po close remaining and document management

Revision ID: 202607060024
Revises: 202607060023
Create Date: 2026-07-06 00:24:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607060024"
down_revision: str | None = "202607060023"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "purchase_order_lines",
        sa.Column("quantity_closed", sa.Numeric(14, 2), nullable=False, server_default="0"),
    )
    op.add_column(
        "purchase_orders",
        sa.Column("remaining_closed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "purchase_orders",
        sa.Column("remaining_closed_by", sa.Uuid(), nullable=True),
    )
    op.add_column(
        "purchase_orders",
        sa.Column("remaining_closed_reason", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("purchase_orders", "remaining_closed_reason")
    op.drop_column("purchase_orders", "remaining_closed_by")
    op.drop_column("purchase_orders", "remaining_closed_at")
    op.drop_column("purchase_order_lines", "quantity_closed")
