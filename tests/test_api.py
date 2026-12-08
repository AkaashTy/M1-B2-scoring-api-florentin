"""M1-B2 — API tests.

At least 3 API tests are required (health, predict valid, predict invalid).
Optional: an /info test, an out-of-bounds test (e.g. negative loan_amnt).
"""
from __future__ import annotations

from fastapi.testclient import TestClient


def test_health_returns_ok(client: TestClient) -> None:
    """/health returns 200 and the expected status."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert "X-Request-ID" in response.headers


def test_info_exposes_model_metadata(client: TestClient) -> None:
    """/info exposes the 5 required metadata keys plus api_version, none null."""
    response = client.get("/info")
    assert response.status_code == 200
    data = response.json()
    for key in (
        "model_version",
        "created_at",
        "sklearn_version",
        "dataset_sha256",
        "metrics_holdout",
        "api_version",
    ):
        assert data.get(key) is not None, f"clé absente ou nulle : {key}"


def test_predict_valid_payload(client: TestClient, valid_payload: dict) -> None:
    """/predict returns 200 with a well-formed response on valid input."""
    response = client.post("/predict", json=valid_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["prediction"] in (0, 1)
    assert 0.0 <= data["probability"] <= 1.0
    assert data["model_version"] == "v2.0.0"
    assert data["request_id"] == response.headers["X-Request-ID"]


def test_predict_missing_field_returns_422(
    client: TestClient, valid_payload: dict
) -> None:
    """/predict returns 422 on missing required field."""
    invalid = {k: v for k, v in valid_payload.items() if k != "loan_amnt"}
    response = client.post("/predict", json=invalid)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "loan_amnt"]


def test_predict_wrong_type_returns_422(
    client: TestClient, valid_payload: dict
) -> None:
    """/predict returns 422 when a numeric field receives text."""
    invalid = {**valid_payload, "loan_amnt": "abc"}
    response = client.post("/predict", json=invalid)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "loan_amnt"]


def test_predict_out_of_bounds_returns_422(
    client: TestClient, valid_payload: dict
) -> None:
    """/predict returns 422 when a numeric field is outside its bounds."""
    invalid = {**valid_payload, "loan_amnt": -100}
    response = client.post("/predict", json=invalid)
    assert response.status_code == 422
