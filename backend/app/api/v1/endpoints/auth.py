"""Authentication endpoints under /api/v1/auth."""

from typing import Optional
from fastapi import APIRouter, Depends, Header, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import (
    ForgotPasswordRequest,
    ResetPasswordRequest,
    TokenRefreshRequest,
    TokenResponse,
    UserLogin,
    UserOut,
    UserRegister,
)
from app.schemas.common import MessageResponse
from app.services import auth_service

router = APIRouter()


@router.post(
    "/register",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new citizen account",
)
async def register(
    payload: UserRegister,
    db: AsyncSession = Depends(get_db),
):
    """Register a new user account with secure Argon2id password hashing."""
    return await auth_service.register_user(db=db, payload=payload)


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="User login and token issuance",
)
async def login(
    payload: UserLogin,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Authenticate user credentials and receive JWT access token and refresh token."""
    client_ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    return await auth_service.login_user(
        db=db,
        payload=payload,
        client_ip=client_ip,
        user_agent=user_agent,
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Exchange refresh token for a new access token",
)
async def refresh_token(
    payload: TokenRefreshRequest,
    db: AsyncSession = Depends(get_db),
):
    """Rotate refresh token and issue new session access credentials."""
    return await auth_service.refresh_user_token(db=db, refresh_token=payload.refresh_token)


@router.post(
    "/logout",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Logout and revoke active session",
)
async def logout(
    payload: Optional[TokenRefreshRequest] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Revoke user refresh token session."""
    refresh_tok = payload.refresh_token if payload else None
    await auth_service.logout_user(db=db, user=current_user, refresh_token=refresh_tok)
    return MessageResponse(message="Successfully logged out and revoked session.")


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Initiate password reset workflow",
)
async def forgot_password(
    payload: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    """Generate secure password reset token."""
    token = await auth_service.initiate_forgot_password(db=db, payload=payload)
    return MessageResponse(
        message=f"If an account matches that email address, reset instructions have been dispatched. (Token for testing: {token})"
    )


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Reset password using verification token",
)
async def reset_password(
    payload: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    """Verify reset token and update account password."""
    await auth_service.complete_reset_password(db=db, payload=payload)
    return MessageResponse(message="Password reset successfully. Please log in with your new password.")


@router.get(
    "/me",
    response_model=UserOut,
    status_code=status.HTTP_200_OK,
    summary="Get current user details",
)
async def get_me(
    current_user: User = Depends(get_current_user),
):
    """Retrieve identity of currently authenticated user."""
    return UserOut.model_validate(current_user)


@router.delete(
    "/account",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Permanently delete user account",
)
async def delete_account(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete current user account and credentials."""
    await auth_service.delete_user_account(db=db, user=current_user)
    return MessageResponse(message="Your account has been permanently deleted.")
