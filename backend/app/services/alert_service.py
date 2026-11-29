"""Early warning community alerts, notifications, and device token registration service."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import BusinessLogicException, EntityNotFoundException, PermissionDeniedException
from app.models.alert import Alert, Notification
from app.models.report import ModerationLog
from app.models.user import RegisteredDevice, User, UserPreference
from app.schemas.alert import (
    AlertCreate,
    AlertLifecycleTransitionRequest,
    AlertOut,
    DeviceRegisterRequest,
    NotificationOut,
)
from app.services.early_warning_service import SEVERITY_MAP
from app.services.fcm_service import broadcast_topic_alert, send_device_notification
from app.services.realtime_bus import publish_event

SEVERITY_RANK = {
    "informational": 1,
    "advisory": 2,
    "elevated_risk": 3,
    "high_risk": 4,
    "critical_verified_threat": 5,
}


def _to_alert_out(a: Alert) -> AlertOut:
    return AlertOut(
        id=a.id,
        campaign_id=a.campaign_id,
        title=a.title,
        alert_level=a.alert_level,
        severity=getattr(a, "severity", "advisory") or "advisory",
        lifecycle_status=getattr(a, "lifecycle_status", "published") or "published",
        category=a.category,
        target_region=a.target_region,
        message=a.message,
        evidence_summary=getattr(a, "evidence_summary", None),
        recommended_actions=getattr(a, "recommended_actions", None) or [],
        source_info=getattr(a, "source_info", None) or "ScamAlert Intelligence Desk",
        indicators_preview=a.indicators_preview or [],
        is_active=a.is_active,
        approved_by=getattr(a, "approved_by", None),
        published_at=getattr(a, "published_at", None),
        expires_at=a.expires_at,
        updated_at=getattr(a, "updated_at", None),
        created_at=a.created_at,
    )


def _is_within_quiet_hours(pref: Optional[UserPreference], now_utc: datetime) -> bool:
    """Check whether current UTC/IST time falls inside user's configured quiet hours."""
    if not pref or not pref.quiet_hours_start or not pref.quiet_hours_end:
        return False
    try:
        sh, sm = map(int, pref.quiet_hours_start.split(":"))
        eh, em = map(int, pref.quiet_hours_end.split(":"))
        # Convert UTC to IST (+5:30) as default local reference if needed
        local_dt = now_utc + timedelta(hours=5, minutes=30)
        cur_m = local_dt.hour * 60 + local_dt.minute
        start_m = sh * 60 + sm
        end_m = eh * 60 + em
        if start_m <= end_m:
            return start_m <= cur_m <= end_m
        return cur_m >= start_m or cur_m <= end_m
    except Exception:
        return False


