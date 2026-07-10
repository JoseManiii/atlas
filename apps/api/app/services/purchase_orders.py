from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.inventory import Inventory, InventoryMovement
from app.models.product import Product
from app.models.purchase_order import (
    PurchaseOrder,
    PurchaseOrderLine,
    PurchaseOrderReceipt,
    PurchaseOrderReceiptLine,
)
from app.models.vendor import Vendor
from app.repositories.inventory import InventoryRepository
from app.repositories.purchase_orders import PurchaseOrderRepository
from app.schemas.purchase_order import (
    PurchaseOrderCreate,
    PurchaseOrderRead,
    PurchaseOrderReceive,
    PurchaseOrderUpdate,
)


class PurchaseOrderService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.purchase_orders = PurchaseOrderRepository(db)
        self.inventory = InventoryRepository(db)

    def list_purchase_orders(
        self,
        *,
        company_id: UUID,
        date_from,
        date_to,
        page: int,
        page_size: int,
        search: str | None = None,
        status: str | None = None,
    ) -> tuple[list[PurchaseOrderRead], int]:
        orders, total = self.purchase_orders.list(
            company_id=company_id,
            date_from=date_from,
            date_to=date_to,
            page=page,
            page_size=page_size,
            search=search,
            status=status,
        )
        return [serialize_purchase_order(order) for order in orders], total

    def get_purchase_order(self, *, company_id: UUID, purchase_order_id: UUID) -> PurchaseOrderRead:
        order = self._get_order(company_id=company_id, purchase_order_id=purchase_order_id)
        return serialize_purchase_order(order)

    def get_purchase_order_entity(
        self,
        *,
        company_id: UUID,
        purchase_order_id: UUID,
    ) -> PurchaseOrder:
        return self._get_order(company_id=company_id, purchase_order_id=purchase_order_id)

    def create_purchase_order(
        self,
        *,
        company_id: UUID,
        purchase_order_in: PurchaseOrderCreate,
    ) -> PurchaseOrderRead:
        vendor = self.db.get(Vendor, purchase_order_in.vendor_id)
        if vendor is None or vendor.company_id != company_id or vendor.status != "active":
            raise HTTPException(status_code=422, detail="Active vendor is required.")

        product_ids = [line.product_id for line in purchase_order_in.lines]
        products = {
            product.id: product
            for product in self.db.query(Product).filter(
                Product.company_id == company_id,
                Product.id.in_(product_ids),
                Product.status == "active",
            )
        }
        if len(products) != len(set(product_ids)):
            raise HTTPException(status_code=422, detail="All PO lines require active products.")

        po_number = self.purchase_orders.next_po_number(company_id)
        order = PurchaseOrder(
            company_id=company_id,
            po_number=po_number,
            po_id=f"PO-{po_number:05d}",
            vendor_id=vendor.id,
            order_date=purchase_order_in.order_date,
            status="open",
            notes=purchase_order_in.notes,
        )
        for index, line_in in enumerate(purchase_order_in.lines, start=1):
            order.lines.append(
                PurchaseOrderLine(
                    line_number=index,
                    product_id=line_in.product_id,
                    quantity_ordered=line_in.quantity_ordered,
                    quantity_received=Decimal("0"),
                    unit_cost=line_in.unit_cost,
                )
            )

        try:
            self.purchase_orders.create(order)
            self.db.commit()
            self.db.refresh(order)
            return self.get_purchase_order(company_id=company_id, purchase_order_id=order.id)
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=409,
                detail="PO number conflict. Please retry.",
            ) from exc

    def update_purchase_order(
        self,
        *,
        company_id: UUID,
        purchase_order_id: UUID,
        purchase_order_in: PurchaseOrderUpdate,
    ) -> PurchaseOrderRead:
        order = self._get_order(company_id=company_id, purchase_order_id=purchase_order_id)
        if order.status != "open" or any(line.quantity_received > 0 for line in order.lines):
            raise HTTPException(
                status_code=409,
                detail="Only Open purchase orders can be edited.",
            )

        vendor = self.db.get(Vendor, purchase_order_in.vendor_id)
        if vendor is None or vendor.company_id != company_id or vendor.status != "active":
            raise HTTPException(status_code=422, detail="Active vendor is required.")

        product_ids = [line.product_id for line in purchase_order_in.lines]
        products = {
            product.id: product
            for product in self.db.query(Product).filter(
                Product.company_id == company_id,
                Product.id.in_(product_ids),
                Product.status == "active",
            )
        }
        if len(products) != len(set(product_ids)):
            raise HTTPException(status_code=422, detail="All PO lines require active products.")

        order.vendor_id = vendor.id
        order.order_date = purchase_order_in.order_date
        order.notes = purchase_order_in.notes
        order.lines.clear()
        for index, line_in in enumerate(purchase_order_in.lines, start=1):
            order.lines.append(
                PurchaseOrderLine(
                    line_number=index,
                    product_id=line_in.product_id,
                    quantity_ordered=line_in.quantity_ordered,
                    quantity_received=Decimal("0"),
                    unit_cost=line_in.unit_cost,
                )
            )
        self.db.commit()
        return self.get_purchase_order(company_id=company_id, purchase_order_id=order.id)

    def receive_purchase_order(
        self,
        *,
        company_id: UUID,
        purchase_order_id: UUID,
        receive_in: PurchaseOrderReceive,
        user_id: UUID | None = None,
    ) -> PurchaseOrderRead:
        order = self._get_order(company_id=company_id, purchase_order_id=purchase_order_id)
        if order.status in {"cancelled", "received"}:
            raise HTTPException(status_code=409, detail="This PO cannot receive more products.")

        line_map = {line.id: line for line in order.lines}
        validated_lines = []
        for receive_line in receive_in.lines:
            line = line_map.get(receive_line.line_id)
            if line is None:
                raise HTTPException(
                    status_code=422,
                    detail="Receive line does not belong to this PO.",
                )
            remaining = line.quantity_ordered - line.quantity_received
            if receive_line.quantity_received > remaining:
                raise HTTPException(
                    status_code=422,
                    detail="Cannot receive more than the remaining quantity.",
                )
            validated_lines.append(
                (line, receive_line.quantity_received, receive_line.received_unit_cost)
            )

        now = datetime.now(UTC)
        receipt = PurchaseOrderReceipt(
            purchase_order_id=order.id,
            vendor_invoice_number=receive_in.vendor_invoice_number,
            received_date=now,
            received_by_user_id=user_id,
        )
        self.db.add(receipt)
        for line, quantity_received, received_unit_cost in validated_lines:
            line.quantity_received += quantity_received
            receipt_line = PurchaseOrderReceiptLine(
                purchase_order_line_id=line.id,
                product_id=line.product_id,
                quantity_received=quantity_received,
                received_unit_cost=received_unit_cost,
            )
            receipt.lines.append(receipt_line)
            self.db.flush()

            inventory = self.inventory.get_for_product(
                company_id=company_id,
                product_id=line.product_id,
            )
            if inventory is None:
                inventory = Inventory(
                    company_id=company_id,
                    product_id=line.product_id,
                    quantity_on_hand=Decimal("0"),
                    average_unit_cost=Decimal("0"),
                )
                self.db.add(inventory)
                self.db.flush()

            current_quantity = inventory.quantity_on_hand
            current_value = current_quantity * inventory.average_unit_cost
            receipt_value = quantity_received * received_unit_cost
            new_quantity = current_quantity + quantity_received
            new_average_unit_cost = Decimal("0")
            if new_quantity > 0:
                new_average_unit_cost = ((current_value + receipt_value) / new_quantity).quantize(
                    Decimal("0.0001")
                )

            inventory.quantity_on_hand = new_quantity
            inventory.average_unit_cost = new_average_unit_cost
            inventory.last_received_date = now
            inventory.last_purchase_order_id = order.id
            self.db.add(
                InventoryMovement(
                    company_id=company_id,
                    inventory_id=inventory.id,
                    product_id=line.product_id,
                    purchase_order_id=order.id,
                    receipt_line_id=receipt_line.id,
                    movement_type="po_receipt",
                    vendor_invoice_number=receive_in.vendor_invoice_number,
                    quantity_change=quantity_received,
                    received_unit_cost=received_unit_cost,
                    average_unit_cost_after=new_average_unit_cost,
                    occurred_at=now,
                )
            )

        order.status = calculated_status(order)
        self.db.commit()
        return self.get_purchase_order(company_id=company_id, purchase_order_id=order.id)

    def close_purchase_order(
        self,
        *,
        company_id: UUID,
        purchase_order_id: UUID,
    ) -> PurchaseOrderRead:
        order = self._get_order(company_id=company_id, purchase_order_id=purchase_order_id)
        if order.status not in {"open", "partially_received"}:
            raise HTTPException(
                status_code=409,
                detail="Only open or partially received POs can be closed.",
            )
        order.status = "received"
        self.db.commit()
        return self.get_purchase_order(company_id=company_id, purchase_order_id=order.id)

    def cancel_purchase_order(
        self,
        *,
        company_id: UUID,
        purchase_order_id: UUID,
    ) -> PurchaseOrderRead:
        order = self._get_order(company_id=company_id, purchase_order_id=purchase_order_id)
        if any(line.quantity_received > 0 for line in order.lines):
            raise HTTPException(
                status_code=409,
                detail="POs with received quantities cannot be cancelled.",
            )
        if order.status == "received":
            raise HTTPException(status_code=409, detail="Received POs cannot be cancelled.")
        order.status = "cancelled"
        self.db.commit()
        return self.get_purchase_order(company_id=company_id, purchase_order_id=order.id)

    def _get_order(self, *, company_id: UUID, purchase_order_id: UUID) -> PurchaseOrder:
        order = self.purchase_orders.get(purchase_order_id)
        if order is None or order.company_id != company_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Purchase Order not found",
            )
        return order


