"""User profile and preferences management endpoints under /api/v1/users."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import (
    UserOut,
    UserPreferencesOut,
    UserPreferencesUpdate,
    UserProfileUpdate,
)
from app.services import auth_service

router = APIRouter()


@router.get(
    "/profile",
    response_model=UserOut,
    status_code=status.HTTP_200_OK,
    summary="Get user profile",
)
async def get_profile(
    current_user: User = Depends(get_current_user),
):
    """Retrieve full profile information for the authenticated user."""
    return UserOut.model_validate(current_user)


@router.patch(
    "/profile",
    response_model=UserOut,
    status_code=status.HTTP_200_OK,
    summary="Update user profile",
)
async def update_profile(
    payload: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update name or phone number on current user profile."""
    return await auth_service.update_user_profile(
        db=db,
        user=current_user,
        payload=payload,
    )


@router.get(
    "/preferences",
    response_model=UserPreferencesOut,
    status_code=status.HTTP_200_OK,
    summary="Get user notification preferences",
)
async def get_preferences(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve delivery channels and alert subscriptions for current user."""
    return await auth_service.get_user_preferences(
        db=db,
        user=current_user,
    )


@router.patch(
    "/preferences",
    response_model=UserPreferencesOut,
    status_code=status.HTTP_200_OK,
    summary="Update user notification preferences",
)
async def update_preferences(
    payload: UserPreferencesUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update notification channels, region filter, and subscribed categories."""
    return await auth_service.update_user_preferences(
        db=db,
        user=current_user,
        payload=payload,
    )
