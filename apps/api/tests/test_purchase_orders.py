from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.inventory import Inventory, InventoryMovement
from app.models.purchase_order import PurchaseOrder, PurchaseOrderLine, PurchaseOrderReceiptLine
from app.services.inventory_backfill import rebuild_purchase_receipt_inventory

COMPANY_ID = "00000000-0000-4000-8000-000000000001"
HEADERS = {"X-Company-Id": COMPANY_ID}


def create_vendor(client: TestClient, name: str = "Paper Supply") -> dict:
    response = client.post("/api/vendors", headers=HEADERS, json={"name": name})
    assert response.status_code == 201
    return response.json()


def create_product(client: TestClient, sku: str = "PAPER-001", cost: str = "10.00") -> dict:
    response = client.post(
        "/api/products",
        headers=HEADERS,
        json={
            "sku": sku,
            "name": f"Product {sku}",
            "status": "active",
            "unit_type": "box",
            "units_per_box": 10,
            "cost": cost,
        },
    )
    assert response.status_code == 201
    return response.json()


def po_payload(vendor_id: str, product_id: str, **overrides: object) -> dict:
    payload: dict[str, object] = {
        "vendor_id": vendor_id,
        "order_date": "2026-07-09",
        "notes": "Restock",
        "lines": [
            {
                "product_id": product_id,
                "quantity_ordered": "12",
                "unit_cost": "10.00",
            }
        ],
    }
    payload.update(overrides)
    return payload


def test_list_purchase_orders_empty_and_inventory_empty(client: TestClient) -> None:
    po_response = client.get("/api/purchase-orders", headers=HEADERS)
    inventory_response = client.get("/api/inventory", headers=HEADERS)

    assert po_response.status_code == 200
    assert po_response.json() == {"items": [], "page": 1, "page_size": 50, "total": 0}
    assert inventory_response.status_code == 200
    assert inventory_response.json() == {
        "items": [],
        "page": 1,
        "page_size": 50,
        "total": 0,
        "total_inventory_value": "0.00",
        "total_products": 0,
        "total_units_on_hand": "0.00",
    }


def test_create_purchase_order_assigns_po_number_and_does_not_update_inventory(
    client: TestClient,
) -> None:
    vendor = create_vendor(client)
    product = create_product(client)

    created = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    )
    inventory = client.get("/api/inventory", headers=HEADERS)

    assert created.status_code == 201
    assert created.json()["po_id"] == "PO-00001"
    assert created.json()["status"] == "open"
    assert created.json()["received_progress"] == "0 / 12"
    assert created.json()["fulfillment_percent"] == 0
    assert inventory.status_code == 200
    assert inventory.json()["total"] == 0


def test_failed_purchase_order_create_does_not_consume_po_number(client: TestClient) -> None:
    vendor = create_vendor(client)
    product = create_product(client)

    invalid = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"], lines=[]),
    )
    valid = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    )

    assert invalid.status_code == 422
    assert valid.status_code == 201
    assert valid.json()["po_id"] == "PO-00001"


def test_update_open_purchase_order_replaces_header_and_lines(client: TestClient) -> None:
    vendor = create_vendor(client)
    second_vendor = create_vendor(client, name="Packaging Supply")
    product = create_product(client)
    second_product = create_product(client, sku="BOX-002", cost="4.00")
    created = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    ).json()

    updated = client.patch(
        f"/api/purchase-orders/{created['id']}",
        headers=HEADERS,
        json={
            "vendor_id": second_vendor["id"],
            "order_date": "2026-07-10",
            "notes": "Updated before receiving",
            "lines": [
                {
                    "product_id": second_product["id"],
                    "quantity_ordered": "5",
                    "unit_cost": "4.50",
                },
                {
                    "product_id": product["id"],
                    "quantity_ordered": "2",
                    "unit_cost": "8.00",
                },
            ],
        },
    )
    detail = client.get(f"/api/purchase-orders/{created['id']}", headers=HEADERS)
    inventory = client.get("/api/inventory", headers=HEADERS)

    assert updated.status_code == 200
    assert updated.json()["po_id"] == "PO-00001"
    assert updated.json()["po_number"] == 1
    assert updated.json()["vendor_id"] == second_vendor["id"]
    assert updated.json()["vendor_name"] == "Packaging Supply"
    assert updated.json()["order_date"] == "2026-07-10"
    assert updated.json()["notes"] == "Updated before receiving"
    assert updated.json()["status"] == "open"
    assert updated.json()["total"] == "38.5000"
    assert updated.json()["received_progress"] == "0 / 7"
    assert [line["sku"] for line in updated.json()["lines"]] == ["BOX-002", "PAPER-001"]
    assert [line["quantity_received"] for line in updated.json()["lines"]] == ["0.00", "0.00"]
    assert detail.json()["total"] == "38.5000"
    assert inventory.json()["total"] == 0


