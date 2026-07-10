"""product workspace fields

Revision ID: 202607030005
Revises: 202607030004
Create Date: 2026-07-03
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202607030005"
down_revision: str | None = "202607030004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("products", sa.Column("brand", sa.String(length=160), nullable=True))
    op.add_column("products", sa.Column("category", sa.String(length=160), nullable=True))
    op.add_column("products", sa.Column("barcode", sa.String(length=120), nullable=True))
    op.add_column("products", sa.Column("primary_warehouse", sa.String(length=160), nullable=True))
    op.add_column("products", sa.Column("safety_stock", sa.Numeric(14, 2), nullable=True))
    op.add_column("products", sa.Column("reorder_policy", sa.String(length=160), nullable=True))
    op.add_column("products", sa.Column("coverage_target", sa.String(length=160), nullable=True))
    op.add_column(
        "product_vendors",
        sa.Column("minimum_order_quantity", sa.Integer(), server_default="1", nullable=False),
    )
    op.add_column(
        "product_vendors",
        sa.Column("package_multiple", sa.Integer(), server_default="1", nullable=False),
    )
    op.alter_column("product_vendors", "minimum_order_quantity", server_default=None)
    op.alter_column("product_vendors", "package_multiple", server_default=None)


def downgrade() -> None:
    op.drop_column("product_vendors", "package_multiple")
    op.drop_column("product_vendors", "minimum_order_quantity")
    op.drop_column("products", "coverage_target")
    op.drop_column("products", "reorder_policy")
    op.drop_column("products", "safety_stock")
    op.drop_column("products", "primary_warehouse")
    op.drop_column("products", "barcode")
    op.drop_column("products", "category")
    op.drop_column("products", "brand")
