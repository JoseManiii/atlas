"""receiving module

Revision ID: 202607080030
Revises: 202607080029
Create Date: 2026-07-08 00:30:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607080030"
down_revision: str | None = "202607080029"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "receiving",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("receipt_number", sa.String(length=80), nullable=False),
        sa.Column("purchase_order_id", sa.Uuid(), nullable=False),
        sa.Column("vendor_id", sa.Uuid(), nullable=False),
        sa.Column("warehouse_id", sa.Uuid(), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("received_by", sa.Uuid(), nullable=True),
        sa.Column("vendor_packing_slip_number", sa.String(length=120), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=80), nullable=False),
        sa.Column("posted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("company_id", sa.Uuid(), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["purchase_order_id"], ["purchase_orders.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["vendor_id"], ["vendors.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("company_id", "receipt_number", name="uq_receiving_number"),
    )
    op.create_index(op.f("ix_receiving_company_id"), "receiving", ["company_id"], unique=False)
    op.create_index(op.f("ix_receiving_purchase_order_id"), "receiving", ["purchase_order_id"], unique=False)
    op.create_index(op.f("ix_receiving_vendor_id"), "receiving", ["vendor_id"], unique=False)
    op.create_index(op.f("ix_receiving_warehouse_id"), "receiving", ["warehouse_id"], unique=False)

    op.create_table(
        "receiving_lines",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("receiving_id", sa.Uuid(), nullable=False),
        sa.Column("purchase_order_line_id", sa.Uuid(), nullable=False),
        sa.Column("product_id", sa.Uuid(), nullable=False),
        sa.Column("ordered_quantity", sa.Numeric(14, 2), nullable=False),
        sa.Column("previously_received_quantity", sa.Numeric(14, 2), nullable=False),
        sa.Column("remaining_quantity", sa.Numeric(14, 2), nullable=False),
        sa.Column("quantity_received", sa.Numeric(14, 2), nullable=False),
        sa.Column("unit_cost", sa.Numeric(12, 2), nullable=False),
        sa.Column("bin_location", sa.String(length=160), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("company_id", sa.Uuid(), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["purchase_order_line_id"], ["purchase_order_lines.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["receiving_id"], ["receiving.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_receiving_lines_company_id"), "receiving_lines", ["company_id"], unique=False)
    op.create_index(op.f("ix_receiving_lines_product_id"), "receiving_lines", ["product_id"], unique=False)
    op.create_index(op.f("ix_receiving_lines_purchase_order_line_id"), "receiving_lines", ["purchase_order_line_id"], unique=False)
    op.create_index(op.f("ix_receiving_lines_receiving_id"), "receiving_lines", ["receiving_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_receiving_lines_receiving_id"), table_name="receiving_lines")
    op.drop_index(op.f("ix_receiving_lines_purchase_order_line_id"), table_name="receiving_lines")
    op.drop_index(op.f("ix_receiving_lines_product_id"), table_name="receiving_lines")
    op.drop_index(op.f("ix_receiving_lines_company_id"), table_name="receiving_lines")
    op.drop_table("receiving_lines")
    op.drop_index(op.f("ix_receiving_warehouse_id"), table_name="receiving")
    op.drop_index(op.f("ix_receiving_vendor_id"), table_name="receiving")
    op.drop_index(op.f("ix_receiving_purchase_order_id"), table_name="receiving")
    op.drop_index(op.f("ix_receiving_company_id"), table_name="receiving")
    op.drop_table("receiving")
