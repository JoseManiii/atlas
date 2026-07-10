"""drop product number sequence

Revision ID: 202607090034
Revises: 202607090033
Create Date: 2026-07-09 00:34:00.000000
"""

from collections.abc import Sequence

from alembic import op

revision: str = "202607090034"
down_revision: str | None = "202607090033"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("DROP SEQUENCE IF EXISTS product_number_seq")


def downgrade() -> None:
    op.execute("CREATE SEQUENCE IF NOT EXISTS product_number_seq")