def test_update_purchase_order_requires_open_without_received_quantities(
    client: TestClient,
    db_session: Session,
) -> None:
    vendor = create_vendor(client)
    product = create_product(client)

    partial = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    ).json()
    client.post(
        f"/api/purchase-orders/{partial['id']}/receive",
        headers=HEADERS,
        json={
            "vendor_invoice_number": "INV-1001",
            "lines": [
                {
                    "line_id": partial["lines"][0]["id"],
                    "quantity_received": "1",
                    "received_unit_cost": "10.00",
                }
            ],
        },
    )
    patched_status = db_session.get(PurchaseOrder, UUID(partial["id"]))
    assert patched_status is not None
    patched_status.status = "open"
    db_session.commit()

    cancelled = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    ).json()
    client.post(f"/api/purchase-orders/{cancelled['id']}/cancel", headers=HEADERS)

    for order in (partial, cancelled):
        response = client.patch(
            f"/api/purchase-orders/{order['id']}",
            headers=HEADERS,
            json=po_payload(vendor["id"], product["id"]),
        )
        assert response.status_code == 409
        assert response.json()["detail"] == "Only Open purchase orders can be edited."


def test_receive_purchase_order_updates_status_lines_and_inventory(client: TestClient) -> None:
    vendor = create_vendor(client)
    product = create_product(client)
    created = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    ).json()
    line_id = created["lines"][0]["id"]

    partial = client.post(
        f"/api/purchase-orders/{created['id']}/receive",
        headers=HEADERS,
        json={
            "vendor_invoice_number": "INV-1001",
            "lines": [
                {
                    "line_id": line_id,
                    "quantity_received": "6",
                    "received_unit_cost": "11.25",
                }
            ],
        },
    )
    inventory_after_partial = client.get("/api/inventory", headers=HEADERS)
    complete = client.post(
        f"/api/purchase-orders/{created['id']}/receive",
        headers=HEADERS,
        json={
            "vendor_invoice_number": "INV-1002",
            "lines": [
                {
                    "line_id": line_id,
                    "quantity_received": "6",
                    "received_unit_cost": "9.75",
                }
            ],
        },
    )

    assert partial.status_code == 200
    assert partial.json()["status"] == "partially_received"
    assert partial.json()["received_progress"] == "6 / 12"
    assert partial.json()["fulfillment_percent"] == 50
    assert partial.json()["receiving_history"][0]["vendor_invoice_number"] == "INV-1001"
    assert partial.json()["receiving_history"][0]["lines"][0]["quantity_received"] == "6.00"
    assert partial.json()["receiving_history"][0]["lines"][0]["received_unit_cost"] == "11.25"
    assert partial.json()["receiving_history"][0]["lines"][0]["line_total"] == "67.50"
    assert partial.json()["lines"][0]["unit_cost"] == "10.00"
    assert inventory_after_partial.json()["items"][0]["quantity_on_hand"] == "6.00"
    assert inventory_after_partial.json()["items"][0]["average_unit_cost"] == "11.2500"
    assert inventory_after_partial.json()["items"][0]["inventory_value"] == "67.50"
    assert inventory_after_partial.json()["items"][0]["last_purchase_order_number"] == "PO-00001"
    assert complete.status_code == 200
    assert complete.json()["status"] == "received"
    assert complete.json()["received_progress"] == "12 / 12"
    assert complete.json()["fulfillment_percent"] == 100
    receipt_invoice_numbers = [
        receipt["vendor_invoice_number"] for receipt in complete.json()["receiving_history"]
    ]
    assert receipt_invoice_numbers == ["INV-1001", "INV-1002"]
    assert complete.json()["receiving_history"][1]["lines"][0]["received_unit_cost"] == "9.75"

    inventory_after_complete = client.get("/api/inventory", headers=HEADERS).json()
    inventory_record = inventory_after_complete["items"][0]
    inventory_detail = client.get(f"/api/inventory/{inventory_record['id']}", headers=HEADERS)

    assert inventory_after_complete["total_products"] == 1
    assert inventory_after_complete["total_units_on_hand"] == "12.00"
    assert inventory_after_complete["total_inventory_value"] == "126.00"
    assert inventory_record["quantity_on_hand"] == "12.00"
    assert inventory_record["average_unit_cost"] == "10.5000"
    assert inventory_record["inventory_value"] == "126.00"
    assert inventory_detail.status_code == 200
    assert inventory_detail.json()["inventory_value"] == "126.00"
    assert len(inventory_detail.json()["movements"]) == 2
    movement_costs = {
        movement["vendor_invoice_number"]: movement
        for movement in inventory_detail.json()["movements"]
    }
    assert movement_costs["INV-1001"]["movement_type"] == "po_receipt"
    assert movement_costs["INV-1001"]["reference"] == "PO-00001"
    assert movement_costs["INV-1001"]["quantity_change"] == "6.00"
    assert movement_costs["INV-1001"]["received_unit_cost"] == "11.25"
    assert movement_costs["INV-1001"]["average_unit_cost_after"] == "11.2500"
    assert movement_costs["INV-1002"]["received_unit_cost"] == "9.75"
    assert movement_costs["INV-1002"]["average_unit_cost_after"] == "10.5000"


