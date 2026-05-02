from fastapi.testclient import TestClient

from docstruct.api import app


def test_health():
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_extract_text_endpoint():
    response = TestClient(app).post(
        "/extract-text",
        json={
            "schema": "invoice",
            "text": """Vendor: Acme SA
Date: 2026-04-15
Currency: EUR
Item: Consulting sprint | Qty: 3 | Unit: 1000.00 | Total: 3000.00
Amount: 3000.00
""",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["vendor"] == "Acme SA"
    assert data["confidence"] == 1.0
