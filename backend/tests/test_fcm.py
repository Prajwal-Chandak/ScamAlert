"""Tests for Firebase Cloud Messaging integration and targeted alert broadcasts."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.fcm_service import (
    is_fcm_configured,
    send_device_notification,
    broadcast_topic_alert,
)


@pytest.mark.asyncio
async def test_fcm_unconfigured_state():
    """Verify FCM service reports unconfigured state without credentials file."""
    # By default, without FIREBASE_CREDENTIALS_PATH, is_fcm_configured should be False or True only if file exists
    configured, reason = is_fcm_configured()
    assert isinstance(configured, bool)

    # When unconfigured, send_device_notification should return unconfigured status, not crash
    if not configured:
        res = await send_device_notification(
            token="fake_fcm_token_123",
            title="Emergency Scam Alert",
            body="New electricity fraud campaign detected.",
        )
        assert res["success"] is False
        assert res["status"] == "NOT_CONFIGURED"


@pytest.mark.asyncio
async def test_admin_create_alert_broadcast(
    client: AsyncClient,
    admin_headers: dict,
    normal_user_headers: dict,
):
    """Verify admin can broadcast threat alert with FCM status, while normal user is forbidden."""
    payload = {
        "title": "National Warning: Fake PM Kisan Subsidy APK Distribution",
        "alert_level": "critical",
        "category": "phishing",
        "target_region": "National",
        "message": "Do not install any pmkisan_direct.apk received over SMS or WhatsApp.",
    }

    # 1. Normal user should get 403 Forbidden
    res_user = await client.post("/api/v1/alerts", json=payload, headers=normal_user_headers)
    assert res_user.status_code == 403

    # 2. Administrator can broadcast
    res_admin = await client.post("/api/v1/alerts", json=payload, headers=admin_headers)
    assert res_admin.status_code == 201
    data = res_admin.json()

    assert data["title"] == payload["title"]
    assert "fcm_dispatched" in data
    assert "devices_targeted" in data
