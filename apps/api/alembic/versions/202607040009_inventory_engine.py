"""inventory engine

Revision ID: 202607040009
Revises: 202607040008
Create Date: 2026-07-04
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202607040009"
down_revision: str | None = "202607040008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "inventory_movements",
        sa.Column("quantity_before", sa.Numeric(14, 2), nullable=True),
    )
    op.add_column(
        "inventory_movements",
        sa.Column("quantity_after", sa.Numeric(14, 2), nullable=True),
    )
    op.add_column(
        "inventory_movements",
        sa.Column("unit_cost", sa.Numeric(12, 2), nullable=True),
    )
    op.add_column(
        "inventory_movements",
        sa.Column("total_cost", sa.Numeric(14, 2), nullable=True),
    )
    op.add_column(
        "inventory_movements",
        sa.Column("reason", sa.String(length=255), nullable=True),
    )
    op.add_column("inventory_movements", sa.Column("user_id", sa.Uuid(), nullable=True))
    op.add_column("inventory_movements", sa.Column("notes", sa.Text(), nullable=True))

    op.execute(
        """
        UPDATE inventory_movements
        SET
            quantity_before = 0,
            quantity_after = quantity,
            user_id = created_by
        WHERE quantity_before IS NULL
        """
    )
    op.execute(
        """
        UPDATE inventory_movements
        SET movement_type = 'receipt'
        WHERE movement_type IN ('seed_receipt')
        """
    )
    op.execute(
        """
        UPDATE inventory_movements
        SET movement_type = 'sale'
        WHERE movement_type IN ('shipment')
        """
    )

    op.create_index(
        "ix_inventory_movements_company_product_occurred",
        "inventory_movements",
        ["company_id", "product_id", "occurred_at"],
    )
    op.create_index(
        "ix_inventory_movements_company_warehouse_occurred",
        "inventory_movements",
        ["company_id", "warehouse_id", "occurred_at"],
    )
    op.create_index(
        "ix_inventory_movements_company_type_occurred",
        "inventory_movements",
        ["company_id", "movement_type", "occurred_at"],
    )
    op.create_index(
        "ix_inventory_movements_reference",
        "inventory_movements",
        ["reference_type", "reference_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_inventory_movements_reference", table_name="inventory_movements")
    op.drop_index("ix_inventory_movements_company_type_occurred", table_name="inventory_movements")
    op.drop_index("ix_inventory_movements_company_warehouse_occurred", table_name="inventory_movements")
    op.drop_index("ix_inventory_movements_company_product_occurred", table_name="inventory_movements")
    op.drop_column("inventory_movements", "notes")
    op.drop_column("inventory_movements", "user_id")
    op.drop_column("inventory_movements", "reason")
    op.drop_column("inventory_movements", "total_cost")
    op.drop_column("inventory_movements", "unit_cost")
    op.drop_column("inventory_movements", "quantity_after")
    op.drop_column("inventory_movements", "quantity_before")
