"""product module spec fields

Revision ID: 202607080027
Revises: 202607070026
Create Date: 2026-07-08 00:27:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607080027"
down_revision: str | None = "202607070026"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("products", sa.Column("default_vendor_id", sa.Uuid(), nullable=True))
    op.add_column("products", sa.Column("vendor_sku", sa.String(length=120), nullable=True))
    op.add_column("products", sa.Column("notes", sa.Text(), nullable=True))
    op.add_column("products", sa.Column("image_url", sa.String(length=500), nullable=True))
    op.add_column("products", sa.Column("minimum_stock", sa.Numeric(14, 2), nullable=True))
    op.add_column("products", sa.Column("reorder_quantity", sa.Numeric(14, 2), nullable=True))
    op.add_column(
        "products",
        sa.Column("track_inventory", sa.Boolean(), server_default=sa.true(), nullable=False),
    )
    op.add_column(
        "products",
        sa.Column("taxable", sa.Boolean(), server_default=sa.true(), nullable=False),
    )
    op.create_index(op.f("ix_products_default_vendor_id"), "products", ["default_vendor_id"], unique=False)
    op.create_foreign_key(
        "fk_products_default_vendor_id_vendors",
        "products",
        "vendors",
        ["default_vendor_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint("fk_products_default_vendor_id_vendors", "products", type_="foreignkey")
    op.drop_index(op.f("ix_products_default_vendor_id"), table_name="products")
    op.drop_column("products", "taxable")
    op.drop_column("products", "track_inventory")
    op.drop_column("products", "reorder_quantity")
    op.drop_column("products", "minimum_stock")
    op.drop_column("products", "image_url")
    op.drop_column("products", "notes")
    op.drop_column("products", "vendor_sku")
    op.drop_column("products", "default_vendor_id")