async def _dispatch_published_alert(
    db: AsyncSession,
    alert: Alert,
) -> Dict[str, Any]:
    """Create in-app notification and dispatch targeted FCM push notifications for a published alert."""
    now = datetime.now(timezone.utc)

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
            "severity": alert.severity,
            "region": alert.target_region,
        },
        created_at=now,
    )
    db.add(notif)

    # Query active registered devices + user preferences for personalized targeting
    dev_query = select(RegisteredDevice).where(RegisteredDevice.is_active.is_(True))
    devices = (await db.execute(dev_query)).scalars().all()

    pref_map: Dict[str, UserPreference] = {}
    user_ids = [d.user_id for d in devices if d.user_id]
    if user_ids:
        pref_res = await db.execute(select(UserPreference).where(UserPreference.user_id.in_(user_ids)))
        for p in pref_res.scalars().all():
            pref_map[p.user_id] = p

    alert_rank = SEVERITY_RANK.get(alert.severity, 2)
    targeted_devices: List[RegisteredDevice] = []
    skipped_preferences = 0

    for dev in devices:
        pref = pref_map.get(dev.user_id) if dev.user_id else None
        if pref:
            if not pref.notify_push:
                skipped_preferences += 1
                continue
            if pref.preferred_region != "ALL" and alert.target_region != "ALL" and pref.preferred_region.lower() != alert.target_region.lower():
                skipped_preferences += 1
                continue
            if pref.subscribed_categories and alert.category.lower() not in [c.lower() for c in pref.subscribed_categories]:
                skipped_preferences += 1
                continue
            min_rank = SEVERITY_RANK.get(getattr(pref, "min_severity", "advisory"), 2)
            if alert_rank < min_rank:
                skipped_preferences += 1
                continue
            # Respect quiet hours unless critical_verified_threat
            if alert_rank < 5 and _is_within_quiet_hours(pref, now):
                skipped_preferences += 1
                continue
        targeted_devices.append(dev)

    # Dispatch FCM topic alert
    topic_res = await broadcast_topic_alert(
        topic=f"alerts_{alert.target_region.lower()}",
        title=alert.title,
        body=alert.message,
        data_payload={"alert_id": alert.id, "level": alert.alert_level, "severity": alert.severity},
    )

    delivered_count = 0
    failed_count = 0
    deactivated_tokens = 0

    for dev in targeted_devices[:50]:
        res = await send_device_notification(
            token=dev.fcm_token,
            title=alert.title,
            body=alert.message,
            data_payload={"alert_id": alert.id, "category": alert.category},
        )
        if res.get("success"):
            delivered_count += 1
        else:
            failed_count += 1
            err_msg = (res.get("message") or "").lower()
            if "unregistered" in err_msg or "requested entity was not found" in err_msg or "invalid registration token" in err_msg:
                dev.is_active = False
                deactivated_tokens += 1

    # Push real-time SSE event to web dashboards
    await publish_event("alert_published", {
        "alert_id": alert.id,
        "title": alert.title,
        "category": alert.category,
        "severity": alert.severity,
        "target_region": alert.target_region,
        "published_at": now.isoformat(),
    })

    return {
        "devices_targeted": len(targeted_devices),
        "skipped_by_preferences": skipped_preferences,
        "delivered_count": delivered_count,
        "failed_count": failed_count,
        "deactivated_invalid_tokens": deactivated_tokens,
        "dispatched_count": delivered_count + failed_count,
        "topic_status": topic_res.get("status"),
        "fcm_configured": topic_res.get("status") != "NOT_CONFIGURED",
        "fcm_message": topic_res.get("message"),
        "topic_dispatch": topic_res,
    }


async def create_alert(
    db: AsyncSession,
    payload: AlertCreate,
) -> Tuple[AlertOut, Dict[str, Any]]:
    """Create an early warning alert (draft, pending_verification, approved, or published)."""
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(hours=payload.expires_in_hours)
    lvl = payload.alert_level.strip().lower()
    sev = (payload.severity or SEVERITY_MAP.get(lvl, "advisory")).strip().lower()
    l_status = (payload.lifecycle_status or "published").strip().lower()
    is_pub = l_status == "published"

    alert = Alert(
        campaign_id=payload.campaign_id,
        title=payload.title.strip(),
        alert_level=lvl,
        severity=sev,
        lifecycle_status=l_status,
        category=payload.category.strip().lower(),
        target_region=payload.target_region.strip(),
        message=payload.message.strip(),
        evidence_summary=payload.evidence_summary,
        recommended_actions=payload.recommended_actions or [],
        source_info=payload.source_info,
        indicators_preview=payload.indicators_preview,
        is_active=is_pub,
        published_at=now if is_pub else None,
        expires_at=expires_at,
        created_at=now,
    )
    db.add(alert)
    await db.flush()

    fcm_report: Dict[str, Any] = {
        "devices_targeted": 0,
        "dispatched_count": 0,
        "topic_dispatch": {"success": False, "status": "DRAFT_NOT_PUBLISHED"},
    }
    if is_pub:
        fcm_report = await _dispatch_published_alert(db, alert)

    await db.commit()
    await db.refresh(alert)

    return _to_alert_out(alert), fcm_report


