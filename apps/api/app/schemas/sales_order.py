from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

SalesOrderStatus = Literal["open", "assigned_to_route", "invoiced", "cancelled"]


class SalesOrderLineCreate(BaseModel):
    product_id: UUID
    quantity_ordered: Decimal = Field(gt=0)
    sales_price: Decimal = Field(ge=0)


class SalesOrderCreate(BaseModel):
    customer_id: UUID
    customer_po_number: str | None = Field(default=None, max_length=120)
    order_date: date
    notes: str | None = None
    lines: list[SalesOrderLineCreate] = Field(min_length=1)

    @field_validator("customer_po_number", "notes", mode="before")
    @classmethod
    def trim_optional_strings(cls, value: object) -> object:
        if isinstance(value, str):
            stripped = value.strip()
            return stripped or None
        return value


class SalesOrderUpdate(SalesOrderCreate):
    pass


class SalesOrderLineRead(BaseModel):
    id: UUID
    line_number: int
    product_id: UUID
    product_name: str
    sku: str
    unit_type: str
    quantity_ordered: Decimal
    sales_price: Decimal
    average_unit_cost: Decimal
    line_cost: Decimal
    line_profit: Decimal
    line_total: Decimal


class SalesOrderRead(BaseModel):
    id: UUID
    company_id: UUID
    sales_order_number: int
    sales_order_id: str
    customer_id: UUID
    customer_name: str
    customer_po_number: str | None
    order_date: date
    status: SalesOrderStatus
    notes: str | None
    lines: list[SalesOrderLineRead]
    total: Decimal
    estimated_cost: Decimal
    profit: Decimal
    margin_percent: Decimal
    created_at: datetime
    updated_at: datetime


class SalesOrderPage(BaseModel):
    items: list[SalesOrderRead]
    page: int
    page_size: int
    total: int
