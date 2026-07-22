"""
schemas/schemas.py
==================
Pydantic v2 models for all API request / response shapes.
Keeps ORM models completely separate from the API contract.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


# ═══════════════════════════════════════════════════════
# AUTH
# ═══════════════════════════════════════════════════════

class UserRegister(BaseModel):
    email:     EmailStr
    full_name: str  = Field(..., min_length=2, max_length=200)
    password:  str  = Field(..., min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter.")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit.")
        return v


class UserLogin(BaseModel):
    email:    EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token:  str
    refresh_token: str
    token_type:    str = "bearer"


class UserOut(BaseModel):
    id:         UUID
    email:      str
    full_name:  str
    role:       str
    is_active:  bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ═══════════════════════════════════════════════════════
# LOAN APPLICATION
# ═══════════════════════════════════════════════════════

class LoanApplicationCreate(BaseModel):
    """Financial features submitted by the applicant."""

    age:                   int   = Field(..., ge=18, le=100)
    annual_income:         float = Field(..., ge=0, description="Annual income in local currency")
    employment_years:      float = Field(..., ge=0, le=50)
    num_credit_lines:      int   = Field(..., ge=0, le=50)
    credit_utilization:    float = Field(..., ge=0.0, le=1.0, description="0 to 1 ratio")
    num_late_payments:     int   = Field(..., ge=0, le=50)
    num_derogatory_marks:  int   = Field(..., ge=0, le=20)
    total_debt:            float = Field(..., ge=0)
    monthly_expenses:      float = Field(..., ge=0)
    savings_balance:       float = Field(..., ge=0)
    num_credit_inquiries:  int   = Field(..., ge=0, le=30)
    loan_to_income_ratio:  float = Field(..., ge=0)
    debt_to_income_ratio:  float = Field(..., ge=0, le=5.0)
    payment_history_score: float = Field(..., ge=0, le=100)
    credit_age_months:     int   = Field(..., ge=0, le=600)
    num_accounts:          int   = Field(..., ge=0, le=100)

    loan_amount:  float = Field(..., ge=1000)
    loan_purpose: str   = Field(..., min_length=2, max_length=100)

    model_config = {
        "json_schema_extra": {
            "example": {
                "age": 32,
                "annual_income": 720000,
                "employment_years": 5.5,
                "num_credit_lines": 4,
                "credit_utilization": 0.28,
                "num_late_payments": 1,
                "num_derogatory_marks": 0,
                "total_debt": 250000,
                "monthly_expenses": 35000,
                "savings_balance": 120000,
                "num_credit_inquiries": 2,
                "loan_to_income_ratio": 0.35,
                "debt_to_income_ratio": 0.58,
                "payment_history_score": 82,
                "credit_age_months": 72,
                "num_accounts": 6,
                "loan_amount": 500000,
                "loan_purpose": "Home renovation",
            }
        }
    }


class SHAPFactor(BaseModel):
    feature:    str
    value:      float   # raw feature value
    shap_value: float   # impact on prediction (positive = increases default risk)
    direction:  str     # "risk" | "protective"


class CreditScoreOut(BaseModel):
    id:                      UUID
    score:                   int
    credit_band:             str
    risk_label:              str
    default_probability:     float
    creditworthy_probability: float
    model_used:              str
    top_factors:             List[SHAPFactor]
    recommendation:          str
    created_at:              datetime

    model_config = {"from_attributes": True}


class LoanApplicationOut(BaseModel):
    id:           UUID
    status:       str
    loan_amount:  float
    loan_purpose: str
    created_at:   datetime
    credit_score: Optional[CreditScoreOut] = None

    model_config = {"from_attributes": True}


class LoanApplicationDetail(LoanApplicationOut):
    """Full application detail including all financial inputs."""
    age:                   int
    annual_income:         float
    employment_years:      float
    num_credit_lines:      int
    credit_utilization:    float
    num_late_payments:     int
    num_derogatory_marks:  int
    total_debt:            float
    monthly_expenses:      float
    savings_balance:       float
    num_credit_inquiries:  int
    loan_to_income_ratio:  float
    debt_to_income_ratio:  float
    payment_history_score: float
    credit_age_months:     int
    num_accounts:          int


# ═══════════════════════════════════════════════════════
# METRICS
# ═══════════════════════════════════════════════════════

class ModelMetricOut(BaseModel):
    id:            UUID
    model_name:    str
    model_version: str
    train_date:    datetime
    accuracy:      float
    precision:     float
    recall:        float
    f1_score:      float
    roc_auc:       float
    cv_auc_mean:   Optional[float]
    cv_auc_std:    Optional[float]
    confusion_matrix:   Optional[Dict[str, Any]]
    feature_importance: Optional[Dict[str, float]]

    model_config = {"from_attributes": True}


# ═══════════════════════════════════════════════════════
# GENERIC
# ═══════════════════════════════════════════════════════

class MessageResponse(BaseModel):
    message: str


class PaginatedResponse(BaseModel):
    items:       List[Any]
    total:       int
    page:        int
    page_size:   int
    total_pages: int
