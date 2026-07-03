"""domain foundation

Revision ID: 202607030004
Revises: 202607030003
Create Date: 2026-07-03
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "202607030004"
down_revision: str | None = "202607030003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def uuid_column(
    name: str = "id",
    *,
    primary_key: bool = False,
    nullable: bool = False,
) -> sa.Column:
    return sa.Column(
        name,
        postgresql.UUID(as_uuid=True),
        primary_key=primary_key,
        nullable=nullable,
    )


def company_column() -> sa.Column:
    return uuid_column("company_id")


def timestamp_columns() -> list[sa.Column]:
    return [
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
    ]


def audit_columns() -> list[sa.Column]:
    return [
        *timestamp_columns(),
        uuid_column("created_by", nullable=True),
        uuid_column("updated_by", nullable=True),
    ]


def soft_delete_column() -> sa.Column:
    return sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True)


def tenant_fk() -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE")


def upgrade() -> None:
    for table_name in ("companies", "users", "warehouses"):
        op.add_column(table_name, uuid_column("created_by", nullable=True))
        op.add_column(table_name, uuid_column("updated_by", nullable=True))
        op.add_column(table_name, soft_delete_column())

    op.create_table(
        "products",
        uuid_column(primary_key=True),
        company_column(),
        sa.Column("sku", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=80), nullable=False),
        sa.Column("unit_of_measure", sa.String(length=40), nullable=False),
        *audit_columns(),
        soft_delete_column(),
        tenant_fk(),
        sa.UniqueConstraint("company_id", "sku", name="uq_products_company_sku"),
    )
    op.create_index("ix_products_company_id", "products", ["company_id"])

    op.create_table(
        "vendors",
        uuid_column(primary_key=True),
        company_column(),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=80), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("phone", sa.String(length=80), nullable=True),
        *audit_columns(),
        soft_delete_column(),
        tenant_fk(),
        sa.UniqueConstraint("company_id", "name", name="uq_vendors_company_name"),
    )
    op.create_index("ix_vendors_company_id", "vendors", ["company_id"])

    op.create_table(
        "customers",
        uuid_column(primary_key=True),
        company_column(),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=80), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("phone", sa.String(length=80), nullable=True),
        *audit_columns(),
        soft_delete_column(),
        tenant_fk(),
        sa.UniqueConstraint("company_id", "name", name="uq_customers_company_name"),
    )
    op.create_index("ix_customers_company_id", "customers", ["company_id"])

    op.create_table(
        "product_vendors",
        uuid_column(primary_key=True),
        company_column(),
        uuid_column("product_id"),
        uuid_column("vendor_id"),
        sa.Column("vendor_sku", sa.String(length=120), nullable=True),
        sa.Column("cost", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("lead_time_days", sa.Integer(), nullable=False),
        sa.Column("is_primary", sa.Boolean(), nullable=False),
        *audit_columns(),
        soft_delete_column(),
        tenant_fk(),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["vendor_id"], ["vendors.id"], ondelete="CASCADE"),
        sa.UniqueConstraint(
            "company_id",
            "product_id",
            "vendor_id",
            name="uq_product_vendors_link",
        ),
    )
    op.create_index("ix_product_vendors_company_id", "product_vendors", ["company_id"])
    op.create_index("ix_product_vendors_product_id", "product_vendors", ["product_id"])
    op.create_index("ix_product_vendors_vendor_id", "product_vendors", ["vendor_id"])

    op.create_table(
        "inventory",
        uuid_column(primary_key=True),
        company_column(),
        uuid_column("warehouse_id"),
        uuid_column("product_id"),
        sa.Column("quantity_on_hand", sa.Numeric(14, 2), nullable=False),
        sa.Column("quantity_allocated", sa.Numeric(14, 2), nullable=False),
        sa.Column("reorder_point", sa.Numeric(14, 2), nullable=False),
        *audit_columns(),
        soft_delete_column(),
        tenant_fk(),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("company_id", "warehouse_id", "product_id", name="uq_inventory_stock"),
    )
    op.create_index("ix_inventory_company_id", "inventory", ["company_id"])
    op.create_index("ix_inventory_warehouse_id", "inventory", ["warehouse_id"])
    op.create_index("ix_inventory_product_id", "inventory", ["product_id"])

    op.create_table(
        "purchase_orders",
        uuid_column(primary_key=True),
        company_column(),
        uuid_column("vendor_id"),
        uuid_column("warehouse_id"),
        sa.Column("po_number", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=80), nullable=False),
        sa.Column("ordered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("expected_at", sa.DateTime(timezone=True), nullable=True),
        *audit_columns(),
        soft_delete_column(),
        tenant_fk(),
        sa.ForeignKeyConstraint(["vendor_id"], ["vendors.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"], ondelete="RESTRICT"),
        sa.UniqueConstraint("company_id", "po_number", name="uq_purchase_orders_number"),
    )
    op.create_index("ix_purchase_orders_company_id", "purchase_orders", ["company_id"])
    op.create_index("ix_purchase_orders_vendor_id", "purchase_orders", ["vendor_id"])
    op.create_index("ix_purchase_orders_warehouse_id", "purchase_orders", ["warehouse_id"])

    op.create_table(
        "purchase_order_lines",
        uuid_column(primary_key=True),
        company_column(),
        uuid_column("purchase_order_id"),
        uuid_column("product_id"),
        sa.Column("quantity_ordered", sa.Numeric(14, 2), nullable=False),
        sa.Column("unit_cost", sa.Numeric(12, 2), nullable=False),
        *audit_columns(),
        soft_delete_column(),
        tenant_fk(),
        sa.ForeignKeyConstraint(["purchase_order_id"], ["purchase_orders.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="RESTRICT"),
    )
    op.create_index("ix_purchase_order_lines_company_id", "purchase_order_lines", ["company_id"])
    op.create_index(
        "ix_purchase_order_lines_purchase_order_id",
        "purchase_order_lines",
        ["purchase_order_id"],
    )
    op.create_index("ix_purchase_order_lines_product_id", "purchase_order_lines", ["product_id"])

    op.create_table(
        "sales_orders",
        uuid_column(primary_key=True),
        company_column(),
        uuid_column("customer_id"),
        uuid_column("warehouse_id"),
        sa.Column("order_number", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=80), nullable=False),
        sa.Column("ordered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("requested_ship_at", sa.DateTime(timezone=True), nullable=True),
        *audit_columns(),
        soft_delete_column(),
        tenant_fk(),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"], ondelete="RESTRICT"),
        sa.UniqueConstraint("company_id", "order_number", name="uq_sales_orders_number"),
    )
    op.create_index("ix_sales_orders_company_id", "sales_orders", ["company_id"])
    op.create_index("ix_sales_orders_customer_id", "sales_orders", ["customer_id"])
    op.create_index("ix_sales_orders_warehouse_id", "sales_orders", ["warehouse_id"])

    op.create_table(
        "sales_order_lines",
        uuid_column(primary_key=True),
        company_column(),
        uuid_column("sales_order_id"),
        uuid_column("product_id"),
        sa.Column("quantity_ordered", sa.Numeric(14, 2), nullable=False),
        sa.Column("unit_price", sa.Numeric(12, 2), nullable=False),
        *audit_columns(),
        soft_delete_column(),
        tenant_fk(),
        sa.ForeignKeyConstraint(["sales_order_id"], ["sales_orders.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="RESTRICT"),
    )
    op.create_index("ix_sales_order_lines_company_id", "sales_order_lines", ["company_id"])
    op.create_index("ix_sales_order_lines_sales_order_id", "sales_order_lines", ["sales_order_id"])
    op.create_index("ix_sales_order_lines_product_id", "sales_order_lines", ["product_id"])

    op.create_table(
        "inventory_movements",
        uuid_column(primary_key=True),
        company_column(),
        uuid_column("inventory_id"),
        uuid_column("warehouse_id"),
        uuid_column("product_id"),
        sa.Column("movement_type", sa.String(length=80), nullable=False),
        sa.Column("quantity", sa.Numeric(14, 2), nullable=False),
        sa.Column("reference_type", sa.String(length=80), nullable=True),
        uuid_column("reference_id", nullable=True),
        sa.Column(
            "occurred_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        *audit_columns(),
        tenant_fk(),
        sa.ForeignKeyConstraint(["inventory_id"], ["inventory.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_inventory_movements_company_id", "inventory_movements", ["company_id"])
    op.create_index("ix_inventory_movements_inventory_id", "inventory_movements", ["inventory_id"])
    op.create_index("ix_inventory_movements_warehouse_id", "inventory_movements", ["warehouse_id"])
    op.create_index("ix_inventory_movements_product_id", "inventory_movements", ["product_id"])

    op.create_table(
        "actions",
        uuid_column(primary_key=True),
        company_column(),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("priority", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=80), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("entity_type", sa.String(length=80), nullable=True),
        uuid_column("entity_id", nullable=True),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
        *audit_columns(),
        soft_delete_column(),
        tenant_fk(),
    )
    op.create_index("ix_actions_company_id", "actions", ["company_id"])

    op.create_table(
        "events",
        uuid_column(primary_key=True),
        company_column(),
        sa.Column("event_type", sa.String(length=120), nullable=False),
        sa.Column("entity_type", sa.String(length=80), nullable=True),
        uuid_column("entity_id", nullable=True),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "occurred_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        *audit_columns(),
        tenant_fk(),
    )
    op.create_index("ix_events_company_id", "events", ["company_id"])

    op.create_table(
        "notes",
        uuid_column(primary_key=True),
        company_column(),
        sa.Column("entity_type", sa.String(length=80), nullable=False),
        uuid_column("entity_id"),
        sa.Column("body", sa.Text(), nullable=False),
        *audit_columns(),
        soft_delete_column(),
        tenant_fk(),
    )
    op.create_index("ix_notes_company_id", "notes", ["company_id"])
    op.create_index("ix_notes_entity_id", "notes", ["entity_id"])

    op.create_table(
        "documents",
        uuid_column(primary_key=True),
        company_column(),
        sa.Column("entity_type", sa.String(length=80), nullable=False),
        uuid_column("entity_id"),
        sa.Column("file_name", sa.String(length=255), nullable=False),
        sa.Column("content_type", sa.String(length=120), nullable=False),
        sa.Column("uri", sa.String(length=500), nullable=False),
        sa.Column("status", sa.String(length=80), nullable=False),
        *audit_columns(),
        soft_delete_column(),
        tenant_fk(),
    )
    op.create_index("ix_documents_company_id", "documents", ["company_id"])
    op.create_index("ix_documents_entity_id", "documents", ["entity_id"])


def downgrade() -> None:
    for table_name in (
        "documents",
        "notes",
        "events",
        "actions",
        "inventory_movements",
        "sales_order_lines",
        "sales_orders",
        "purchase_order_lines",
        "purchase_orders",
        "inventory",
        "product_vendors",
        "customers",
        "vendors",
        "products",
    ):
        op.drop_table(table_name)

    for table_name in ("warehouses", "users", "companies"):
        op.drop_column(table_name, "deleted_at")
        op.drop_column(table_name, "updated_by")
        op.drop_column(table_name, "created_by")
