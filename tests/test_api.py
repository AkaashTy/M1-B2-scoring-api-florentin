"""M1-B2 — API tests.

At least 3 API tests are required (health, predict valid, predict invalid).
Optional: an /info test, an out-of-bounds test (e.g. negative loan_amnt).
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


def test_health_returns_ok(client: TestClient) -> None:
    """/health returns 200 and the expected status."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_valid_payload(client: TestClient, valid_payload: dict) -> None:
    """/predict returns 200 with a well-formed response on valid input.

    TODO — Uncomment once /predict is implemented in app/main.py.
    """
    # response = client.post("/predict", json=valid_payload)
    # assert response.status_code == 200
    # data = response.json()
    # assert data["prediction"] in (0, 1)
    # assert 0.0 <= data["probability"] <= 1.0
    # assert "request_id" in data
    # assert "model_version" in data
    pytest.skip("TODO: implement")


def test_predict_missing_field_returns_422(
    client: TestClient, valid_payload: dict
) -> None:
    """/predict returns 422 on missing required field.

    TODO — Uncomment once /predict is implemented.
    """
    # invalid = {k: v for k, v in valid_payload.items() if k != "loan_amnt"}
    # response = client.post("/predict", json=invalid)
    # assert response.status_code == 422
    # assert "loan_amnt" in response.text
    pytest.skip("TODO: implement")


# TODO — Optional: add a /info test (5 required keys + api_version) and an
# out-of-bounds test (422).
