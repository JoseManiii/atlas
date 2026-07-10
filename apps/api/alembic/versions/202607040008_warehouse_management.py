"""warehouse management

Revision ID: 202607040008
Revises: 202607040007
Create Date: 2026-07-04
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "202607040008"
down_revision: str | None = "202607040007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def uuid_column(name: str = "id", *, primary_key: bool = False) -> sa.Column:
    return sa.Column(name, postgresql.UUID(as_uuid=True), primary_key=primary_key, nullable=False)


def audit_columns() -> list[sa.Column]:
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
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
    ]


def upgrade() -> None:
    op.add_column("warehouses", sa.Column("warehouse_code", sa.String(length=80), nullable=True))
    op.add_column("warehouses", sa.Column("address", sa.Text(), nullable=True))
    op.add_column("warehouses", sa.Column("state", sa.String(length=120), nullable=True))
    op.add_column("warehouses", sa.Column("manager_name", sa.String(length=255), nullable=True))
    op.add_column("warehouses", sa.Column("manager_email", sa.String(length=255), nullable=True))
    op.add_column("warehouses", sa.Column("manager_phone", sa.String(length=80), nullable=True))
    op.add_column("warehouses", sa.Column("receiving_area", sa.String(length=160), nullable=True))
    op.add_column("warehouses", sa.Column("shipping_area", sa.String(length=160), nullable=True))
    op.add_column(
        "warehouses",
        sa.Column("default_bin_location", sa.String(length=160), nullable=True),
    )
    op.add_column("warehouses", sa.Column("notes", sa.Text(), nullable=True))
    op.execute("UPDATE warehouses SET warehouse_code = code WHERE warehouse_code IS NULL")
    op.execute("UPDATE warehouses SET state = region WHERE state IS NULL")
    op.execute("UPDATE warehouses SET address = address_line1 WHERE address IS NULL")

    op.create_table(
        "warehouse_locations",
        uuid_column(primary_key=True),
        uuid_column("company_id"),
        uuid_column("warehouse_id"),
        sa.Column("location_code", sa.String(length=80), nullable=False),
        sa.Column("location_type", sa.String(length=80), nullable=False),
        sa.Column("zone", sa.String(length=80), nullable=True),
        sa.Column("aisle", sa.String(length=80), nullable=True),
        sa.Column("rack", sa.String(length=80), nullable=True),
        sa.Column("shelf", sa.String(length=80), nullable=True),
        sa.Column("bin", sa.String(length=80), nullable=True),
        sa.Column("status", sa.String(length=80), nullable=False),
        *audit_columns(),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"], ondelete="CASCADE"),
        sa.UniqueConstraint(
            "company_id",
            "warehouse_id",
            "location_code",
            name="uq_warehouse_locations_code",
        ),
    )
    op.create_index("ix_warehouse_locations_company_id", "warehouse_locations", ["company_id"])
    op.create_index("ix_warehouse_locations_warehouse_id", "warehouse_locations", ["warehouse_id"])


def downgrade() -> None:
    op.drop_index("ix_warehouse_locations_warehouse_id", table_name="warehouse_locations")
    op.drop_index("ix_warehouse_locations_company_id", table_name="warehouse_locations")
    op.drop_table("warehouse_locations")
    op.drop_column("warehouses", "notes")
    op.drop_column("warehouses", "default_bin_location")
    op.drop_column("warehouses", "shipping_area")
    op.drop_column("warehouses", "receiving_area")
    op.drop_column("warehouses", "manager_phone")
    op.drop_column("warehouses", "manager_email")
    op.drop_column("warehouses", "manager_name")
    op.drop_column("warehouses", "state")
    op.drop_column("warehouses", "address")
    op.drop_column("warehouses", "warehouse_code")
