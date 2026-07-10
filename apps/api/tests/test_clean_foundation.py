from fastapi.testclient import TestClient


def test_foundation_keeps_minimum_routes(client: TestClient) -> None:
    assert client.get("/health").status_code == 200

    companies = client.get("/companies")
    assert companies.status_code == 200


def test_unapproved_operational_routes_are_not_exposed(client: TestClient) -> None:
    for path in [
        "/companies/00000000-0000-4000-8000-000000000001/products",
        "/companies/00000000-0000-4000-8000-000000000001/vendors",
        "/companies/00000000-0000-4000-8000-000000000001/warehouses",
        "/api/customers",
        "/api/invoices",
        "/api/receiving",
        "/api/sales-orders",
        "/api/shipping",
        "/api/warehouses",
    ]:
        assert client.get(path).status_code == 404
