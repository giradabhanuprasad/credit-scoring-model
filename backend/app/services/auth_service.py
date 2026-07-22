"""
services/auth_service.py
========================
Business logic for user registration, authentication, and retrieval.
All DB operations are async; passwords are bcrypt-hashed at this layer.
"""
from typing import Optional, Union
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash, verify_password
from app.models.orm import User
from app.schemas.schemas import UserRegister


async def create_user(db: AsyncSession, payload: UserRegister) -> User:
    """
    Register a new user.

    Raises:
        HTTPException 409: if the email is already registered.
    """
    result = await db.execute(select(User).where(User.email == payload.email.lower()))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name.strip(),
        hashed_password=get_password_hash(payload.password),
    )
    db.add(user)
    await db.flush()  # flush to get the generated UUID
    return user


async def authenticate_user(db: AsyncSession, email: str, password: str) -> User:
    """
    Verify credentials and return the user.

    Raises:
        HTTPException 401: on invalid credentials or inactive account.
    """
    result = await db.execute(select(User).where(User.email == email.lower()))
    user = result.scalar_one_or_none()

    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled. Contact support.",
        )
    return user


async def get_user_by_id(db: AsyncSession, user_id: UUID) -> User:
    """
    Fetch a user by primary key.

    Raises:
        HTTPException 404: if the user does not exist.
    """
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    return user