def test_inventory_backfill_rebuilds_existing_receipts_idempotently(
    client: TestClient,
    db_session: Session,
) -> None:
    vendor = create_vendor(client)
    product = create_product(client)
    legacy_product = create_product(client, sku="LEGACY-001", cost="7.50")
    created = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    ).json()
    line_id = created["lines"][0]["id"]
    legacy_po = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(
            vendor["id"],
            legacy_product["id"],
            lines=[
                {
                    "product_id": legacy_product["id"],
                    "quantity_ordered": "5",
                    "unit_cost": "0.00",
                }
            ],
        ),
    ).json()

    client.post(
        f"/api/purchase-orders/{created['id']}/receive",
        headers=HEADERS,
        json={
            "vendor_invoice_number": "OLD-INV-1001",
            "lines": [
                {
                    "line_id": line_id,
                    "quantity_received": "12",
                    "received_unit_cost": "12.50",
                }
            ],
        },
    )

    receipt_line = db_session.query(PurchaseOrderReceiptLine).one()
    receipt_line.received_unit_cost = 0
    legacy_line = (
        db_session.query(PurchaseOrderLine)
        .filter(PurchaseOrderLine.purchase_order_id == UUID(legacy_po["id"]))
        .one()
    )
    legacy_line.quantity_received = 5
    db_session.query(InventoryMovement).delete()
    for inventory in db_session.query(Inventory):
        inventory.quantity_on_hand = 0
        inventory.average_unit_cost = 0
        inventory.last_received_date = None
        inventory.last_purchase_order_id = None
    db_session.commit()

    stats = rebuild_purchase_receipt_inventory(db_session)
    db_session.commit()
    second_stats = rebuild_purchase_receipt_inventory(db_session)
    db_session.commit()

    inventory_response = client.get("/api/inventory", headers=HEADERS).json()
    records_by_sku = {record["sku"]: record for record in inventory_response["items"]}
    detail = client.get(
        f"/api/inventory/{records_by_sku['PAPER-001']['id']}",
        headers=HEADERS,
    ).json()
    legacy_detail = client.get(
        f"/api/inventory/{records_by_sku['LEGACY-001']['id']}",
        headers=HEADERS,
    ).json()

    assert stats.po_lines_scanned == 2
    assert stats.receipt_events_found == 1
    assert stats.fallback_events_created == 1
    assert stats.inventory_records_rebuilt == 2
    assert stats.movement_records_created == 2
    assert second_stats.movement_records_created == 2
    assert inventory_response["total_products"] == 2
    assert inventory_response["total_units_on_hand"] == "17.00"
    assert inventory_response["total_inventory_value"] == "157.50"
    assert records_by_sku["PAPER-001"]["quantity_on_hand"] == "12.00"
    assert records_by_sku["PAPER-001"]["average_unit_cost"] == "10.0000"
    assert records_by_sku["PAPER-001"]["inventory_value"] == "120.00"
    assert records_by_sku["PAPER-001"]["last_purchase_order_number"] == "PO-00001"
    assert records_by_sku["LEGACY-001"]["quantity_on_hand"] == "5.00"
    assert records_by_sku["LEGACY-001"]["average_unit_cost"] == "7.5000"
    assert records_by_sku["LEGACY-001"]["inventory_value"] == "37.50"
    assert records_by_sku["LEGACY-001"]["last_purchase_order_number"] == "PO-00002"
    assert len(detail["movements"]) == 1
    assert detail["movements"][0]["vendor_invoice_number"] == "OLD-INV-1001"
    assert detail["movements"][0]["received_unit_cost"] == "10.00"
    assert detail["movements"][0]["average_unit_cost_after"] == "10.0000"
    assert len(legacy_detail["movements"]) == 1
    assert legacy_detail["movements"][0]["vendor_invoice_number"] == "Not recorded"
    assert legacy_detail["movements"][0]["received_unit_cost"] == "7.50"
    assert legacy_detail["movements"][0]["average_unit_cost_after"] == "7.5000"


