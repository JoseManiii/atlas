"""Split company profile postal and physical addresses

Revision ID: 202607090042
Revises: 202607090041
Create Date: 2026-07-09 00:42:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "202607090042"
down_revision: str | None = "202607090041"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "company_profiles",
        sa.Column("physical_street_address", sa.String(length=255), nullable=True),
    )
    op.add_column("company_profiles", sa.Column("physical_city", sa.String(length=120), nullable=True))
    op.add_column("company_profiles", sa.Column("physical_state", sa.String(length=120), nullable=True))
    op.add_column(
        "company_profiles",
        sa.Column("physical_zip_code", sa.String(length=40), nullable=True),
    )
    op.add_column("company_profiles", sa.Column("physical_country", sa.String(length=120), nullable=True))
    op.add_column(
        "company_profiles",
        sa.Column("postal_street_address", sa.String(length=255), nullable=True),
    )
    op.add_column("company_profiles", sa.Column("postal_city", sa.String(length=120), nullable=True))
    op.add_column("company_profiles", sa.Column("postal_state", sa.String(length=120), nullable=True))
    op.add_column("company_profiles", sa.Column("postal_zip_code", sa.String(length=40), nullable=True))
    op.add_column("company_profiles", sa.Column("postal_country", sa.String(length=120), nullable=True))

    op.execute(
        """
        UPDATE company_profiles
        SET
            physical_street_address = street_address,
            physical_city = city,
            physical_state = state,
            physical_zip_code = zip_code,
            physical_country = country
        """
    )

    op.drop_column("company_profiles", "country")
    op.drop_column("company_profiles", "zip_code")
    op.drop_column("company_profiles", "state")
    op.drop_column("company_profiles", "city")
    op.drop_column("company_profiles", "street_address")


def downgrade() -> None:
    op.add_column("company_profiles", sa.Column("street_address", sa.String(length=255), nullable=True))
    op.add_column("company_profiles", sa.Column("city", sa.String(length=120), nullable=True))
    op.add_column("company_profiles", sa.Column("state", sa.String(length=120), nullable=True))
    op.add_column("company_profiles", sa.Column("zip_code", sa.String(length=40), nullable=True))
    op.add_column("company_profiles", sa.Column("country", sa.String(length=120), nullable=True))

    op.execute(
        """
        UPDATE company_profiles
        SET
            street_address = physical_street_address,
            city = physical_city,
            state = physical_state,
            zip_code = physical_zip_code,
            country = physical_country
        """
    )

    op.drop_column("company_profiles", "postal_country")
    op.drop_column("company_profiles", "postal_zip_code")
    op.drop_column("company_profiles", "postal_state")
    op.drop_column("company_profiles", "postal_city")
    op.drop_column("company_profiles", "postal_street_address")
    op.drop_column("company_profiles", "physical_country")
    op.drop_column("company_profiles", "physical_zip_code")
    op.drop_column("company_profiles", "physical_state")
    op.drop_column("company_profiles", "physical_city")
    op.drop_column("company_profiles", "physical_street_address")
