"""receiving traceability and document metadata

Revision ID: 202607060022
Revises: 202607050021
Create Date: 2026-07-06 00:22:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607060022"
down_revision: str | None = "202607050021"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("inventory_movements", sa.Column("uom", sa.String(length=40), nullable=True))
    op.add_column(
        "inventory_movements",
        sa.Column("vendor_invoice_number", sa.String(length=120), nullable=True),
    )
    op.add_column("documents", sa.Column("size_bytes", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("documents", "size_bytes")
    op.drop_column("inventory_movements", "vendor_invoice_number")
    op.drop_column("inventory_movements", "uom")
