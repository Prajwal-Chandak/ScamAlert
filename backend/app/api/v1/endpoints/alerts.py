"""Early warning community alerts and notifications under /api/v1/alerts."""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import (
    get_current_user,
    get_optional_current_user,
    require_admin,
    require_moderator,
)
from app.models.user import User
from app.schemas.alert import (
    AlertCreate,
    AlertLifecycleTransitionRequest,
    AlertOut,
    DeviceRegisterRequest,
    NotificationOut,
)
from app.schemas.common import MessageResponse, PaginatedResponse
from app.services import alert_service, early_warning_service
from app.services.realtime_bus import subscribe_sse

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


@router.delete(
    "/devices/{fcm_token}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Deactivate FCM device token on logout",
)
async def unregister_device(
    fcm_token: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Detach and deactivate an FCM device push token."""
    await alert_service.unregister_device_token(db=db, fcm_token=fcm_token, user=current_user)
    return MessageResponse(message="Device token deactivated.")


@router.get(
    "/stream",
    status_code=status.HTTP_200_OK,
    summary="Real-time Server-Sent Events (SSE) stream for live alerts and moderation telemetry",
)
async def alerts_sse_stream():
    """Stream real-time threat alert publications, surge candidates, and moderation updates."""
    return StreamingResponse(
        subscribe_sse(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get(
    "/surges",
    status_code=status.HTTP_200_OK,
    summary="Analyze emerging fraud surges and campaign velocity (Moderator/Admin)",
)
async def get_emerging_surges(
    window_hours: Optional[int] = Query(None, ge=1, le=168),
    current_user: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    """Run velocity & baseline surge analysis across recent reports and recurring IOCs."""
    return await early_warning_service.detect_emerging_surges(db=db, window_hours=window_hours)


@router.post(
    "/surges/propose",
    status_code=status.HTTP_200_OK,
    summary="Propose pending_verification candidate alerts from detected surges (Moderator/Admin)",
)
async def propose_surge_alerts(
    window_hours: Optional[int] = Query(None, ge=1, le=168),
    current_user: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    """Detect surges and generate pending_verification alert candidates (requires approval to publish)."""
    surge_data = await early_warning_service.detect_emerging_surges(db=db, window_hours=window_hours)
    created_ids = []
    for s in surge_data.get("category_surges", []):
        candidate = await early_warning_service.propose_candidate_alert_from_surge(
            db=db,
            category=s["category"],
            report_count=s["report_count"],
            unique_reporters=s["unique_reporters"],
            velocity_ratio=s["velocity_ratio"],
            recurring_iocs=surge_data.get("recurring_indicators", [])[:3],
        )
        if candidate:
            created_ids.append(candidate.id)

    return {
        "surge_summary": surge_data,
        "candidates_created": len(created_ids),
        "candidate_alert_ids": created_ids,
    }


@router.get(
    "/management",
    response_model=PaginatedResponse[AlertOut],
    status_code=status.HTTP_200_OK,
    summary="List all alerts across lifecycle states for moderation management",
)
async def list_alerts_management(
    lifecycle_status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(30, ge=1, le=100),
    current_user: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
):
    """List draft, pending_verification, approved, published, expired, and withdrawn alerts."""
    items, total = await alert_service.list_all_alerts_management(
        db=db,
        lifecycle_status=lifecycle_status,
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
    "/{alert_id}/lifecycle",
    status_code=status.HTTP_200_OK,
    summary="Transition alert lifecycle status (approve, publish, update, expire, withdraw)",
)
async def transition_alert_status(
    alert_id: str,
    payload: AlertLifecycleTransitionRequest,
    current_user: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    """Moderate and transition an alert lifecycle status with audit logging and conditional FCM broadcast."""
    alert_out, fcm_report = await alert_service.transition_alert_lifecycle(
        db=db,
        alert_id=alert_id,
        moderator=current_user,
        payload=payload,
    )
    return {
        "alert": alert_out,
        "fcm_dispatched": fcm_report.get("topic_dispatch", {}).get("success", False),
        "devices_targeted": fcm_report.get("devices_targeted", 0),
        "fcm_dispatch": fcm_report,
    }


@router.get(
    "/delivery-stats",
    status_code=status.HTTP_200_OK,
    summary="Retrieve real notification and device registration telemetry (Moderator/Admin)",
)
async def get_alert_delivery_stats(
    current_user: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    """Return actual persisted alert, notification, and device registration counts."""
    return await alert_service.get_delivery_statistics(db=db)
