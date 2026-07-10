"""receipt line received unit cost

Revision ID: 202607090037
Revises: 202607090036
Create Date: 2026-07-09 00:37:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607090037"
down_revision: str | None = "202607090036"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "purchase_order_receipt_lines",
        sa.Column(
            "received_unit_cost",
            sa.Numeric(12, 2),
            server_default="0",
            nullable=False,
        ),
    )
    op.alter_column("purchase_order_receipt_lines", "received_unit_cost", server_default=None)


def downgrade() -> None:
    op.drop_column("purchase_order_receipt_lines", "received_unit_cost")
