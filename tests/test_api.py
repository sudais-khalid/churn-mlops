"""Tests for the prediction API. They need models/model.pkl to exist."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

pytestmark = pytest.mark.skipif(not Path("models/model.pkl").exists(),
                                reason="train the model first")
client = TestClient(app)

GOOD = {
    "gender": "Male", "senior_citizen": 0, "tenure_months": 40,
    "contract": "Two year", "internet_service": "DSL",
    "monthly_charges": 55.0, "total_charges": 2200.0, "support_calls": 0,
}


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_predict_returns_probability():
    body = client.post("/predict", json=GOOD).json()
    assert body["churn"] in (0, 1)
    assert 0.0 <= body["churn_probability"] <= 1.0


def test_invalid_input_is_rejected():
    bad = {**GOOD, "contract": "Weekly"}
    assert client.post("/predict", json=bad).status_code == 422
