"""create simple products

Revision ID: 202607090033
Revises: 202607080032
Create Date: 2026-07-09 00:33:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607090033"
down_revision: str | None = "202607080032"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(sa.schema.CreateSequence(sa.Sequence("product_number_seq")))
    op.create_table(
        "products",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("company_id", sa.Uuid(), nullable=False),
        sa.Column("product_number", sa.Integer(), nullable=False),
        sa.Column("product_id", sa.String(length=5), nullable=False),
        sa.Column("sku", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("brand", sa.String(length=120), nullable=True),
        sa.Column("category", sa.String(length=120), nullable=True),
        sa.Column("unit_type", sa.String(length=20), nullable=False),
        sa.Column("units_per_box", sa.Integer(), nullable=True),
        sa.Column("boxes_per_master", sa.Integer(), nullable=True),
        sa.Column("cost", sa.Numeric(12, 2), nullable=True),
        sa.Column("selling_price", sa.Numeric(12, 2), nullable=True),
        sa.Column("barcode", sa.String(length=120), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("company_id", "barcode", name="uq_products_company_barcode"),
        sa.UniqueConstraint("company_id", "product_id", name="uq_products_company_product_id"),
        sa.UniqueConstraint("company_id", "product_number", name="uq_products_company_product_number"),
        sa.UniqueConstraint("company_id", "sku", name="uq_products_company_sku"),
    )
    op.create_index("ix_products_barcode", "products", ["barcode"])
    op.create_index("ix_products_brand", "products", ["brand"])
    op.create_index("ix_products_category", "products", ["category"])
    op.create_index("ix_products_company_id", "products", ["company_id"])
    op.create_index("ix_products_name", "products", ["name"])
    op.create_index("ix_products_sku", "products", ["sku"])
    op.create_index("ix_products_status", "products", ["status"])
    op.create_index("ix_products_unit_type", "products", ["unit_type"])


def downgrade() -> None:
    op.drop_index("ix_products_unit_type", table_name="products")
    op.drop_index("ix_products_status", table_name="products")
    op.drop_index("ix_products_sku", table_name="products")
    op.drop_index("ix_products_name", table_name="products")
    op.drop_index("ix_products_company_id", table_name="products")
    op.drop_index("ix_products_category", table_name="products")
    op.drop_index("ix_products_brand", table_name="products")
    op.drop_index("ix_products_barcode", table_name="products")
    op.drop_table("products")
    op.execute(sa.schema.DropSequence(sa.Sequence("product_number_seq")))
