"""
endpoints/auth.py
=================
Authentication endpoints.

POST /auth/register — create account
POST /auth/login    — obtain JWT tokens
GET  /auth/me       — get current user profile
"""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1_new.deps import get_current_user
from app.core.security import create_access_token, create_refresh_token
from app.db.session import get_db
from app.models.orm import AuditLog, User
from app.schemas.schemas import MessageResponse, TokenResponse, UserLogin, UserOut, UserRegister
from app.services.auth_service import authenticate_user, create_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserOut, status_code=201)
async def register(
    payload: UserRegister,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> User:
    """Register a new applicant account."""
    user = await create_user(db, payload)
    db.add(AuditLog(
        user_id=user.id,
        event_type="USER_REGISTERED",
        entity_type="User",
        entity_id=str(user.id),
        description=f"New account: {user.email}",
        ip_address=request.client.host if request.client else None,
    ))
    return user


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: UserLogin,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Authenticate and return access + refresh tokens."""
    user = await authenticate_user(db, payload.email, payload.password)
    db.add(AuditLog(
        user_id=user.id,
        event_type="USER_LOGIN",
        entity_type="User",
        entity_id=str(user.id),
        description="Successful login",
        ip_address=request.client.host if request.client else None,
    ))
    return {
        "access_token":  create_access_token(str(user.id)),
        "refresh_token": create_refresh_token(str(user.id)),
        "token_type":    "bearer",
    }


@router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)) -> User:
    """Return the authenticated user's profile."""
    return current_user
