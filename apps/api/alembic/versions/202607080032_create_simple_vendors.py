"""create simple vendors

Revision ID: 202607080032
Revises: 202607080031
Create Date: 2026-07-08 00:32:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607080032"
down_revision: str | None = "202607080031"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(sa.schema.CreateSequence(sa.Sequence("vendor_number_seq")))
    op.create_table(
        "vendors",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("company_id", sa.Uuid(), nullable=False),
        sa.Column("vendor_number", sa.Integer(), nullable=False),
        sa.Column("vendor_id", sa.String(length=5), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("tax_id", sa.String(length=80), nullable=True),
        sa.Column("payment_terms", sa.String(length=40), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("contact_name", sa.String(length=160), nullable=True),
        sa.Column("phone", sa.String(length=80), nullable=True),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("street", sa.String(length=255), nullable=True),
        sa.Column("city", sa.String(length=120), nullable=True),
        sa.Column("state", sa.String(length=120), nullable=True),
        sa.Column("zip_code", sa.String(length=40), nullable=True),
        sa.Column("country", sa.String(length=120), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("company_id", "vendor_id", name="uq_vendors_company_vendor_id"),
        sa.UniqueConstraint("company_id", "vendor_number", name="uq_vendors_company_vendor_number"),
    )
    op.create_index("ix_vendors_company_id", "vendors", ["company_id"])
    op.create_index("ix_vendors_contact_name", "vendors", ["contact_name"])
    op.create_index("ix_vendors_name", "vendors", ["name"])
    op.create_index("ix_vendors_payment_terms", "vendors", ["payment_terms"])
    op.create_index("ix_vendors_status", "vendors", ["status"])


def downgrade() -> None:
    op.drop_index("ix_vendors_status", table_name="vendors")
    op.drop_index("ix_vendors_payment_terms", table_name="vendors")
    op.drop_index("ix_vendors_name", table_name="vendors")
    op.drop_index("ix_vendors_contact_name", table_name="vendors")
    op.drop_index("ix_vendors_company_id", table_name="vendors")
    op.drop_table("vendors")
    op.execute(sa.schema.DropSequence(sa.Sequence("vendor_number_seq")))
