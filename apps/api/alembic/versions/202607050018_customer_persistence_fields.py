"""customer persistence fields

Revision ID: 202607050018
Revises: 202607050017
Create Date: 2026-07-05
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202607050018"
down_revision: str | None = "202607050017"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("customers", sa.Column("contact_title", sa.String(length=160), nullable=True))


def downgrade() -> None:
    op.drop_column("customers", "contact_title")
