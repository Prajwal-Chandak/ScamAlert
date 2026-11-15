"""Early warning alerts, notification delivery, and device token registration tests."""

from datetime import datetime, timedelta, timezone
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.alert import Alert, Notification
from app.models.user import User


@pytest.mark.asyncio
async def test_alerts_feed_and_filtering(client: AsyncClient, db_session: AsyncSession):
    """Test retrieving active early warning community alerts."""
    # Seed active alert
    alert = Alert(
        title="Urgent: Surge in Fake Electricity Cut-off SMS in Maharashtra",
        alert_level="critical",
        category="electricity_bill",
        target_region="Maharashtra",
        message="Citizens are advised NOT to download update.apk or call unauthorized numbers.",
        indicators_preview=[{"type": "phone", "value": "+91 98****1234"}],
        is_active=True,
        expires_at=datetime.now(timezone.utc) + timedelta(days=3),
    )
    db_session.add(alert)
    await db_session.commit()

    res = await client.get("/api/v1/alerts?region=Maharashtra")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] >= 1
    assert any("Electricity Cut-off" in item["title"] for item in data["items"])


@pytest.mark.asyncio
async def test_user_notification_and_mark_read(
    client: AsyncClient,
    normal_user_headers: dict,
    db_session: AsyncSession,
):
    """Test retrieving notifications and marking them as read."""
    # Retrieve normal user id
    me_res = await client.get("/api/v1/auth/me", headers=normal_user_headers)
    user_id = me_res.json()["id"]

    # Seed notification
    notif = Notification(
        user_id=user_id,
        title="Report Verified by Community",
        body="Your report on 'Fake Electricity SMS' has been verified by moderators. +15 Karma awarded.",
        notification_type="report_update",
        is_read=False,
    )
    db_session.add(notif)
    await db_session.commit()

    # List notifications
    list_res = await client.get("/api/v1/alerts/notifications", headers=normal_user_headers)
    assert list_res.status_code == 200
    items = list_res.json()["items"]
    assert any(n["id"] == notif.id for n in items)

    # Mark as read
    read_res = await client.patch(
        f"/api/v1/alerts/notifications/{notif.id}/read",
        headers=normal_user_headers,
    )
    assert read_res.status_code == 200
    assert read_res.json()["is_read"] is True


@pytest.mark.asyncio
async def test_register_fcm_device_token(client: AsyncClient, normal_user_headers: dict):
    """Test registering an FCM device push token."""
    payload = {
        "fcm_token": "fcm_test_token_abcdef1234567890",
        "device_type": "android",
        "device_model": "Pixel 8 Pro",
        "app_version": "1.0.0",
    }
    res = await client.post("/api/v1/alerts/devices", json=payload, headers=normal_user_headers)
    assert res.status_code == 200
    assert "registered successfully" in res.json()["message"]