async def transition_alert_lifecycle(
    db: AsyncSession,
    alert_id: str,
    moderator: User,
    payload: AlertLifecycleTransitionRequest,
) -> Tuple[AlertOut, Dict[str, Any]]:
    """Approve, publish, update, expire, or withdraw an alert with immutable audit logging."""
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalars().first()
    if not alert:
        raise EntityNotFoundException("Alert", alert_id)

    valid_targets = {"draft", "pending_verification", "approved", "published", "updated", "expired", "withdrawn"}
    target = payload.target_status.strip().lower()
    if target not in valid_targets:
        raise BusinessLogicException(f"Invalid lifecycle target status '{target}'.")

    now = datetime.now(timezone.utc)
    prev_status = alert.lifecycle_status
    alert.lifecycle_status = target
    alert.updated_at = now
    if payload.severity:
        alert.severity = payload.severity.strip().lower()
    if payload.message:
        alert.message = payload.message.strip()

    fcm_report: Dict[str, Any] = {"devices_targeted": 0, "dispatched_count": 0}

    if target == "approved":
        alert.approved_by = moderator.id
    elif target in ("published", "updated"):
        alert.approved_by = alert.approved_by or moderator.id
        alert.is_active = True
        alert.published_at = alert.published_at or now
        fcm_report = await _dispatch_published_alert(db, alert)
    elif target in ("expired", "withdrawn"):
        alert.is_active = False
        await publish_event("alert_withdrawn", {"alert_id": alert.id, "status": target})

    log = ModerationLog(
        moderator_id=moderator.id,
        action=f"alert_{target}",
        previous_status=prev_status,
        new_status=target,
        notes=f"[Alert {alert.id}] " + (payload.notes or f"Alert lifecycle transitioned to {target}."),
        created_at=now,
    )
    db.add(log)
    await db.commit()
    await db.refresh(alert)

    return _to_alert_out(alert), fcm_report


async def list_active_alerts(
    db: AsyncSession,
    region: Optional[str] = None,
    category: Optional[str] = None,
    page: int = 1,
    size: int = 20,
) -> Tuple[List[AlertOut], int]:
    """Retrieve active published early warning alerts that have not expired."""
    now = datetime.now(timezone.utc)
    query = select(Alert).where(
        Alert.is_active.is_(True),
        Alert.expires_at > now,
        Alert.lifecycle_status.in_(["published", "updated"]),
    )
    count_query = select(func.count(Alert.id)).where(
        Alert.is_active.is_(True),
        Alert.expires_at > now,
        Alert.lifecycle_status.in_(["published", "updated"]),
    )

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

    return [_to_alert_out(a) for a in alerts], total


async def list_all_alerts_management(
    db: AsyncSession,
    lifecycle_status: Optional[str] = None,
    page: int = 1,
    size: int = 30,
) -> Tuple[List[AlertOut], int]:
    """Retrieve all alerts across lifecycle stages for Moderator/Admin Alert Management."""
    query = select(Alert)
    count_query = select(func.count(Alert.id))
    if lifecycle_status:
        query = query.where(Alert.lifecycle_status == lifecycle_status.lower())
        count_query = count_query.where(Alert.lifecycle_status == lifecycle_status.lower())

    total = (await db.execute(count_query)).scalar() or 0
    result = await db.execute(query.order_by(Alert.created_at.desc()).offset((page - 1) * size).limit(size))
    return [_to_alert_out(a) for a in result.scalars().all()], total


async def unregister_device_token(db: AsyncSession, fcm_token: str, user: User) -> bool:
    """Deactivate or detach a device FCM token on logout or user opt-out."""
    res = await db.execute(select(RegisteredDevice).where(RegisteredDevice.fcm_token == fcm_token))
    dev = res.scalars().first()
    if not dev:
        return False
    if dev.user_id and dev.user_id != user.id and user.role != "admin":
        raise PermissionDeniedException("Cannot detach another user's device token.")
    dev.is_active = False
    dev.user_id = None
    await db.commit()
    return True


async def get_delivery_statistics(db: AsyncSession) -> Dict[str, Any]:
    """Return real database delivery statistics (zero fabricated counts)."""
    total_alerts = (await db.execute(select(func.count(Alert.id)))).scalar() or 0
    published_alerts = (await db.execute(select(func.count(Alert.id)).where(Alert.lifecycle_status.in_(["published", "updated"])))).scalar() or 0
    pending_alerts = (await db.execute(select(func.count(Alert.id)).where(Alert.lifecycle_status == "pending_verification"))).scalar() or 0
    total_notifs = (await db.execute(select(func.count(Notification.id)))).scalar() or 0
    active_devices = (await db.execute(select(func.count(RegisteredDevice.id)).where(RegisteredDevice.is_active.is_(True)))).scalar() or 0

    return {
        "total_alerts": int(total_alerts),
        "published_alerts": int(published_alerts),
        "pending_verification_alerts": int(pending_alerts),
        "in_app_notifications_created": int(total_notifs),
        "active_registered_devices": int(active_devices),
    }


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
