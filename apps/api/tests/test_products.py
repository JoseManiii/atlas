from uuid import UUID

from fastapi.testclient import TestClient

COMPANY_ID = "00000000-0000-4000-8000-000000000001"
HEADERS = {"X-Company-Id": COMPANY_ID}


def valid_product_payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "sku": "SKU-001",
        "name": "Copy Paper",
        "status": "active",
        "brand": "Magic",
        "category": "Paper",
        "unit_type": "box",
        "units_per_box": 10,
        "cost": "12.50",
        "selling_price": "19.99",
        "barcode": "123456789012",
    }
    payload.update(overrides)
    return payload


def test_list_products_empty(client: TestClient) -> None:
    response = client.get("/api/products", headers=HEADERS)

    assert response.status_code == 200
    assert response.json() == {"items": [], "page": 1, "page_size": 50, "total": 0}


def test_create_products_assigns_sequential_product_ids(client: TestClient) -> None:
    first = client.post("/api/products", headers=HEADERS, json=valid_product_payload())
    second = client.post(
        "/api/products",
        headers=HEADERS,
        json=valid_product_payload(sku="SKU-002", name="Thermal Rolls", barcode="223456789012"),
    )

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["product_id"] == "00001"
    assert second.json()["product_id"] == "00002"
    assert UUID(first.json()["id"])


def test_product_required_and_conditional_unit_validation(client: TestClient) -> None:
    missing_required = client.post("/api/products", headers=HEADERS, json={"unit_type": "box"})
    missing_units = client.post(
        "/api/products",
        headers=HEADERS,
        json=valid_product_payload(sku="SKU-003", barcode="323456789012", units_per_box=None),
    )
    missing_master_boxes = client.post(
        "/api/products",
        headers=HEADERS,
        json=valid_product_payload(
            sku="SKU-004",
            barcode="423456789012",
            unit_type="master",
            units_per_box=10,
            boxes_per_master=None,
        ),
    )
    unit_product = client.post(
        "/api/products",
        headers=HEADERS,
        json=valid_product_payload(
            sku="SKU-005",
            barcode="523456789012",
            unit_type="unit",
            units_per_box=None,
        ),
    )

    assert missing_required.status_code == 422
    assert missing_units.status_code == 422
    assert missing_master_boxes.status_code == 422
    assert unit_product.status_code == 201
    assert unit_product.json()["product_id"] == "00001"


def test_sku_and_barcode_are_unique(client: TestClient) -> None:
    created = client.post("/api/products", headers=HEADERS, json=valid_product_payload())
    duplicate_sku = client.post(
        "/api/products",
        headers=HEADERS,
        json=valid_product_payload(name="Another Paper", barcode="923456789012"),
    )
    duplicate_barcode = client.post(
        "/api/products",
        headers=HEADERS,
        json=valid_product_payload(sku="SKU-009", name="Labels"),
    )

    assert created.status_code == 201
    assert duplicate_sku.status_code == 409
    assert duplicate_barcode.status_code == 409

    next_valid = client.post(
        "/api/products",
        headers=HEADERS,
        json=valid_product_payload(
            sku="SKU-010",
            name="Folders",
            barcode="103456789012",
        ),
    )
    assert next_valid.status_code == 201
    assert next_valid.json()["product_id"] == "00002"


def test_read_update_and_filter_products(client: TestClient) -> None:
    created = client.post("/api/products", headers=HEADERS, json=valid_product_payload())
    assert created.status_code == 201
    product_id = created.json()["id"]

    detail = client.get(f"/api/products/{product_id}", headers=HEADERS)
    assert detail.status_code == 200
    assert detail.json()["product_id"] == "00001"

    updated = client.patch(
        f"/api/products/{product_id}",
        headers=HEADERS,
        json={"status": "inactive", "unit_type": "master", "boxes_per_master": 5},
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "inactive"
    assert updated.json()["unit_type"] == "master"
    assert updated.json()["boxes_per_master"] == 5

    by_search = client.get("/api/products?search=SKU-001", headers=HEADERS)
    assert by_search.status_code == 200
    assert by_search.json()["total"] == 1

    by_brand = client.get("/api/products?brand=Magic", headers=HEADERS)
    assert by_brand.status_code == 200
    assert by_brand.json()["total"] == 1

    by_category = client.get("/api/products?category=Paper", headers=HEADERS)
    assert by_category.status_code == 200
    assert by_category.json()["total"] == 1

    by_status = client.get("/api/products?status=active", headers=HEADERS)
    assert by_status.status_code == 200
    assert by_status.json()["total"] == 0

    by_unit_type = client.get("/api/products?unit_type=master", headers=HEADERS)
    assert by_unit_type.status_code == 200
    assert by_unit_type.json()["total"] == 1
