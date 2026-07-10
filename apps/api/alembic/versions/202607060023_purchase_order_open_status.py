"""purchase order open status

Revision ID: 202607060023
Revises: 202607060022
Create Date: 2026-07-06 00:23:00.000000
"""

from collections.abc import Sequence

from alembic import op

revision: str = "202607060023"
down_revision: str | None = "202607060022"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("UPDATE purchase_orders SET status = 'open' WHERE status IN ('draft', 'ordered')")


def downgrade() -> None:
    op.execute("UPDATE purchase_orders SET status = 'ordered' WHERE status = 'open'")
