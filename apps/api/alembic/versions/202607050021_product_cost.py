"""product cost

Revision ID: 202607050021
Revises: 202607050020
Create Date: 2026-07-05 00:21:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607050021"
down_revision: str | None = "202607050020"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("products", sa.Column("cost", sa.Numeric(12, 2), nullable=True))


def downgrade() -> None:
    op.drop_column("products", "cost")