def calculated_status(order: PurchaseOrder) -> str:
    total_ordered = sum((line.quantity_ordered for line in order.lines), Decimal("0"))
    total_received = sum((line.quantity_received for line in order.lines), Decimal("0"))
    if total_received == 0:
        return "open"
    if total_received >= total_ordered:
        return "received"
    return "partially_received"


def serialize_purchase_order(order: PurchaseOrder) -> PurchaseOrderRead:
    total = Decimal("0")
    quantity_ordered = Decimal("0")
    quantity_received = Decimal("0")
    lines = []
    receiving_history = []
    for line in order.lines:
        line_total = line.quantity_ordered * line.unit_cost
        total += line_total
        quantity_ordered += line.quantity_ordered
        quantity_received += line.quantity_received
        lines.append(
            {
                "id": line.id,
                "line_number": line.line_number,
                "product_id": line.product_id,
                "product_name": line.product.name,
                "sku": line.product.sku,
                "quantity_ordered": line.quantity_ordered,
                "quantity_received": line.quantity_received,
                "unit_cost": line.unit_cost,
                "line_total": line_total,
            }
        )

    for receipt in order.receipts:
        receiving_history.append(
            {
                "id": receipt.id,
                "vendor_invoice_number": receipt.vendor_invoice_number,
                "received_date": receipt.received_date,
                "received_by_user_id": receipt.received_by_user_id,
                "lines": [
                    {
                        "id": receipt_line.id,
                        "product_id": receipt_line.product_id,
                        "product_name": receipt_line.product.name,
                        "sku": receipt_line.product.sku,
                        "quantity_received": receipt_line.quantity_received,
                        "received_unit_cost": receipt_line.received_unit_cost,
                        "line_total": (
                            receipt_line.quantity_received * receipt_line.received_unit_cost
                        ).quantize(
                            Decimal("0.01")
                        ),
                    }
                    for receipt_line in receipt.lines
                ],
            }
        )

    fulfillment = 0
    if quantity_ordered > 0:
        fulfillment = int((quantity_received / quantity_ordered * 100).quantize(Decimal("1")))

    return PurchaseOrderRead(
        id=order.id,
        company_id=order.company_id,
        po_number=order.po_number,
        po_id=order.po_id,
        vendor_id=order.vendor_id,
        vendor_name=order.vendor.name,
        order_date=order.order_date,
        status=order.status,
        notes=order.notes,
        lines=lines,
        receiving_history=receiving_history,
        total=total,
        quantity_ordered=quantity_ordered,
        quantity_received=quantity_received,
        received_progress=(
            f"{format_quantity(quantity_received)} / {format_quantity(quantity_ordered)}"
        ),
        fulfillment_percent=fulfillment,
        created_at=order.created_at,
        updated_at=order.updated_at,
    )


def format_quantity(value: Decimal) -> str:
    normalized = value.normalize()
    if normalized == normalized.to_integral():
        return str(normalized.quantize(Decimal("1")))
    return str(normalized)
