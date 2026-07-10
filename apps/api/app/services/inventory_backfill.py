import logging
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, selectinload

from app.models.inventory import Inventory, InventoryMovement
from app.models.purchase_order import (
    PurchaseOrder,
    PurchaseOrderLine,
    PurchaseOrderReceipt,
    PurchaseOrderReceiptLine,
)

logger = logging.getLogger(__name__)
NOT_RECORDED = "Not recorded"


@dataclass(frozen=True)
class InventoryBackfillStats:
    po_lines_scanned: int
    received_lines_found: int
    receipt_events_found: int
    fallback_events_created: int
    inventory_records_rebuilt: int
    movement_records_created: int


@dataclass(frozen=True)
class InventoryBackfillEvent:
    company_id: UUID
    product_id: UUID
    purchase_order_id: UUID
    purchase_order_line_id: UUID
    receipt_line_id: UUID | None
    vendor_invoice_number: str
    occurred_at: datetime
    quantity_received: Decimal
    received_unit_cost: Decimal


def rebuild_purchase_receipt_inventory(
    db: Session,
    *,
    company_id: UUID | None = None,
) -> InventoryBackfillStats:
    po_lines = _received_po_lines(db, company_id=company_id)
    events = _backfill_events(db, po_lines=po_lines)
    affected_keys = {
        (event.company_id, event.product_id)
        for event in events
    }
    if not affected_keys:
        stats = InventoryBackfillStats(
            po_lines_scanned=len(po_lines),
            received_lines_found=0,
            receipt_events_found=0,
            fallback_events_created=0,
            inventory_records_rebuilt=0,
            movement_records_created=0,
        )
        _log_backfill_stats(stats)
        return stats

    affected_company_ids = {key[0] for key in affected_keys}
    affected_product_ids = {key[1] for key in affected_keys}

    delete_statement = delete(InventoryMovement).where(
        InventoryMovement.movement_type == "po_receipt",
        InventoryMovement.company_id.in_(list(affected_company_ids)),
        InventoryMovement.product_id.in_(list(affected_product_ids)),
    )
    db.execute(delete_statement)

    inventories = {
        (inventory.company_id, inventory.product_id): inventory
        for inventory in db.scalars(
            select(Inventory).where(
                Inventory.company_id.in_(list(affected_company_ids)),
                Inventory.product_id.in_(list(affected_product_ids)),
            )
        )
    }

    for key in affected_keys:
        inventory = inventories.get(key)
        if inventory is None:
            inventory = Inventory(
                company_id=key[0],
                product_id=key[1],
                quantity_on_hand=Decimal("0"),
                average_unit_cost=Decimal("0"),
            )
            db.add(inventory)
            inventories[key] = inventory
        inventory.quantity_on_hand = Decimal("0")
        inventory.average_unit_cost = Decimal("0")
        inventory.last_received_date = None
        inventory.last_purchase_order_id = None

    db.flush()

    for event in events:
        key = (event.company_id, event.product_id)
        inventory = inventories[key]
        quantity_received = event.quantity_received
        received_unit_cost = event.received_unit_cost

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
        inventory.last_received_date = event.occurred_at
        inventory.last_purchase_order_id = event.purchase_order_id
        db.add(
            InventoryMovement(
                company_id=event.company_id,
                inventory_id=inventory.id,
                product_id=event.product_id,
                purchase_order_id=event.purchase_order_id,
                receipt_line_id=event.receipt_line_id,
                movement_type="po_receipt",
                vendor_invoice_number=event.vendor_invoice_number,
                quantity_change=quantity_received,
                received_unit_cost=received_unit_cost,
                average_unit_cost_after=new_average_unit_cost,
                occurred_at=event.occurred_at,
            )
        )
    stats = InventoryBackfillStats(
        po_lines_scanned=len(po_lines),
        received_lines_found=sum(1 for po_line in po_lines if po_line.quantity_received > 0),
        receipt_events_found=sum(1 for event in events if event.receipt_line_id is not None),
        fallback_events_created=sum(1 for event in events if event.receipt_line_id is None),
        inventory_records_rebuilt=len(affected_keys),
        movement_records_created=len(events),
    )
    _log_backfill_stats(stats)
    return stats


def _received_po_lines(
    db: Session,
    *,
    company_id: UUID | None = None,
) -> list[PurchaseOrderLine]:
    statement = (
        select(PurchaseOrderLine)
        .join(PurchaseOrderLine.purchase_order)
        .join(PurchaseOrderLine.product)
        .where(PurchaseOrderLine.quantity_received > 0)
        .options(
            selectinload(PurchaseOrderLine.product),
            selectinload(PurchaseOrderLine.purchase_order),
        )
        .order_by(
            PurchaseOrder.order_date,
            PurchaseOrderLine.created_at,
            PurchaseOrderLine.id,
        )
    )
    if company_id is not None:
        statement = statement.where(PurchaseOrder.company_id == company_id)
    return list(db.scalars(statement))


