"""Role-Based Access Control (RBAC), authorization guards, and moderation workflow tests."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_unauthenticated_access_rejected(client: AsyncClient):
    """Test that protected endpoints reject missing credentials with 401."""
    res = await client.get("/api/v1/auth/me")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_normal_user_blocked_from_admin_endpoints(client: AsyncClient, normal_user_headers: dict):
    """Test that normal users cannot access admin overview or moderation queue."""
    # Attempt to access admin overview
    res = await client.get("/api/v1/admin/overview", headers=normal_user_headers)
    assert res.status_code == 403
    assert "Operation requires one of the following roles" in res.json()["detail"]


@pytest.mark.asyncio
async def test_moderator_access_to_overview_and_triage(client: AsyncClient, moderator_headers: dict):
    """Test that moderator can access overview and report triage queue."""
    # 1. Admin overview
    overview_res = await client.get("/api/v1/admin/overview", headers=moderator_headers)
    assert overview_res.status_code == 200
    data = overview_res.json()
    assert "total_users" in data
    assert "total_reports" in data

    # 2. Moderation reports queue
    queue_res = await client.get("/api/v1/admin/reports", headers=moderator_headers)
    assert queue_res.status_code == 200
    assert "items" in queue_res.json()


@pytest.mark.asyncio
async def test_moderator_review_workflow_and_audit_logging(
    client: AsyncClient,
    normal_user_headers: dict,
    moderator_headers: dict,
):
    """Test moderation workflow: verifying a report, updating status, and generating audit log."""
    # 1. Citizen submits report
    rep_res = await client.post(
        "/api/v1/reports",
        json={
            "title": "Suspicious Part-time Job WhatsApp Message",
            "description": "Offering Rs 5000 daily for rating Google Maps locations. Asked to pay deposit to hr@paytm.",
            "scam_type": "job_scam",
            "urgency_level": "medium",
            "financial_loss": 0.0,
            "currency": "INR",
            "incident_date": "2026-11-15",
        },
        headers=normal_user_headers,
    )
    report_id = rep_res.json()["id"]
    assert rep_res.json()["status"] == "submitted"

    # 2. Moderator reviews and verifies the report
    moderate_payload = {
        "status": "verified",
        "notes": "Verified against known Google Maps review task scam syndicated on Telegram.",
    }
    mod_res = await client.patch(
        f"/api/v1/admin/reports/{report_id}/moderate",
        json=moderate_payload,
        headers=moderator_headers,
    )
    assert mod_res.status_code == 200
    log_data = mod_res.json()

    assert log_data["report_id"] == report_id
    assert log_data["previous_status"] == "submitted"
    assert log_data["new_status"] == "verified"
    assert "Verified against known" in log_data["notes"]

    # 3. Verify public report status is now verified
    get_res = await client.get(f"/api/v1/reports/{report_id}")
    assert get_res.status_code == 200
    assert get_res.json()["status"] == "verified"


@pytest.mark.asyncio
async def test_admin_access_to_platform_analytics(
    client: AsyncClient,
    moderator_headers: dict,
    admin_headers: dict,
):
    """Test that analytics endpoint requires admin role (moderators are rejected with 403)."""
    # Moderator should be rejected from full analytics
    mod_res = await client.get("/api/v1/admin/analytics", headers=moderator_headers)
    assert mod_res.status_code == 403

    # Admin should succeed
    admin_res = await client.get("/api/v1/admin/analytics", headers=admin_headers)
    assert admin_res.status_code == 200
    data = admin_res.json()
    assert "reports_by_scam_type" in data
    assert "reports_by_status" in data
