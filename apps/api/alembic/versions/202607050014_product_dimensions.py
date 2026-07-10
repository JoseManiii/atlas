"""add product dimensions

Revision ID: 202607050014
Revises: 202607050013
Create Date: 2026-07-05
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202607050014"
down_revision: str | None = "202607050013"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("products", sa.Column("weight", sa.Numeric(12, 2), nullable=True))
    op.add_column("products", sa.Column("length", sa.Numeric(12, 2), nullable=True))
    op.add_column("products", sa.Column("width", sa.Numeric(12, 2), nullable=True))
    op.add_column("products", sa.Column("height", sa.Numeric(12, 2), nullable=True))


def downgrade() -> None:
    op.drop_column("products", "height")
    op.drop_column("products", "width")
    op.drop_column("products", "length")
    op.drop_column("products", "weight")
