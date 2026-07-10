"""inventory average cost movements

Revision ID: 202607090038
Revises: 202607090037
Create Date: 2026-07-09 00:38:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607090038"
down_revision: str | None = "202607090037"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "inventory",
        sa.Column(
            "average_unit_cost",
            sa.Numeric(12, 4),
            server_default="0",
            nullable=False,
        ),
    )
    op.alter_column("inventory", "average_unit_cost", server_default=None)

    op.create_table(
        "inventory_movements",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("company_id", sa.Uuid(), nullable=False),
        sa.Column("inventory_id", sa.Uuid(), nullable=False),
        sa.Column("product_id", sa.Uuid(), nullable=False),
        sa.Column("purchase_order_id", sa.Uuid(), nullable=False),
        sa.Column("movement_type", sa.String(length=40), nullable=False),
        sa.Column("vendor_invoice_number", sa.String(length=120), nullable=False),
        sa.Column("quantity_change", sa.Numeric(12, 2), nullable=False),
        sa.Column("received_unit_cost", sa.Numeric(12, 2), nullable=False),
        sa.Column("average_unit_cost_after", sa.Numeric(12, 4), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["inventory_id"], ["inventory.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["purchase_order_id"], ["purchase_orders.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_inventory_movements_company_id", "inventory_movements", ["company_id"])
    op.create_index("ix_inventory_movements_inventory_id", "inventory_movements", ["inventory_id"])
    op.create_index("ix_inventory_movements_movement_type", "inventory_movements", ["movement_type"])
    op.create_index("ix_inventory_movements_occurred_at", "inventory_movements", ["occurred_at"])
    op.create_index("ix_inventory_movements_product_id", "inventory_movements", ["product_id"])
    op.create_index(
        "ix_inventory_movements_purchase_order_id",
        "inventory_movements",
        ["purchase_order_id"],
    )
    op.create_index(
        "ix_inventory_movements_vendor_invoice_number",
        "inventory_movements",
        ["vendor_invoice_number"],
    )


def downgrade() -> None:
    op.drop_index("ix_inventory_movements_vendor_invoice_number", table_name="inventory_movements")
    op.drop_index("ix_inventory_movements_purchase_order_id", table_name="inventory_movements")
    op.drop_index("ix_inventory_movements_product_id", table_name="inventory_movements")
    op.drop_index("ix_inventory_movements_occurred_at", table_name="inventory_movements")
    op.drop_index("ix_inventory_movements_movement_type", table_name="inventory_movements")
    op.drop_index("ix_inventory_movements_inventory_id", table_name="inventory_movements")
    op.drop_index("ix_inventory_movements_company_id", table_name="inventory_movements")
    op.drop_table("inventory_movements")
    op.drop_column("inventory", "average_unit_cost")
