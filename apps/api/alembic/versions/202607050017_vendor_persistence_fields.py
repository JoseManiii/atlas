"""vendor persistence fields

Revision ID: 202607050017
Revises: 202607050016
Create Date: 2026-07-05
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202607050017"
down_revision: str | None = "202607050016"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("vendors", sa.Column("contact_title", sa.String(length=160), nullable=True))
    op.add_column(
        "vendors",
        sa.Column("preferred_warehouse_id", sa.Uuid(), nullable=True),
    )
    op.create_foreign_key(
        "fk_vendors_preferred_warehouse_id",
        "vendors",
        "warehouses",
        ["preferred_warehouse_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint("fk_vendors_preferred_warehouse_id", "vendors", type_="foreignkey")
    op.drop_column("vendors", "preferred_warehouse_id")
    op.drop_column("vendors", "contact_title")
