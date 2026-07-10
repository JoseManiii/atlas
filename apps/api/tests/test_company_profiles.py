from fastapi.testclient import TestClient

COMPANY_ID = "00000000-0000-4000-8000-000000000001"
HEADERS = {"X-Company-Id": COMPANY_ID}


def test_company_profile_defaults_to_magic_supplies(client: TestClient) -> None:
    response = client.get("/api/settings/company-profile", headers=HEADERS)

    assert response.status_code == 200
    assert response.json()["company_id"] == COMPANY_ID
    assert response.json()["company_name"] == "Magic Supplies"
    assert response.json()["phone"] is None


def test_update_company_profile(client: TestClient) -> None:
    response = client.patch(
        "/api/settings/company-profile",
        headers=HEADERS,
        json={
            "company_name": "Magic Supplies Wholesale",
            "legal_name": "Magic Supplies LLC",
            "phone": "787-555-0100",
            "email": "ops@magicsupplies.example",
            "website": "https://magicsupplies.example",
            "physical_street_address": "100 Supply Ave",
            "physical_city": "San Juan",
            "physical_state": "PR",
            "physical_zip_code": "00901",
            "physical_country": "US",
            "postal_street_address": "PO Box 100",
            "postal_city": "San Juan",
            "postal_state": "PR",
            "postal_zip_code": "00902",
            "postal_country": "US",
            "tax_id": "66-1234567",
        },
    )

    assert response.status_code == 200
    assert response.json()["company_name"] == "Magic Supplies Wholesale"
    assert response.json()["physical_street_address"] == "100 Supply Ave"
    assert response.json()["postal_street_address"] == "PO Box 100"

    detail = client.get("/api/settings/company-profile", headers=HEADERS)
    assert detail.status_code == 200
    assert detail.json()["company_name"] == "Magic Supplies Wholesale"


def test_company_profile_company_name_is_required(client: TestClient) -> None:
    response = client.patch(
        "/api/settings/company-profile",
        headers=HEADERS,
        json={"company_name": " "},
    )

    assert response.status_code == 422
