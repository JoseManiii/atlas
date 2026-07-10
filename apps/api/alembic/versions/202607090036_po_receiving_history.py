"""po receiving history

Revision ID: 202607090036
Revises: 202607090035
Create Date: 2026-07-09 00:36:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607090036"
down_revision: str | None = "202607090035"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "purchase_order_receipts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("purchase_order_id", sa.Uuid(), nullable=False),
        sa.Column("vendor_invoice_number", sa.String(length=120), nullable=False),
        sa.Column("received_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("received_by_user_id", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["purchase_order_id"], ["purchase_orders.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_purchase_order_receipts_purchase_order_id",
        "purchase_order_receipts",
        ["purchase_order_id"],
    )
    op.create_index(
        "ix_purchase_order_receipts_vendor_invoice_number",
        "purchase_order_receipts",
        ["vendor_invoice_number"],
    )
    op.create_table(
        "purchase_order_receipt_lines",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("receipt_id", sa.Uuid(), nullable=False),
        sa.Column("purchase_order_line_id", sa.Uuid(), nullable=False),
        sa.Column("product_id", sa.Uuid(), nullable=False),
        sa.Column("quantity_received", sa.Numeric(12, 2), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["purchase_order_line_id"],
            ["purchase_order_lines.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["receipt_id"], ["purchase_order_receipts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_purchase_order_receipt_lines_product_id",
        "purchase_order_receipt_lines",
        ["product_id"],
    )
    op.create_index(
        "ix_purchase_order_receipt_lines_purchase_order_line_id",
        "purchase_order_receipt_lines",
        ["purchase_order_line_id"],
    )
    op.create_index(
        "ix_purchase_order_receipt_lines_receipt_id",
        "purchase_order_receipt_lines",
        ["receipt_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_purchase_order_receipt_lines_receipt_id",
        table_name="purchase_order_receipt_lines",
    )
    op.drop_index(
        "ix_purchase_order_receipt_lines_purchase_order_line_id",
        table_name="purchase_order_receipt_lines",
    )
    op.drop_index(
        "ix_purchase_order_receipt_lines_product_id",
        table_name="purchase_order_receipt_lines",
    )
    op.drop_table("purchase_order_receipt_lines")
    op.drop_index(
        "ix_purchase_order_receipts_vendor_invoice_number",
        table_name="purchase_order_receipts",
    )
    op.drop_index(
        "ix_purchase_order_receipts_purchase_order_id",
        table_name="purchase_order_receipts",
    )
    op.drop_table("purchase_order_receipts")
