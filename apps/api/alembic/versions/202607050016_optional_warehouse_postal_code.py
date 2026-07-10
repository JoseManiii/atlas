"""make warehouse postal code optional

Revision ID: 202607050016
Revises: 202607050015
Create Date: 2026-07-05
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202607050016"
down_revision: str | None = "202607050015"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "warehouses",
        "postal_code",
        existing_type=sa.String(length=40),
        nullable=True,
    )


def downgrade() -> None:
    op.alter_column(
        "warehouses",
        "postal_code",
        existing_type=sa.String(length=40),
        nullable=False,
    )
