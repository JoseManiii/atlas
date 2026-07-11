from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

ShippingRouteStatus = Literal["open", "closed", "cancelled"]


class ShippingSalesOrderRead(BaseModel):
    id: UUID
    customer_id: UUID
    sales_order_id: str
    customer_name: str
    customer_po_number: str | None
    order_date: date
    total: Decimal
    profit: Decimal
    margin_percent: Decimal
    sequence: int | None = None


class ShippingRouteCreate(BaseModel):
    route_name: str = Field(min_length=1, max_length=160)
    route_date: date
    status: ShippingRouteStatus = "open"
    notes: str | None = None

    @field_validator("route_name", mode="before")
    @classmethod
    def trim_route_name(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("notes", mode="before")
    @classmethod
    def trim_optional_strings(cls, value: object) -> object:
        if isinstance(value, str):
            stripped = value.strip()
            return stripped or None
        return value


class ShippingRouteUpdate(ShippingRouteCreate):
    pass


class ShippingRouteSummary(BaseModel):
    id: UUID
    company_id: UUID
    route_name: str
    route_date: date
    status: ShippingRouteStatus
    notes: str | None
    assigned_order_count: int
    customers_in_route: int
    total_route_value: Decimal
    total_route_profit: Decimal
    created_at: datetime
    updated_at: datetime


class ShippingRouteDetail(ShippingRouteSummary):
    sales_orders: list[ShippingSalesOrderRead]


class ShippingRoutePage(BaseModel):
    items: list[ShippingRouteSummary]
    page: int
    page_size: int
    total: int


class ShippingUnassignedSalesOrderPage(BaseModel):
    items: list[ShippingSalesOrderRead]
    page: int
    page_size: int
    total: int


class ShippingRouteAssign(BaseModel):
    sales_order_ids: list[UUID] = Field(min_length=1)


class ShippingRouteReorder(BaseModel):
    sales_order_ids: list[UUID] = Field(min_length=1)
