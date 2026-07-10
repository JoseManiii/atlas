from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, model_validator

PurchaseOrderStatus = Literal["open", "partially_received", "received", "cancelled"]


class PurchaseOrderLineCreate(BaseModel):
    product_id: UUID
    quantity_ordered: Decimal = Field(gt=0)
    unit_cost: Decimal = Field(ge=0)


class PurchaseOrderCreate(BaseModel):
    vendor_id: UUID
    order_date: date
    notes: str | None = None
    lines: list[PurchaseOrderLineCreate] = Field(min_length=1)


class PurchaseOrderUpdate(BaseModel):
    vendor_id: UUID
    order_date: date
    notes: str | None = None
    lines: list[PurchaseOrderLineCreate] = Field(min_length=1)


class PurchaseOrderReceiveLine(BaseModel):
    line_id: UUID
    quantity_received: Decimal = Field(gt=0)
    received_unit_cost: Decimal = Field(ge=0)


class PurchaseOrderReceive(BaseModel):
    vendor_invoice_number: str = Field(min_length=1, max_length=120)
    lines: list[PurchaseOrderReceiveLine] = Field(min_length=1)

    @field_validator("vendor_invoice_number", mode="before")
    @classmethod
    def trim_vendor_invoice_number(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value


class PurchaseOrderLineRead(BaseModel):
    id: UUID
    line_number: int
    product_id: UUID
    product_name: str
    sku: str
    quantity_ordered: Decimal
    quantity_received: Decimal
    unit_cost: Decimal
    line_total: Decimal


class PurchaseOrderReceiptLineRead(BaseModel):
    id: UUID
    product_id: UUID
    product_name: str
    sku: str
    quantity_received: Decimal
    received_unit_cost: Decimal
    line_total: Decimal


class PurchaseOrderReceiptRead(BaseModel):
    id: UUID
    vendor_invoice_number: str
    received_date: datetime
    received_by_user_id: UUID | None
    lines: list[PurchaseOrderReceiptLineRead]


class PurchaseOrderRead(BaseModel):
    id: UUID
    company_id: UUID
    po_number: int
    po_id: str
    vendor_id: UUID
    vendor_name: str
    order_date: date
    status: PurchaseOrderStatus
    notes: str | None
    lines: list[PurchaseOrderLineRead]
    receiving_history: list[PurchaseOrderReceiptRead]
    total: Decimal
    quantity_ordered: Decimal
    quantity_received: Decimal
    received_progress: str
    fulfillment_percent: int
    created_at: datetime
    updated_at: datetime


class PurchaseOrderPage(BaseModel):
    items: list[PurchaseOrderRead]
    page: int
    page_size: int
    total: int


class PurchaseOrderClose(BaseModel):
    confirm: bool

    @model_validator(mode="after")
    def validate_confirmed(self) -> "PurchaseOrderClose":
        if not self.confirm:
            raise ValueError("Close confirmation is required.")
        return self