def _receipt_lines_for_po_lines(
    db: Session,
    *,
    po_line_ids: list[UUID],
) -> list[PurchaseOrderReceiptLine]:
    if not po_line_ids:
        return []
    return list(
        db.scalars(
            select(PurchaseOrderReceiptLine)
            .join(PurchaseOrderReceiptLine.receipt)
            .join(PurchaseOrderReceipt.purchase_order)
            .join(PurchaseOrderReceiptLine.purchase_order_line)
            .options(
                selectinload(PurchaseOrderReceiptLine.receipt).selectinload(
                    PurchaseOrderReceipt.purchase_order
                ),
                selectinload(PurchaseOrderReceiptLine.purchase_order_line).selectinload(
                    PurchaseOrderLine.product
                ),
            )
            .where(PurchaseOrderReceiptLine.purchase_order_line_id.in_(po_line_ids))
            .order_by(
                PurchaseOrderReceipt.received_date,
                PurchaseOrderReceiptLine.created_at,
                PurchaseOrderReceiptLine.id,
            )
        )
    )


def _backfill_events(
    db: Session,
    *,
    po_lines: list[PurchaseOrderLine],
) -> list[InventoryBackfillEvent]:
    po_line_map = {po_line.id: po_line for po_line in po_lines}
    receipt_lines = _receipt_lines_for_po_lines(db, po_line_ids=list(po_line_map))
    received_by_line = {po_line.id: Decimal("0") for po_line in po_lines}
    events: list[InventoryBackfillEvent] = []

    for receipt_line in receipt_lines:
        po_line = po_line_map.get(receipt_line.purchase_order_line_id)
        if po_line is None:
            continue
        quantity_received = min(
            receipt_line.quantity_received,
            max(Decimal("0"), po_line.quantity_received - received_by_line[po_line.id]),
        )
        if quantity_received <= 0:
            continue
        received_by_line[po_line.id] += quantity_received
        events.append(
            InventoryBackfillEvent(
                company_id=po_line.purchase_order.company_id,
                product_id=po_line.product_id,
                purchase_order_id=po_line.purchase_order_id,
                purchase_order_line_id=po_line.id,
                receipt_line_id=receipt_line.id,
                vendor_invoice_number=receipt_line.receipt.vendor_invoice_number or NOT_RECORDED,
                occurred_at=receipt_line.receipt.received_date,
                quantity_received=quantity_received,
                received_unit_cost=_received_unit_cost(
                    receipt_line=receipt_line,
                    po_line=po_line,
                ),
            )
        )

    for po_line in po_lines:
        remaining_quantity = po_line.quantity_received - received_by_line[po_line.id]
        if remaining_quantity <= 0:
            continue
        events.append(
            InventoryBackfillEvent(
                company_id=po_line.purchase_order.company_id,
                product_id=po_line.product_id,
                purchase_order_id=po_line.purchase_order_id,
                purchase_order_line_id=po_line.id,
                receipt_line_id=None,
                vendor_invoice_number=NOT_RECORDED,
                occurred_at=po_line.updated_at
                or po_line.created_at
                or po_line.purchase_order.updated_at
                or po_line.purchase_order.created_at,
                quantity_received=remaining_quantity,
                received_unit_cost=_fallback_unit_cost(po_line),
            )
        )

    return sorted(
        events,
        key=lambda event: (
            event.occurred_at,
            str(event.purchase_order_id),
            str(event.purchase_order_line_id),
            str(event.receipt_line_id or ""),
        ),
    )


def _received_unit_cost(
    *,
    receipt_line: PurchaseOrderReceiptLine,
    po_line: PurchaseOrderLine,
) -> Decimal:
    if receipt_line.received_unit_cost > 0:
        return receipt_line.received_unit_cost
    return _fallback_unit_cost(po_line)


def _fallback_unit_cost(po_line: PurchaseOrderLine) -> Decimal:
    if po_line.unit_cost > 0:
        return po_line.unit_cost
    if po_line.product.cost is not None:
        return po_line.product.cost
    return Decimal("0")


def _log_backfill_stats(stats: InventoryBackfillStats) -> None:
    logger.info(
        "Inventory PO receipt backfill scanned %s PO lines, found %s received lines, "
        "used %s receipt events, created %s fallback events, rebuilt %s inventory records, "
        "and created %s movement records.",
        stats.po_lines_scanned,
        stats.received_lines_found,
        stats.receipt_events_found,
        stats.fallback_events_created,
        stats.inventory_records_rebuilt,
        stats.movement_records_created,
    )
