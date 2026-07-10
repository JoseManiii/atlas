"""backfill inventory average costs

Revision ID: 202607090039
Revises: 202607090038
Create Date: 2026-07-09 00:39:00.000000
"""

from collections.abc import Sequence
from decimal import Decimal
from uuid import uuid4

import sqlalchemy as sa
from alembic import op

revision: str = "202607090039"
down_revision: str | None = "202607090038"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("inventory_movements", sa.Column("receipt_line_id", sa.Uuid(), nullable=True))
    op.create_index(
        "ix_inventory_movements_receipt_line_id",
        "inventory_movements",
        ["receipt_line_id"],
        unique=True,
    )
    op.create_foreign_key(
        "fk_inventory_movements_receipt_line_id",
        "inventory_movements",
        "purchase_order_receipt_lines",
        ["receipt_line_id"],
        ["id"],
        ondelete="CASCADE",
    )
    _rebuild_po_receipt_inventory()


def downgrade() -> None:
    op.drop_constraint(
        "fk_inventory_movements_receipt_line_id",
        "inventory_movements",
        type_="foreignkey",
    )
    op.drop_index("ix_inventory_movements_receipt_line_id", table_name="inventory_movements")
    op.drop_column("inventory_movements", "receipt_line_id")


def _rebuild_po_receipt_inventory() -> None:
    connection = op.get_bind()
    receipt_lines = list(
        connection.execute(
            sa.text(
                """
                SELECT
                    receipt_lines.id AS receipt_line_id,
                    purchase_orders.company_id AS company_id,
                    receipt_lines.product_id AS product_id,
                    purchase_orders.id AS purchase_order_id,
                    receipts.vendor_invoice_number AS vendor_invoice_number,
                    receipts.received_date AS received_date,
                    receipt_lines.quantity_received AS quantity_received,
                    COALESCE(
                        NULLIF(receipt_lines.received_unit_cost, 0),
                        po_lines.unit_cost,
                        0
                    ) AS received_unit_cost
                FROM purchase_order_receipt_lines AS receipt_lines
                JOIN purchase_order_receipts AS receipts
                    ON receipts.id = receipt_lines.receipt_id
                JOIN purchase_order_lines AS po_lines
                    ON po_lines.id = receipt_lines.purchase_order_line_id
                JOIN purchase_orders
                    ON purchase_orders.id = receipts.purchase_order_id
                ORDER BY
                    receipts.received_date,
                    receipt_lines.created_at,
                    receipt_lines.id
                """
            )
        ).mappings()
    )
    if not receipt_lines:
        return

    affected_company_ids = {row["company_id"] for row in receipt_lines}
    affected_product_ids = {row["product_id"] for row in receipt_lines}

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

    inventory_rows = {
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
                "company_ids": list(affected_company_ids),
                "product_ids": list(affected_product_ids),
            },
        ).mappings()
    }

    for key in {(row["company_id"], row["product_id"]) for row in receipt_lines}:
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
    for row in receipt_lines:
        key = (row["company_id"], row["product_id"])
        inventory_id = inventory_rows[key]
        current_quantity, current_average_cost = state.get(
            key,
            (Decimal("0"), Decimal("0")),
        )
        quantity_received = Decimal(row["quantity_received"])
        received_unit_cost = Decimal(row["received_unit_cost"])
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
                "last_received_date": row["received_date"],
                "last_purchase_order_id": row["purchase_order_id"],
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
                "company_id": row["company_id"],
                "inventory_id": inventory_id,
                "product_id": row["product_id"],
                "purchase_order_id": row["purchase_order_id"],
                "receipt_line_id": row["receipt_line_id"],
                "vendor_invoice_number": row["vendor_invoice_number"],
                "quantity_change": quantity_received,
                "received_unit_cost": received_unit_cost,
                "average_unit_cost_after": new_average_cost,
                "occurred_at": row["received_date"],
            },
        )
