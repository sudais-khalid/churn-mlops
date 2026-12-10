"""REST API that serves the churn model.

Run locally with:
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000/docs
"""
import os
from functools import lru_cache
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

MODEL_PATH = os.getenv("MODEL_PATH", "models/model.pkl")
MODEL_VERSION = os.getenv("MODEL_VERSION", "dev")

app = FastAPI(title="Churn Prediction API", version="1.0.0")


class Customer(BaseModel):
    """The input the API expects. Pydantic rejects anything else with a 422 error."""
    gender: Literal["Male", "Female"]
    senior_citizen: int = Field(ge=0, le=1)
    tenure_months: int = Field(ge=0, le=72)
    contract: Literal["Month-to-month", "One year", "Two year"]
    internet_service: Literal["DSL", "Fiber optic", "No"]
    monthly_charges: float = Field(ge=0, le=200)
    total_charges: float = Field(ge=0)
    support_calls: int = Field(ge=0, le=20)

    model_config = {"json_schema_extra": {"examples": [{
        "gender": "Female", "senior_citizen": 0, "tenure_months": 3,
        "contract": "Month-to-month", "internet_service": "Fiber optic",
        "monthly_charges": 95.5, "total_charges": 286.5, "support_calls": 4,
    }]}}


class Prediction(BaseModel):
    churn: int
    churn_probability: float
    model_version: str


@lru_cache
def get_model():
    """Load the model once, on the first request."""
    return joblib.load(MODEL_PATH)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "model_version": MODEL_VERSION}


@app.post("/predict", response_model=Prediction)
def predict(customer: Customer) -> Prediction:
    X = pd.DataFrame([customer.model_dump()])
    proba = float(get_model().predict_proba(X)[0, 1])
    return Prediction(churn=int(proba >= 0.5),
                      churn_probability=round(proba, 4),
                      model_version=MODEL_VERSION)
