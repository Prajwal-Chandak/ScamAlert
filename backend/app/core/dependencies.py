"""FastAPI dependencies for authentication, role-based access control (RBAC), and session retrieval."""

from typing import Optional
from fastapi import Depends, Header, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import jwt
from app.core.database import get_db
from app.core.exceptions import AuthenticationFailedException, PermissionDeniedException
from app.core.security import decode_token
from app.models.user import User


async def get_current_user(
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Validate Bearer JWT access token and return current active authenticated user."""
    if not authorization or not authorization.startswith("Bearer "):
        raise AuthenticationFailedException("Missing or invalid Authorization header. Expected 'Bearer <token>'.")

    token = authorization.split(" ", 1)[1].strip()
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            raise AuthenticationFailedException("Invalid token type. Expected access token.")
        user_id = payload.get("sub")
        if not user_id:
            raise AuthenticationFailedException("Token subject payload is missing.")
    except jwt.ExpiredSignatureError:
        raise AuthenticationFailedException("Access token has expired. Please refresh your session.")
    except jwt.PyJWTError:
        raise AuthenticationFailedException("Could not validate credentials.")

    # Retrieve user from database
    result = await db.execute(select(User).where(User.id == str(user_id)))
    user = result.scalars().first()
    if not user:
        raise AuthenticationFailedException("User not found.")
    if not user.is_active:
        raise AuthenticationFailedException("User account is disabled or deactivated.")

    return user


async def get_optional_current_user(
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    """Retrieve authenticated user if Authorization header is present, else return None."""
    if not authorization or not authorization.startswith("Bearer "):
        return None
    try:
        return await get_current_user(authorization=authorization, db=db)
    except Exception:
        return None


def require_role(*allowed_roles: str):
    """Enforce that current authenticated user possesses one of the specified roles."""

    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise PermissionDeniedException(
                f"Operation requires one of the following roles: {', '.join(allowed_roles)}. "
                f"Current role: '{current_user.role}'."
            )
        return current_user

    return role_checker


# Role-specific guards
require_moderator = require_role("moderator", "admin")
require_admin = require_role("admin")
