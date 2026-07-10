"""reset to clean foundation

Revision ID: 202607080031
Revises: 202607080030
Create Date: 2026-07-08 00:31:00.000000
"""

from collections.abc import Sequence

from alembic import op

revision: str = "202607080031"
down_revision: str | None = "202607080030"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    for table_name in [
        "receiving_lines",
        "receivings",
        "invoice_lines",
        "invoices",
        "sales_order_lines",
        "sales_orders",
        "shipping_route_orders",
        "shipping_routes",
        "purchase_order_lines",
        "purchase_orders",
        "inventory_movements",
        "inventory",
        "product_vendors",
        "products",
        "vendors",
        "customer_addresses",
        "customers",
        "warehouse_locations",
        "warehouses",
        "documents",
        "notes",
        "events",
        "actions",
    ]:
        op.execute(f'DROP TABLE IF EXISTS "{table_name}" CASCADE')


def downgrade() -> None:
    pass

