"""Early warning community alerts and notifications under /api/v1/alerts."""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user, get_optional_current_user, require_admin
from app.models.user import User
from app.schemas.alert import AlertCreate, AlertOut, DeviceRegisterRequest, NotificationOut
from app.schemas.common import MessageResponse, PaginatedResponse
from app.services import alert_service

router = APIRouter()


@router.get(
    "",
    response_model=PaginatedResponse[AlertOut],
    status_code=status.HTTP_200_OK,
    summary="List active early warning community alerts",
)
async def list_alerts(
    region: Optional[str] = Query(None, description="Filter by target region or state"),
    category: Optional[str] = Query(None, description="Filter by scam category"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve active early warning broadcasts across targeted regions."""
    items, total = await alert_service.list_active_alerts(
        db=db,
        region=region,
        category=category,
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


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Create and broadcast an early warning community alert (Admin only)",
)
async def create_alert(
    payload: AlertCreate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    """Create a new early warning alert and dispatch push notifications via FCM."""
    alert_out, fcm_report = await alert_service.create_alert(db=db, payload=payload)
    return {
        "id": alert_out.id,
        "title": alert_out.title,
        "alert": alert_out,
        "fcm_dispatched": fcm_report.get("topic_dispatch", {}).get("success", False),
        "fcm_error": fcm_report.get("topic_dispatch", {}).get("message"),
        "devices_targeted": fcm_report.get("devices_targeted", 0),
        "fcm_dispatch": fcm_report,
    }


@router.get(
    "/notifications",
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
    "/notifications/{notification_id}/read",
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


@router.post(
    "/devices",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Register FCM push notification device token",
)
async def register_device(
    payload: DeviceRegisterRequest,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Register or refresh mobile/web FCM device push token."""
    await alert_service.register_device_token(
        db=db,
        user=current_user,
        payload=payload,
    )
    return MessageResponse(message="Device token registered successfully.")
