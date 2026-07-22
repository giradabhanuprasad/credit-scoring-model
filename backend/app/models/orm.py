"""
models/orm.py
=============
SQLAlchemy ORM table definitions for the entire application.

Tables
------
- users              : registered applicants / admins
- loan_applications  : submitted loan requests with financial inputs
- credit_scores      : ML predictions linked to applications
- model_metrics      : training run snapshots (precision, recall, AUC …)
- audit_logs         : immutable event log for compliance
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean, Column, DateTime, Enum, Float, ForeignKey,
    Integer, JSON, String, Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


# ── Users ──────────────────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id            = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email         = Column(String(255), unique=True, nullable=False, index=True)
    full_name     = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role          = Column(Enum("applicant", "admin", name="user_role"), default="applicant", nullable=False)
    is_active     = Column(Boolean, default=True, nullable=False)
    created_at    = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at    = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    # Relationships
    applications  = relationship("LoanApplication", back_populates="user", lazy="selectin")
    audit_logs    = relationship("AuditLog", back_populates="user", lazy="noload")


# ── Loan Applications ─────────────────────────────────────────────────────────

class LoanApplication(Base):
    __tablename__ = "loan_applications"

    id                   = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id              = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    status               = Column(
        Enum("pending", "processing", "approved", "rejected", "review", name="app_status"),
        default="pending", nullable=False
    )

    # ── Financial inputs (raw features) ───────────────────────────────
    age                   = Column(Integer, nullable=False)
    annual_income         = Column(Float, nullable=False)        # ₹ / $
    employment_years      = Column(Float, nullable=False)
    num_credit_lines      = Column(Integer, nullable=False)
    credit_utilization    = Column(Float, nullable=False)        # 0–1
    num_late_payments     = Column(Integer, nullable=False)
    num_derogatory_marks  = Column(Integer, nullable=False)
    total_debt            = Column(Float, nullable=False)
    monthly_expenses      = Column(Float, nullable=False)
    savings_balance       = Column(Float, nullable=False)
    num_credit_inquiries  = Column(Integer, nullable=False)
    loan_to_income_ratio  = Column(Float, nullable=False)
    debt_to_income_ratio  = Column(Float, nullable=False)
    payment_history_score = Column(Float, nullable=False)        # 0–100
    credit_age_months     = Column(Integer, nullable=False)
    num_accounts          = Column(Integer, nullable=False)

    # ── Loan details ───────────────────────────────────────────────────
    loan_amount           = Column(Float, nullable=False)
    loan_purpose          = Column(String(100), nullable=False)

    created_at  = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at  = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    # Relationships
    user         = relationship("User", back_populates="applications")
    credit_score = relationship("CreditScore", back_populates="application", uselist=False, lazy="selectin")


# ── Credit Scores ─────────────────────────────────────────────────────────────

class CreditScore(Base):
    __tablename__ = "credit_scores"

    id                       = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    application_id           = Column(UUID(as_uuid=True), ForeignKey("loan_applications.id", ondelete="CASCADE"), unique=True, nullable=False)

    # ML output
    score                    = Column(Integer, nullable=False)   # 300–850
    credit_band              = Column(String(50), nullable=False) # Exceptional / Very Good …
    risk_label               = Column(String(20), nullable=False) # LOW RISK / HIGH RISK
    default_probability      = Column(Float, nullable=False)
    creditworthy_probability = Column(Float, nullable=False)
    model_used               = Column(String(50), nullable=False)
    model_version            = Column(String(20), nullable=False, default="1.0.0")

    # SHAP explanation payload (serialised dict)
    shap_values              = Column(JSON, nullable=True)
    top_factors              = Column(JSON, nullable=True)       # [{"feature": ..., "impact": ...}]
    recommendation           = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    # Relationships
    application = relationship("LoanApplication", back_populates="credit_score")


# ── Model Metrics ─────────────────────────────────────────────────────────────

class ModelMetrics(Base):
    __tablename__ = "model_metrics"

    id            = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    model_name    = Column(String(50), nullable=False)
    model_version = Column(String(20), nullable=False)
    train_date    = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    # Evaluation metrics
    accuracy      = Column(Float, nullable=False)
    precision     = Column(Float, nullable=False)
    recall        = Column(Float, nullable=False)
    f1_score      = Column(Float, nullable=False)
    roc_auc       = Column(Float, nullable=False)
    cv_auc_mean   = Column(Float, nullable=True)
    cv_auc_std    = Column(Float, nullable=True)

    # Serialised confusion matrix + feature importance
    confusion_matrix    = Column(JSON, nullable=True)
    feature_importance  = Column(JSON, nullable=True)
    dataset_stats       = Column(JSON, nullable=True)   # n_samples, default_rate, …


# ── Audit Logs ────────────────────────────────────────────────────────────────

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id          = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id     = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    event_type  = Column(String(100), nullable=False)   # USER_LOGIN, PREDICTION_MADE …
    entity_type = Column(String(50), nullable=True)     # User, LoanApplication …
    entity_id   = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    ip_address  = Column(String(45), nullable=True)     # supports IPv6
    extra        = Column(JSON, nullable=True)
    created_at  = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="audit_logs")
