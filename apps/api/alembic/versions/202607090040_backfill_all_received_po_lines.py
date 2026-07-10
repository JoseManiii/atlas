"""backfill all received po lines

Revision ID: 202607090040
Revises: 202607090039
Create Date: 2026-07-09 00:40:00.000000
"""

from collections.abc import Sequence
from decimal import Decimal
from uuid import uuid4

import sqlalchemy as sa
from alembic import op

revision: str = "202607090040"
down_revision: str | None = "202607090039"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

NOT_RECORDED = "Not recorded"


def upgrade() -> None:
    _rebuild_po_receipt_inventory()


def downgrade() -> None:
    # Data backfill is intentionally not reversed.
    pass


def _rebuild_po_receipt_inventory() -> None:
    connection = op.get_bind()
    po_lines = list(_po_lines(connection))
    receipt_lines = list(_receipt_lines(connection))
    po_line_map = {row["purchase_order_line_id"]: row for row in po_lines}
    received_by_line = {
        row["purchase_order_line_id"]: Decimal("0")
        for row in po_lines
    }
    events = []

    for row in receipt_lines:
        po_line = po_line_map.get(row["purchase_order_line_id"])
        if po_line is None:
            continue
        available_quantity = po_line["quantity_received"] - received_by_line[row["purchase_order_line_id"]]
        quantity_received = min(row["quantity_received"], max(Decimal("0"), available_quantity))
        if quantity_received <= 0:
            continue
        received_by_line[row["purchase_order_line_id"]] += quantity_received
        events.append(
            {
                "company_id": po_line["company_id"],
                "product_id": po_line["product_id"],
                "purchase_order_id": po_line["purchase_order_id"],
                "purchase_order_line_id": row["purchase_order_line_id"],
                "receipt_line_id": row["receipt_line_id"],
                "vendor_invoice_number": row["vendor_invoice_number"] or NOT_RECORDED,
                "occurred_at": row["received_date"],
                "quantity_received": quantity_received,
                "received_unit_cost": _unit_cost(
                    row["received_unit_cost"],
                    po_line["unit_cost"],
                    po_line["product_cost"],
                ),
            }
        )

    for po_line in po_lines:
        remaining_quantity = (
            po_line["quantity_received"] - received_by_line[po_line["purchase_order_line_id"]]
        )
        if remaining_quantity <= 0:
            continue
        events.append(
            {
                "company_id": po_line["company_id"],
                "product_id": po_line["product_id"],
                "purchase_order_id": po_line["purchase_order_id"],
                "purchase_order_line_id": po_line["purchase_order_line_id"],
                "receipt_line_id": None,
                "vendor_invoice_number": NOT_RECORDED,
                "occurred_at": po_line["occurred_at"],
                "quantity_received": remaining_quantity,
                "received_unit_cost": _unit_cost(
                    Decimal("0"),
                    po_line["unit_cost"],
                    po_line["product_cost"],
                ),
            }
        )

    events.sort(
        key=lambda event: (
            event["occurred_at"],
            str(event["purchase_order_id"]),
            str(event["purchase_order_line_id"]),
            str(event["receipt_line_id"] or ""),
        )
    )
    if not events:
        print(
            "Inventory PO receipt backfill scanned 0 received PO lines, "
            "created 0 movements."
        )
        return

    affected_company_ids = {event["company_id"] for event in events}
    affected_product_ids = {event["product_id"] for event in events}

    connection.execute(
        sa.text(
            """
            DELETE FROM inventory_movements
            WHERE movement_type = 'po_receipt'
              AND company_id = ANY(:company_ids)
              AND product_id = ANY(:product_ids)
            """
        ),
        {
            "company_ids": list(affected_company_ids),
            "product_ids": list(affected_product_ids),
        },
    )

    inventory_rows = _inventory_rows(
        connection,
        company_ids=affected_company_ids,
        product_ids=affected_product_ids,
    )
    for key in {(event["company_id"], event["product_id"]) for event in events}:
        inventory_id = inventory_rows.get(key)
        if inventory_id is None:
            inventory_id = uuid4()
            inventory_rows[key] = inventory_id
            connection.execute(
                sa.text(
                    """
                    INSERT INTO inventory (
                        id,
                        company_id,
                        product_id,
                        quantity_on_hand,
                        average_unit_cost,
                        last_received_date,
                        last_purchase_order_id
                    )
                    VALUES (:id, :company_id, :product_id, 0, 0, NULL, NULL)
                    """
                ),
                {
                    "id": inventory_id,
                    "company_id": key[0],
                    "product_id": key[1],
                },
            )
        else:
            connection.execute(
                sa.text(
                    """
                    UPDATE inventory
                    SET
                        quantity_on_hand = 0,
                        average_unit_cost = 0,
                        last_received_date = NULL,
                        last_purchase_order_id = NULL
                    WHERE id = :id
                    """
                ),
                {"id": inventory_id},
            )

    state: dict[tuple[object, object], tuple[Decimal, Decimal]] = {}
    for event in events:
        key = (event["company_id"], event["product_id"])
        inventory_id = inventory_rows[key]
        current_quantity, current_average_cost = state.get(key, (Decimal("0"), Decimal("0")))
        quantity_received = event["quantity_received"]
        received_unit_cost = event["received_unit_cost"]
        current_value = current_quantity * current_average_cost
        receipt_value = quantity_received * received_unit_cost
        new_quantity = current_quantity + quantity_received
        new_average_cost = Decimal("0")
        if new_quantity > 0:
            new_average_cost = ((current_value + receipt_value) / new_quantity).quantize(
                Decimal("0.0001")
            )
        state[key] = (new_quantity, new_average_cost)
        connection.execute(
            sa.text(
                """
                UPDATE inventory
                SET
                    quantity_on_hand = :quantity_on_hand,
                    average_unit_cost = :average_unit_cost,
                    last_received_date = :last_received_date,
                    last_purchase_order_id = :last_purchase_order_id
                WHERE id = :id
                """
            ),
            {
                "id": inventory_id,
                "quantity_on_hand": new_quantity,
                "average_unit_cost": new_average_cost,
                "last_received_date": event["occurred_at"],
                "last_purchase_order_id": event["purchase_order_id"],
            },
        )
        connection.execute(
            sa.text(
                """
                INSERT INTO inventory_movements (
                    id,
                    company_id,
                    inventory_id,
                    product_id,
                    purchase_order_id,
                    receipt_line_id,
                    movement_type,
                    vendor_invoice_number,
                    quantity_change,
                    received_unit_cost,
                    average_unit_cost_after,
                    occurred_at
                )
                VALUES (
                    :id,
                    :company_id,
                    :inventory_id,
                    :product_id,
                    :purchase_order_id,
                    :receipt_line_id,
                    'po_receipt',
                    :vendor_invoice_number,
                    :quantity_change,
                    :received_unit_cost,
                    :average_unit_cost_after,
                    :occurred_at
                )
                """
            ),
            {
                "id": uuid4(),
                "company_id": event["company_id"],
                "inventory_id": inventory_id,
                "product_id": event["product_id"],
                "purchase_order_id": event["purchase_order_id"],
                "receipt_line_id": event["receipt_line_id"],
                "vendor_invoice_number": event["vendor_invoice_number"],
                "quantity_change": quantity_received,
                "received_unit_cost": received_unit_cost,
                "average_unit_cost_after": new_average_cost,
                "occurred_at": event["occurred_at"],
            },
        )

    print(
        "Inventory PO receipt backfill scanned "
        f"{len(po_lines)} PO lines, found {len(events)} received events, "
        f"rebuilt {len(inventory_rows)} inventory records, and created {len(events)} movements."
    )


