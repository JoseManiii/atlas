from uuid import UUID, uuid4

from sqlalchemy import ForeignKey, String, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.mixins import TimestampMixin


class CompanyProfile(TimestampMixin, Base):
    __tablename__ = "company_profiles"
    __table_args__ = (
        UniqueConstraint("company_id", name="uq_company_profiles_company_id"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    company_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    company_name: Mapped[str] = mapped_column(String(255), nullable=False, default="Magic Supplies")
    legal_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(80), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    website: Mapped[str | None] = mapped_column(String(255), nullable=True)
    physical_street_address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    physical_city: Mapped[str | None] = mapped_column(String(120), nullable=True)
    physical_state: Mapped[str | None] = mapped_column(String(120), nullable=True)
    physical_zip_code: Mapped[str | None] = mapped_column(String(40), nullable=True)
    physical_country: Mapped[str | None] = mapped_column(String(120), nullable=True)
    postal_street_address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    postal_city: Mapped[str | None] = mapped_column(String(120), nullable=True)
    postal_state: Mapped[str | None] = mapped_column(String(120), nullable=True)
    postal_zip_code: Mapped[str | None] = mapped_column(String(40), nullable=True)
    postal_country: Mapped[str | None] = mapped_column(String(120), nullable=True)
    tax_id: Mapped[str | None] = mapped_column(String(80), nullable=True)

    company = relationship("Company")