def test_receive_purchase_order_requires_vendor_invoice_number(client: TestClient) -> None:
    vendor = create_vendor(client)
    product = create_product(client)
    created = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    ).json()
    line_id = created["lines"][0]["id"]

    response = client.post(
        f"/api/purchase-orders/{created['id']}/receive",
        headers=HEADERS,
        json={
            "lines": [
                {
                    "line_id": line_id,
                    "quantity_received": "1",
                    "received_unit_cost": "10.00",
                }
            ]
        },
    )

    assert response.status_code == 422


def test_receive_purchase_order_requires_received_unit_cost(client: TestClient) -> None:
    vendor = create_vendor(client)
    product = create_product(client)
    created = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    ).json()
    line_id = created["lines"][0]["id"]

    missing_cost = client.post(
        f"/api/purchase-orders/{created['id']}/receive",
        headers=HEADERS,
        json={
            "vendor_invoice_number": "INV-1001",
            "lines": [{"line_id": line_id, "quantity_received": "1"}],
        },
    )
    negative_cost = client.post(
        f"/api/purchase-orders/{created['id']}/receive",
        headers=HEADERS,
        json={
            "vendor_invoice_number": "INV-1001",
            "lines": [
                {
                    "line_id": line_id,
                    "quantity_received": "1",
                    "received_unit_cost": "-1",
                }
            ],
        },
    )

    assert missing_cost.status_code == 422
    assert negative_cost.status_code == 422


def test_cannot_receive_more_than_remaining_or_receive_closed_po(client: TestClient) -> None:
    vendor = create_vendor(client)
    product = create_product(client)
    created = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    ).json()
    line_id = created["lines"][0]["id"]

    too_much = client.post(
        f"/api/purchase-orders/{created['id']}/receive",
        headers=HEADERS,
        json={
            "vendor_invoice_number": "INV-1001",
            "lines": [
                {
                    "line_id": line_id,
                    "quantity_received": "13",
                    "received_unit_cost": "10.00",
                }
            ],
        },
    )
    closed = client.post(
        f"/api/purchase-orders/{created['id']}/close",
        headers=HEADERS,
        json={"confirm": True},
    )
    after_close = client.post(
        f"/api/purchase-orders/{created['id']}/receive",
        headers=HEADERS,
        json={
            "vendor_invoice_number": "INV-1002",
            "lines": [
                {
                    "line_id": line_id,
                    "quantity_received": "1",
                    "received_unit_cost": "10.00",
                }
            ],
        },
    )

    assert too_much.status_code == 422
    assert closed.status_code == 200
    assert closed.json()["status"] == "received"
    assert closed.json()["fulfillment_percent"] == 0
    assert after_close.status_code == 409


