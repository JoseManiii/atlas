"""create shipping routes

Revision ID: 202607100045
Revises: 202607100044
Create Date: 2026-07-10 14:45:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607100045"
down_revision: str | None = "202607100044"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "shipping_routes",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("company_id", sa.Uuid(), nullable=False),
        sa.Column("route_name", sa.String(length=160), nullable=False),
        sa.Column("route_date", sa.Date(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_shipping_routes_company_id", "shipping_routes", ["company_id"])
    op.create_index("ix_shipping_routes_route_date", "shipping_routes", ["route_date"])
    op.create_index("ix_shipping_routes_route_name", "shipping_routes", ["route_name"])
    op.create_index("ix_shipping_routes_status", "shipping_routes", ["status"])

    op.create_table(
        "shipping_route_assignments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("company_id", sa.Uuid(), nullable=False),
        sa.Column("route_id", sa.Uuid(), nullable=False),
        sa.Column("sales_order_id", sa.Uuid(), nullable=False),
        sa.Column("sequence", sa.Integer(), nullable=False),
        sa.Column("assigned_total", sa.Numeric(12, 2), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["route_id"], ["shipping_routes.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["sales_order_id"], ["sales_orders.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("route_id", "sales_order_id", name="uq_shipping_route_sales_order"),
        sa.UniqueConstraint("sales_order_id", name="uq_shipping_assignment_sales_order"),
    )
    op.create_index(
        "ix_shipping_route_assignments_company_id",
        "shipping_route_assignments",
        ["company_id"],
    )
    op.create_index(
        "ix_shipping_route_assignments_route_id",
        "shipping_route_assignments",
        ["route_id"],
    )
    op.create_index(
        "ix_shipping_route_assignments_sales_order_id",
        "shipping_route_assignments",
        ["sales_order_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_shipping_route_assignments_sales_order_id",
        table_name="shipping_route_assignments",
    )
    op.drop_index(
        "ix_shipping_route_assignments_route_id",
        table_name="shipping_route_assignments",
    )
    op.drop_index(
        "ix_shipping_route_assignments_company_id",
        table_name="shipping_route_assignments",
    )
    op.drop_table("shipping_route_assignments")
    op.drop_index("ix_shipping_routes_status", table_name="shipping_routes")
    op.drop_index("ix_shipping_routes_route_name", table_name="shipping_routes")
    op.drop_index("ix_shipping_routes_route_date", table_name="shipping_routes")
    op.drop_index("ix_shipping_routes_company_id", table_name="shipping_routes")
    op.drop_table("shipping_routes")
