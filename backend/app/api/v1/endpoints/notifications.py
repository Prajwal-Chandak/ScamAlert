"""Notification direct endpoints under /api/v1/notifications."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.alert import NotificationOut
from app.schemas.common import PaginatedResponse
from app.services import alert_service

router = APIRouter()


@router.get(
    "",
    response_model=PaginatedResponse[NotificationOut],
    status_code=status.HTTP_200_OK,
    summary="List current user notifications",
)
async def list_notifications(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve personal and targeted alert notifications for the authenticated user."""
    items, total = await alert_service.list_user_notifications(
        db=db,
        user=current_user,
        page=page,
        size=size,
    )
    total_pages = (total + size - 1) // size if total > 0 else 0
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        size=size,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_prev=page > 1,
    )


@router.patch(
    "/{notification_id}/read",
    response_model=NotificationOut,
    status_code=status.HTTP_200_OK,
    summary="Mark notification as read",
)
async def mark_read(
    notification_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update notification status to read."""
    return await alert_service.mark_notification_as_read(
        db=db,
        notification_id=notification_id,
        user=current_user,
    )