def test_cancel_purchase_order_blocks_receiving(client: TestClient) -> None:
    vendor = create_vendor(client)
    product = create_product(client)
    created = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    ).json()
    line_id = created["lines"][0]["id"]

    cancelled = client.post(f"/api/purchase-orders/{created['id']}/cancel", headers=HEADERS)
    receive = client.post(
        f"/api/purchase-orders/{created['id']}/receive",
        headers=HEADERS,
        json={
            "vendor_invoice_number": "INV-1001",
            "lines": [
                {
                    "line_id": line_id,
                    "quantity_received": "1",
                    "received_unit_cost": "10.00",
                }
            ],
        },
    )

    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"
    assert receive.status_code == 409


def test_download_purchase_order_pdf(client: TestClient) -> None:
    vendor = create_vendor(client)
    product = create_product(client)
    created = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    ).json()

    response = client.get(f"/api/purchase-orders/{created['id']}/pdf", headers=HEADERS)

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")


def test_download_purchase_order_pdf_allowed_for_partially_received_po(client: TestClient) -> None:
    vendor = create_vendor(client)
    product = create_product(client)
    created = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    ).json()
    line_id = created["lines"][0]["id"]
    received = client.post(
        f"/api/purchase-orders/{created['id']}/receive",
        headers=HEADERS,
        json={
            "vendor_invoice_number": "INV-1001",
            "lines": [
                {
                    "line_id": line_id,
                    "quantity_received": "6",
                    "received_unit_cost": "10.00",
                }
            ],
        },
    )

    response = client.get(f"/api/purchase-orders/{created['id']}/pdf", headers=HEADERS)

    assert received.status_code == 200
    assert received.json()["status"] == "partially_received"
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"


def test_download_purchase_order_pdf_blocked_for_inactive_statuses(client: TestClient) -> None:
    vendor = create_vendor(client)
    received_product = create_product(client)
    cancelled_product = create_product(client, sku="PAPER-002")
    closed_product = create_product(client, sku="PAPER-003")
    expected_detail = (
        "Purchase Order PDF is only available for Open or Partially Received purchase orders."
    )

    received_order = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], received_product["id"]),
    ).json()
    client.post(
        f"/api/purchase-orders/{received_order['id']}/receive",
        headers=HEADERS,
        json={
            "vendor_invoice_number": "INV-1001",
            "lines": [
                {
                    "line_id": received_order["lines"][0]["id"],
                    "quantity_received": "12",
                    "received_unit_cost": "10.00",
                }
            ],
        },
    )

    cancelled_order = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], cancelled_product["id"]),
    ).json()
    client.post(f"/api/purchase-orders/{cancelled_order['id']}/cancel", headers=HEADERS)

    closed_order = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], closed_product["id"]),
    ).json()
    client.post(
        f"/api/purchase-orders/{closed_order['id']}/receive",
        headers=HEADERS,
        json={
            "vendor_invoice_number": "INV-1002",
            "lines": [
                {
                    "line_id": closed_order["lines"][0]["id"],
                    "quantity_received": "6",
                    "received_unit_cost": "10.00",
                }
            ],
        },
    )
    client.post(
        f"/api/purchase-orders/{closed_order['id']}/close",
        headers=HEADERS,
        json={"confirm": True},
    )

    for order in (received_order, cancelled_order, closed_order):
        response = client.get(f"/api/purchase-orders/{order['id']}/pdf", headers=HEADERS)
        assert response.status_code == 409
        assert response.json()["detail"] == expected_detail


def test_purchase_order_pdf_uses_company_profile(client: TestClient, monkeypatch) -> None:
    vendor = create_vendor(client)
    product = create_product(client)
    client.patch(
        "/api/settings/company-profile",
        headers=HEADERS,
        json={"company_name": "Magic Supplies Wholesale"},
    )
    created = client.post(
        "/api/purchase-orders",
        headers=HEADERS,
        json=po_payload(vendor["id"], product["id"]),
    ).json()
    captured = {}

    def fake_pdf_builder(order, company_profile):
        captured["order"] = order.po_id
        captured["company_name"] = company_profile.company_name
        return b"%PDF-1.4\n%test\n"

    monkeypatch.setattr("app.api.purchase_orders.build_purchase_order_pdf", fake_pdf_builder)

    response = client.get(f"/api/purchase-orders/{created['id']}/pdf", headers=HEADERS)

    assert response.status_code == 200
    assert captured == {
        "company_name": "Magic Supplies Wholesale",
        "order": "PO-00001",
    }
