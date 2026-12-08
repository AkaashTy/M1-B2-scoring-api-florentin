"""Pydantic schemas for the Pyrenex Risk API.

TODO — Align LoanApplication with the feature_columns (numeric + categorical) from your
pyrenex_risk_v2.json metadata (M1-B1 output).
"""
from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field


Term = Literal["36 months", "60 months"]
Grade = Literal["A", "B", "C", "D", "E", "F", "G"]
EmpLength = Literal[
    "< 1 year", "1 year", "2 years", "3 years", "4 years", "5 years",
    "6 years", "7 years", "8 years", "9 years", "10+ years",
]
HomeOwnership = Literal["MORTGAGE", "OTHER", "OWN", "RENT"]
VerificationStatus = Literal["Not Verified", "Source Verified", "Verified"]
Purpose = Literal[
    "car", "credit_card", "debt_consolidation", "home_improvement",
    "major_purchase", "medical", "other", "small_business",
]


class LoanApplication(BaseModel):
    """Input schema for /predict.

    Mirrors feature_columns (numeric + categorical) of pyrenex_risk_v2.json.
    Bounds are slightly wider than the min/max observed in the M1-B1
    train + holdout data; categorical values are the ones seen in training.
    """

    # --- numeric ---
    loan_amnt: float = Field(..., ge=500, le=40_000, description="Loan amount (USD)")
    int_rate: float = Field(..., ge=0, le=35, description="Interest rate (%)")
    installment: float = Field(..., gt=0, le=2_000, description="Monthly installment (USD)")
    annual_inc: float = Field(..., ge=0, le=10_000_000, description="Annual income (USD)")
    dti: float = Field(..., ge=0, le=100, description="Debt-to-income ratio (%)")
    delinq_2yrs: int = Field(..., ge=0, le=30, description="Delinquencies in the last 2 years")
    fico_range_low: int = Field(..., ge=300, le=850, description="Lower bound of FICO range")
    revol_util: float = Field(..., ge=0, le=150, description="Revolving line utilization (%)")

    # --- categorical ---
    term: Term = Field(..., description="Loan term")
    grade: Grade = Field(..., description="Lending Club grade")
    emp_length: EmpLength = Field(..., description="Employment length")
    home_ownership: HomeOwnership = Field(..., description="Home ownership status")
    verification_status: VerificationStatus = Field(..., description="Income verification status")
    purpose: Purpose = Field(..., description="Purpose of the loan")

    model_config = {
        "json_schema_extra": {
            "example": {
                "loan_amnt": 7600, "int_rate": 11.39, "installment": 250.22,
                "annual_inc": 72500, "dti": 13.12, "delinq_2yrs": 1,
                "fico_range_low": 725, "revol_util": 48.0, "term": "36 months",
                "grade": "B", "emp_length": "3 years", "home_ownership": "MORTGAGE",
                "verification_status": "Verified", "purpose": "debt_consolidation",
            }
        }
    }


class Prediction(BaseModel):
    """Output schema for /predict."""

    prediction: int = Field(..., description="0 = Fully Paid, 1 = Charged Off")
    probability: float = Field(..., ge=0.0, le=1.0)
    model_version: str
    request_id: str


class HealthResponse(BaseModel):
    status: str
