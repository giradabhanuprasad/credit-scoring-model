"""
services/loan_service.py
"""
from uuid import UUID
import math

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.ml.predictor import predictor
from app.models.orm import AuditLog, CreditScore, LoanApplication
from app.schemas.schemas import LoanApplicationCreate


async def create_application(
    db: AsyncSession,
    user_id: UUID,
    payload: LoanApplicationCreate,
    ip_address: str = "0.0.0.0",
) -> LoanApplication:
    # 1. Persist the application
    app = LoanApplication(
        user_id=user_id,
        status="processing",
        age=payload.age,
        annual_income=payload.annual_income,
        employment_years=payload.employment_years,
        num_credit_lines=payload.num_credit_lines,
        credit_utilization=payload.credit_utilization,
        num_late_payments=payload.num_late_payments,
        num_derogatory_marks=payload.num_derogatory_marks,
        total_debt=payload.total_debt,
        monthly_expenses=payload.monthly_expenses,
        savings_balance=payload.savings_balance,
        num_credit_inquiries=payload.num_credit_inquiries,
        loan_to_income_ratio=payload.loan_to_income_ratio,
        debt_to_income_ratio=payload.debt_to_income_ratio,
        payment_history_score=payload.payment_history_score,
        credit_age_months=payload.credit_age_months,
        num_accounts=payload.num_accounts,
        loan_amount=payload.loan_amount,
        loan_purpose=payload.loan_purpose,
    )
    db.add(app)
    await db.flush()

    # 2. Run ML inference
    raw_features = {
        "age": payload.age,
        "annual_income": payload.annual_income,
        "employment_years": payload.employment_years,
        "num_credit_lines": payload.num_credit_lines,
        "credit_utilization": payload.credit_utilization,
        "num_late_payments": payload.num_late_payments,
        "num_derogatory_marks": payload.num_derogatory_marks,
        "total_debt": payload.total_debt,
        "monthly_expenses": payload.monthly_expenses,
        "savings_balance": payload.savings_balance,
        "num_credit_inquiries": payload.num_credit_inquiries,
        "loan_to_income_ratio": payload.loan_to_income_ratio,
        "debt_to_income_ratio": payload.debt_to_income_ratio,
        "payment_history_score": payload.payment_history_score,
        "credit_age_months": payload.credit_age_months,
        "num_accounts": payload.num_accounts,
    }
    result = predictor.predict(raw_features, model_name="random_forest")

    # 3. Persist credit score
    cs = CreditScore(
        application_id=app.id,
        score=result["score"],
        credit_band=result["credit_band"],
        risk_label=result["risk_label"],
        default_probability=result["default_probability"],
        creditworthy_probability=result["creditworthy_probability"],
        model_used=result["model_used"],
        model_version=result["model_version"],
        shap_values={f["feature"]: f["shap_value"] for f in result["top_factors"]},
        top_factors=result["top_factors"],
        recommendation=result["recommendation"],
    )
    db.add(cs)

    # 4. Update status
    app.status = "approved" if result["risk_label"] == "LOW RISK" else "review"

    # 5. Audit log
    log = AuditLog(
        user_id=user_id,
        event_type="PREDICTION_MADE",
        entity_type="LoanApplication",
        entity_id=str(app.id),
        description=f"Credit score {result['score']} ({result['risk_label']})",
        ip_address=ip_address,
        extra={"score": result["score"], "band": result["credit_band"]},
    )
    db.add(log)
    await db.commit()

    # 6. Reload with credit_score relationship
    result_app = await db.execute(
        select(LoanApplication)
        .options(selectinload(LoanApplication.credit_score))
        .where(LoanApplication.id == app.id)
    )
    return result_app.scalar_one()


async def get_application(
    db: AsyncSession, application_id: UUID, user_id: UUID
) -> LoanApplication:
    result = await db.execute(
        select(LoanApplication)
        .options(selectinload(LoanApplication.credit_score))
        .where(
            LoanApplication.id == application_id,
            LoanApplication.user_id == user_id,
        )
    )
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found.")
    return app


async def list_applications(
    db: AsyncSession,
    user_id: UUID,
    page: int = 1,
    page_size: int = 20,
):
    offset = (page - 1) * page_size

    count_result = await db.execute(
        select(func.count()).where(LoanApplication.user_id == user_id)
    )
    total = count_result.scalar_one()

    apps_result = await db.execute(
        select(LoanApplication)
        .options(selectinload(LoanApplication.credit_score))
        .where(LoanApplication.user_id == user_id)
        .order_by(LoanApplication.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    apps = apps_result.scalars().all()

    return apps, total