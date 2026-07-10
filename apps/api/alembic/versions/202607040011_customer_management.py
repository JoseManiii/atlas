"""customer management

Revision ID: 202607040011
Revises: 202607040010
Create Date: 2026-07-04
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "202607040011"
down_revision: str | None = "202607040010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def uuid_column(name: str = "id", *, primary_key: bool = False) -> sa.Column:
    return sa.Column(name, postgresql.UUID(as_uuid=True), primary_key=primary_key, nullable=False)


def audit_columns() -> list[sa.Column]:
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
    ]


def upgrade() -> None:
    op.add_column("customers", sa.Column("customer_code", sa.String(length=80), nullable=True))
    op.add_column("customers", sa.Column("primary_contact_name", sa.String(length=255), nullable=True))
    op.add_column("customers", sa.Column("primary_contact_email", sa.String(length=255), nullable=True))
    op.add_column("customers", sa.Column("primary_contact_phone", sa.String(length=80), nullable=True))
    op.add_column("customers", sa.Column("tax_id", sa.String(length=120), nullable=True))
    op.add_column("customers", sa.Column("payment_terms", sa.String(length=120), nullable=True))
    op.add_column("customers", sa.Column("credit_limit", sa.Numeric(14, 2), nullable=True))
    op.add_column("customers", sa.Column("currency", sa.String(length=3), nullable=True))
    op.add_column("customers", sa.Column("billing_street", sa.String(length=255), nullable=True))
    op.add_column("customers", sa.Column("billing_city", sa.String(length=120), nullable=True))
    op.add_column("customers", sa.Column("billing_state", sa.String(length=120), nullable=True))
    op.add_column("customers", sa.Column("billing_country", sa.String(length=2), nullable=True))
    op.add_column("customers", sa.Column("billing_postal_code", sa.String(length=40), nullable=True))
    op.add_column("customers", sa.Column("website", sa.String(length=255), nullable=True))
    op.add_column("customers", sa.Column("industry", sa.String(length=160), nullable=True))
    op.add_column("customers", sa.Column("notes", sa.Text(), nullable=True))
    op.create_unique_constraint("uq_customers_company_code", "customers", ["company_id", "customer_code"])
    op.execute("UPDATE customers SET currency = 'USD' WHERE currency IS NULL")

    op.create_table(
        "customer_addresses",
        uuid_column(primary_key=True),
        uuid_column("company_id"),
        uuid_column("customer_id"),
        sa.Column("address_type", sa.String(length=80), nullable=False),
        sa.Column("street", sa.String(length=255), nullable=True),
        sa.Column("city", sa.String(length=120), nullable=True),
        sa.Column("state", sa.String(length=120), nullable=True),
        sa.Column("country", sa.String(length=2), nullable=True),
        sa.Column("postal_code", sa.String(length=40), nullable=True),
        sa.Column("is_default", sa.Boolean(), nullable=False, server_default=sa.false()),
        *audit_columns(),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_customer_addresses_company_id", "customer_addresses", ["company_id"])
    op.create_index("ix_customer_addresses_customer_id", "customer_addresses", ["customer_id"])


def downgrade() -> None:
    op.drop_index("ix_customer_addresses_customer_id", table_name="customer_addresses")
    op.drop_index("ix_customer_addresses_company_id", table_name="customer_addresses")
    op.drop_table("customer_addresses")
    op.drop_constraint("uq_customers_company_code", "customers", type_="unique")
    op.drop_column("customers", "notes")
    op.drop_column("customers", "industry")
    op.drop_column("customers", "website")
    op.drop_column("customers", "billing_postal_code")
    op.drop_column("customers", "billing_country")
    op.drop_column("customers", "billing_state")
    op.drop_column("customers", "billing_city")
    op.drop_column("customers", "billing_street")
    op.drop_column("customers", "currency")
    op.drop_column("customers", "credit_limit")
    op.drop_column("customers", "payment_terms")
    op.drop_column("customers", "tax_id")
    op.drop_column("customers", "primary_contact_phone")
    op.drop_column("customers", "primary_contact_email")
    op.drop_column("customers", "primary_contact_name")
    op.drop_column("customers", "customer_code")
