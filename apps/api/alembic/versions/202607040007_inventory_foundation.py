"""inventory foundation

Revision ID: 202607040007
Revises: 202607040006
Create Date: 2026-07-04
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202607040007"
down_revision: str | None = "202607040006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "inventory",
        sa.Column("reorder_quantity", sa.Numeric(14, 2), server_default="0", nullable=False),
    )
    op.add_column(
        "inventory",
        sa.Column("average_cost", sa.Numeric(12, 2), server_default="0", nullable=False),
    )
    op.add_column(
        "inventory",
        sa.Column("days_of_supply", sa.Numeric(10, 2), server_default="0", nullable=False),
    )
    op.add_column(
        "inventory",
        sa.Column("status", sa.String(length=80), server_default="healthy", nullable=False),
    )
    op.add_column("inventory", sa.Column("bin_locations", sa.Text(), nullable=True))
    op.add_column(
        "inventory",
        sa.Column("cycle_count_date", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "inventory",
        sa.Column("last_receipt_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "inventory",
        sa.Column("last_shipment_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.alter_column("inventory", "reorder_quantity", server_default=None)
    op.alter_column("inventory", "average_cost", server_default=None)
    op.alter_column("inventory", "days_of_supply", server_default=None)
    op.alter_column("inventory", "status", server_default=None)


def downgrade() -> None:
    op.drop_column("inventory", "last_shipment_at")
    op.drop_column("inventory", "last_receipt_at")
    op.drop_column("inventory", "cycle_count_date")
    op.drop_column("inventory", "bin_locations")
    op.drop_column("inventory", "status")
    op.drop_column("inventory", "days_of_supply")
    op.drop_column("inventory", "average_cost")
    op.drop_column("inventory", "reorder_quantity")
