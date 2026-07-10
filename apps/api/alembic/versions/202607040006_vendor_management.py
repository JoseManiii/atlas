"""vendor management

Revision ID: 202607040006
Revises: 202607030005
Create Date: 2026-07-04
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202607040006"
down_revision: str | None = "202607030005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("vendors", sa.Column("vendor_code", sa.String(length=80), nullable=True))
    op.add_column(
        "vendors",
        sa.Column("primary_contact_name", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "vendors",
        sa.Column("primary_contact_email", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "vendors",
        sa.Column("primary_contact_phone", sa.String(length=80), nullable=True),
    )
    op.add_column("vendors", sa.Column("address", sa.Text(), nullable=True))
    op.add_column("vendors", sa.Column("payment_terms", sa.String(length=120), nullable=True))
    op.add_column("vendors", sa.Column("default_lead_time_days", sa.Integer(), nullable=True))
    op.add_column("vendors", sa.Column("notes", sa.Text(), nullable=True))
    op.create_unique_constraint("uq_vendors_company_code", "vendors", ["company_id", "vendor_code"])


def downgrade() -> None:
    op.drop_constraint("uq_vendors_company_code", "vendors", type_="unique")
    op.drop_column("vendors", "notes")
    op.drop_column("vendors", "default_lead_time_days")
    op.drop_column("vendors", "payment_terms")
    op.drop_column("vendors", "address")
    op.drop_column("vendors", "primary_contact_phone")
    op.drop_column("vendors", "primary_contact_email")
    op.drop_column("vendors", "primary_contact_name")
    op.drop_column("vendors", "vendor_code")
