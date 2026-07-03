from uuid import UUID, uuid4

from sqlalchemy import String, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.mixins import AuditMixin, CompanyScopedMixin, SoftDeleteMixin


class Customer(CompanyScopedMixin, AuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "customers"
    __table_args__ = (UniqueConstraint("company_id", "name", name="uq_customers_company_name"),)

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(80), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(80), nullable=True)

    company = relationship("Company", back_populates="customers")
    sales_orders = relationship("SalesOrder", back_populates="customer")
