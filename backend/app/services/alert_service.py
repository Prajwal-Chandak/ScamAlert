"""Early warning community alerts, notifications, and device token registration service."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import EntityNotFoundException, PermissionDeniedException
from app.models.alert import Alert, Notification
from app.models.user import RegisteredDevice, User
from app.schemas.alert import AlertCreate, AlertOut, DeviceRegisterRequest, NotificationOut
from app.services.fcm_service import broadcast_topic_alert, send_device_notification


async def create_alert(
    db: AsyncSession,
    payload: AlertCreate,
) -> Tuple[AlertOut, Dict[str, Any]]:
    """Create a new early warning alert and dispatch push notifications via FCM."""
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(hours=payload.expires_in_hours)

    alert = Alert(
        campaign_id=payload.campaign_id,
        title=payload.title.strip(),
        alert_level=payload.alert_level.strip().lower(),
        category=payload.category.strip().lower(),
        target_region=payload.target_region.strip(),
        message=payload.message.strip(),
        indicators_preview=payload.indicators_preview,
        is_active=True,
        expires_at=expires_at,
        created_at=now,
    )
    db.add(alert)
    await db.flush()

    # Create in-app system notification broadcast
    notif = Notification(
        user_id=None,
        alert_id=alert.id,
        title=alert.title,
        body=alert.message,
        notification_type="alert",
        is_read=False,
        data_payload={
            "alert_id": alert.id,
            "category": alert.category,
            "level": alert.alert_level,
            "region": alert.target_region,
        },
        created_at=now,
    )
    db.add(notif)

    # Query active registered devices for push notification delivery
    dev_query = select(RegisteredDevice.fcm_token).where(RegisteredDevice.is_active.is_(True))
    dev_res = await db.execute(dev_query)
    tokens = dev_res.scalars().all()

    # Dispatch FCM topic alert
    topic_res = await broadcast_topic_alert(
        topic=f"alerts_{payload.target_region.lower()}",
        title=alert.title,
        body=alert.message,
        data_payload={"alert_id": alert.id, "level": alert.alert_level},
    )

    # Dispatch to sample tokens
    dispatched_count = 0
    for tok in tokens[:50]:
        await send_device_notification(
            token=tok,
            title=alert.title,
            body=alert.message,
            data_payload={"alert_id": alert.id},
        )
        dispatched_count += 1

    fcm_report = {
        "devices_targeted": len(tokens),
        "dispatched_count": dispatched_count,
        "topic_status": topic_res.get("status"),
        "fcm_configured": topic_res.get("status") != "NOT_CONFIGURED",
        "fcm_message": topic_res.get("message"),
    }

    await db.commit()
    await db.refresh(alert)

    alert_out = AlertOut(
        id=alert.id,
        campaign_id=alert.campaign_id,
        title=alert.title,
        alert_level=alert.alert_level,
        category=alert.category,
        target_region=alert.target_region,
        message=alert.message,
        indicators_preview=alert.indicators_preview or [],
        is_active=alert.is_active,
        expires_at=alert.expires_at,
        created_at=alert.created_at,
    )

    return alert_out, fcm_report


async def list_active_alerts(
    db: AsyncSession,
    region: Optional[str] = None,
    category: Optional[str] = None,
    page: int = 1,
    size: int = 20,
) -> Tuple[List[AlertOut], int]:
    """Retrieve active early warning alerts that have not expired."""
    now = datetime.now(timezone.utc)
    query = select(Alert).where(Alert.is_active.is_(True), Alert.expires_at > now)
    count_query = select(func.count(Alert.id)).where(Alert.is_active.is_(True), Alert.expires_at > now)

    if region and region != "ALL":
        query = query.where(or_(Alert.target_region == region, Alert.target_region == "ALL"))
        count_query = count_query.where(or_(Alert.target_region == region, Alert.target_region == "ALL"))
    if category:
        query = query.where(Alert.category == category.lower())
        count_query = count_query.where(Alert.category == category.lower())

    total = (await db.execute(count_query)).scalar() or 0

    query = query.order_by(Alert.created_at.desc()).offset((page - 1) * size).limit(size)
    result = await db.execute(query)
    alerts = result.scalars().all()

    items = [
        AlertOut(
            id=a.id,
            campaign_id=a.campaign_id,
            title=a.title,
            alert_level=a.alert_level,
            category=a.category,
            target_region=a.target_region,
            message=a.message,
            indicators_preview=a.indicators_preview or [],
            is_active=a.is_active,
            expires_at=a.expires_at,
            created_at=a.created_at,
        )
        for a in alerts
    ]
    return items, total


async def list_user_notifications(
    db: AsyncSession,
    user: User,
    page: int = 1,
    size: int = 20,
) -> Tuple[List[NotificationOut], int]:
    """Retrieve personal and broadcast in-app notifications for the user."""
    query = select(Notification).where(
        or_(Notification.user_id == user.id, Notification.user_id.is_(None))
    )
    count_query = select(func.count(Notification.id)).where(
        or_(Notification.user_id == user.id, Notification.user_id.is_(None))
    )

    total = (await db.execute(count_query)).scalar() or 0

    query = query.order_by(Notification.created_at.desc()).offset((page - 1) * size).limit(size)
    result = await db.execute(query)
    notifications = result.scalars().all()

    items = [
        NotificationOut(
            id=n.id,
            user_id=n.user_id,
            alert_id=n.alert_id,
            title=n.title,
            body=n.body,
            notification_type=n.notification_type,
            is_read=n.is_read,
            data_payload=n.data_payload or {},
            created_at=n.created_at,
        )
        for n in notifications
    ]
    return items, total


async def mark_notification_as_read(
    db: AsyncSession,
    notification_id: str,
    user: User,
) -> NotificationOut:
    """Mark a notification as read."""
    result = await db.execute(select(Notification).where(Notification.id == notification_id))
    n = result.scalars().first()
    if not n:
        raise EntityNotFoundException("Notification", notification_id)

    if n.user_id and n.user_id != user.id:
        raise PermissionDeniedException("You do not own this notification.")

    n.is_read = True
    await db.commit()
    await db.refresh(n)

    return NotificationOut(
        id=n.id,
        user_id=n.user_id,
        alert_id=n.alert_id,
        title=n.title,
        body=n.body,
        notification_type=n.notification_type,
        is_read=n.is_read,
        data_payload=n.data_payload or {},
        created_at=n.created_at,
    )


async def register_device_token(
    db: AsyncSession,
    user: Optional[User],
    payload: DeviceRegisterRequest,
) -> bool:
    """Register or refresh an FCM device token."""
    result = await db.execute(
        select(RegisteredDevice).where(RegisteredDevice.fcm_token == payload.fcm_token)
    )
    device = result.scalars().first()

    now = datetime.now(timezone.utc)
    if device:
        device.user_id = user.id if user else device.user_id
        device.device_type = payload.device_type.lower()
        device.device_model = payload.device_model
        device.app_version = payload.app_version
        device.is_active = True
        device.last_seen_at = now
    else:
        device = RegisteredDevice(
            user_id=user.id if user else None,
            fcm_token=payload.fcm_token,
            device_type=payload.device_type.lower(),
            device_model=payload.device_model,
            app_version=payload.app_version,
            is_active=True,
            last_seen_at=now,
        )
        db.add(device)

    await db.commit()
    return True
