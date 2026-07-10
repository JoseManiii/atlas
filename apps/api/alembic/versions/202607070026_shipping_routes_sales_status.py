"""shipping routes and sales status correction

Revision ID: 202607070026
Revises: 202607070025
Create Date: 2026-07-07 00:26:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607070026"
down_revision: str | None = "202607070025"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "shipping_routes",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("route_number", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=True),
        sa.Column("status", sa.String(length=80), nullable=False),
        sa.Column("carrier", sa.String(length=160), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("dispatched_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("manifest_generated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("company_id", sa.Uuid(), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("company_id", "route_number", name="uq_shipping_routes_number"),
    )
    op.create_index(
        op.f("ix_shipping_routes_company_id"),
        "shipping_routes",
        ["company_id"],
        unique=False,
    )
    op.add_column("sales_orders", sa.Column("route_id", sa.Uuid(), nullable=True))
    op.create_index(op.f("ix_sales_orders_route_id"), "sales_orders", ["route_id"], unique=False)
    op.create_foreign_key(
        "fk_sales_orders_route_id_shipping_routes",
        "sales_orders",
        "shipping_routes",
        ["route_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.execute(
        """
        UPDATE sales_orders
        SET status = CASE
            WHEN status = 'cancelled' THEN 'cancelled'
            WHEN status = 'invoiced' THEN 'invoiced'
            WHEN status IN ('picking', 'partially_fulfilled', 'fulfilled') THEN 'in_process'
            ELSE 'open'
        END
        """
    )


def downgrade() -> None:
    op.drop_constraint("fk_sales_orders_route_id_shipping_routes", "sales_orders", type_="foreignkey")
    op.drop_index(op.f("ix_sales_orders_route_id"), table_name="sales_orders")
    op.drop_column("sales_orders", "route_id")
    op.drop_index(op.f("ix_shipping_routes_company_id"), table_name="shipping_routes")
    op.drop_table("shipping_routes")
