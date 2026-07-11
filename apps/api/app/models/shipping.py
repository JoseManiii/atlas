from datetime import date
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import ForeignKey, Integer, Numeric, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.mixins import TimestampMixin


class ShippingRoute(TimestampMixin, Base):
    __tablename__ = "shipping_routes"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    company_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    route_name: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    route_date: Mapped[date] = mapped_column(nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="open", index=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    company = relationship("Company")
    assignments = relationship(
        "ShippingRouteAssignment",
        back_populates="route",
        cascade="all, delete-orphan",
        order_by="ShippingRouteAssignment.sequence",
    )


class ShippingRouteAssignment(TimestampMixin, Base):
    __tablename__ = "shipping_route_assignments"
    __table_args__ = (
        UniqueConstraint("route_id", "sales_order_id", name="uq_shipping_route_sales_order"),
        UniqueConstraint("sales_order_id", name="uq_shipping_assignment_sales_order"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    company_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    route_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("shipping_routes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sales_order_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("sales_orders.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    sequence: Mapped[int] = mapped_column(Integer, nullable=False)
    assigned_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)

    company = relationship("Company")
    route = relationship("ShippingRoute", back_populates="assignments")
    sales_order = relationship("SalesOrder")
