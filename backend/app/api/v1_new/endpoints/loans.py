"""
endpoints/loans.py
==================
Loan application endpoints (authenticated).

POST /loans/             — submit a new application (triggers ML scoring)
GET  /loans/             — list user's applications (paginated)
GET  /loans/{id}         — get full application detail + credit score
GET  /loans/{id}/explain — get full SHAP explanation for an application
"""

import math

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1_new.deps import get_current_user
from app.db.session import get_db
from app.models.orm import User
from app.schemas.schemas import (
    LoanApplicationCreate, LoanApplicationDetail, LoanApplicationOut,
    PaginatedResponse,
)
from app.services.loan_service import (
    create_application, get_application, list_applications,
)

router = APIRouter(prefix="/loans", tags=["Loan Applications"])


@router.post("/", response_model=LoanApplicationDetail, status_code=201)
async def submit_application(
    payload: LoanApplicationCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Submit a loan application.
    Triggers synchronous ML credit scoring and returns the full result
    including credit score, risk label, and SHAP explanation.
    """
    ip = request.client.host if request.client else "0.0.0.0"
    app = await create_application(db, current_user.id, payload, ip_address=ip)
    return app


@router.get("/", response_model=PaginatedResponse)
async def list_my_applications(
    page:      int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return paginated list of the current user's applications."""
    apps, total = await list_applications(db, current_user.id, page, page_size)
    return {
        "items":       [LoanApplicationOut.model_validate(a) for a in apps],
        "total":       total,
        "page":        page,
        "page_size":   page_size,
        "total_pages": math.ceil(total / page_size) if total else 1,
    }


@router.get("/{application_id}", response_model=LoanApplicationDetail)
async def get_application_detail(
    application_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return full detail for a single application, including SHAP factors."""
    app = await get_application(db, application_id, current_user.id)
    return app
