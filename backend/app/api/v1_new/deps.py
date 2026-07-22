from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid

from app.core.security import decode_token
from app.db.session import get_db
from app.models.orm import User

bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    try:
        payload = decode_token(credentials.credentials)
        user_id: str = payload.get("sub")
        token_type: str = payload.get("type")
        print(f"DEBUG: user_id={user_id}, type={token_type}")

        if user_id is None:
            raise HTTPException(status_code=401, detail="No user_id in token")

        # Convert to UUID
        user_uuid = uuid.UUID(user_id)
        print(f"DEBUG: user_uuid={user_uuid}")

        result = await db.execute(select(User).where(User.id == user_uuid))
        user = result.scalar_one_or_none()
        print(f"DEBUG: user={user}")

        if not user:
            raise HTTPException(status_code=404, detail="User not found in DB")

        print(f"DEBUG: is_active={user.is_active}, role={user.role}")
        return user

    except JWTError as e:
        print(f"DEBUG: JWTError={e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"JWT Error: {str(e)}",
        )


async def get_current_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required.",
        )
    return current_user