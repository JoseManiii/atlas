"""vendor module spec fields

Revision ID: 202607080028
Revises: 202607080027
Create Date: 2026-07-08 00:28:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607080028"
down_revision: str | None = "202607080027"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("vendors", sa.Column("primary_contact_mobile", sa.String(length=80), nullable=True))
    op.add_column("vendors", sa.Column("vendor_type", sa.String(length=120), nullable=True))
    op.add_column(
        "vendors",
        sa.Column("preferred_vendor", sa.Boolean(), server_default=sa.false(), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("vendors", "preferred_vendor")
    op.drop_column("vendors", "vendor_type")
    op.drop_column("vendors", "primary_contact_mobile")