def _po_lines(connection) -> list[dict]:
    return list(
        connection.execute(
            sa.text(
                """
                SELECT
                    po_lines.id AS purchase_order_line_id,
                    purchase_orders.company_id AS company_id,
                    po_lines.product_id AS product_id,
                    purchase_orders.id AS purchase_order_id,
                    po_lines.quantity_received AS quantity_received,
                    po_lines.unit_cost AS unit_cost,
                    products.cost AS product_cost,
                    COALESCE(
                        po_lines.updated_at,
                        po_lines.created_at,
                        purchase_orders.updated_at,
                        purchase_orders.created_at
                    ) AS occurred_at
                FROM purchase_order_lines AS po_lines
                JOIN purchase_orders
                    ON purchase_orders.id = po_lines.purchase_order_id
                JOIN products
                    ON products.id = po_lines.product_id
                WHERE po_lines.quantity_received > 0
                ORDER BY
                    purchase_orders.order_date,
                    po_lines.created_at,
                    po_lines.id
                """
            )
        ).mappings()
    )


def _receipt_lines(connection) -> list[dict]:
    return list(
        connection.execute(
            sa.text(
                """
                SELECT
                    receipt_lines.id AS receipt_line_id,
                    receipt_lines.purchase_order_line_id AS purchase_order_line_id,
                    receipts.vendor_invoice_number AS vendor_invoice_number,
                    receipts.received_date AS received_date,
                    receipt_lines.quantity_received AS quantity_received,
                    receipt_lines.received_unit_cost AS received_unit_cost
                FROM purchase_order_receipt_lines AS receipt_lines
                JOIN purchase_order_receipts AS receipts
                    ON receipts.id = receipt_lines.receipt_id
                ORDER BY
                    receipts.received_date,
                    receipt_lines.created_at,
                    receipt_lines.id
                """
            )
        ).mappings()
    )


def _inventory_rows(connection, *, company_ids: set, product_ids: set) -> dict[tuple[object, object], object]:
    return {
        (row["company_id"], row["product_id"]): row["id"]
        for row in connection.execute(
            sa.text(
                """
                SELECT id, company_id, product_id
                FROM inventory
                WHERE company_id = ANY(:company_ids)
                  AND product_id = ANY(:product_ids)
                """
            ),
            {
                "company_ids": list(company_ids),
                "product_ids": list(product_ids),
            },
        ).mappings()
    }


def _unit_cost(received_unit_cost, unit_cost, product_cost) -> Decimal:
    received = Decimal(received_unit_cost or 0)
    if received > 0:
        return received
    po_cost = Decimal(unit_cost or 0)
    if po_cost > 0:
        return po_cost
    return Decimal(product_cost or 0)
