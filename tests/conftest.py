"""Shared fixtures for M1-B2 tests."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Run the model contract test first, before any API test."""
    items.sort(key=lambda item: "test_model_contract" not in item.nodeid)


@pytest.fixture(scope="module")
def client() -> TestClient:
    """TestClient with lifespan triggered (model loaded)."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def valid_payload() -> dict:
    """Valid loan application payload.

    First complete row (no empty value) of M1-B1 lending_club_holdout.csv,
    restricted to the feature_columns of pyrenex_risk_v2.json.
    """
    return {
        # numeric
        "loan_amnt": 7600.0,
        "int_rate": 11.39,
        "installment": 250.22,
        "annual_inc": 72500.0,
        "dti": 13.12,
        "delinq_2yrs": 1.0,
        "fico_range_low": 725.0,
        "revol_util": 48.0,
        # categorical
        "term": "36 months",
        "grade": "B",
        "emp_length": "3 years",
        "home_ownership": "MORTGAGE",
        "verification_status": "Verified",
        "purpose": "debt_consolidation",
    }
