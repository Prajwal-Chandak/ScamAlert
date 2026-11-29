"""Stage 7 Early Warning Lifecycle & End-to-End Integration Verification Suite."""

from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, get_password_hash
from app.models.user import User


async def _create_extra_user(db: AsyncSession, email: str, role: str = "user") -> dict:
    user = User(
        email=email,
        hashed_password=get_password_hash("UserPass123!"),
        full_name=f"User {email}",
        role=role,
        reputation_score=10,
        is_active=True,
        is_verified=True,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    token = create_access_token(subject=user.id, role=user.role)
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_e2e_scenario_1_suspicious_sms_analysis(client: AsyncClient, normal_user_headers: dict):
    """Scenario 1: Suspicious SMS text analysis returns risk breakdown, confidence disclaimer, and actions."""
    resp = await client.post(
        "/api/v1/analysis/message",
        headers=normal_user_headers,
        json={
            "message_text": "URGENT SBI YONO KYC expired! Verify immediately at http://sbi-kyc-update.xyz/login to avoid account block."
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["risk_score"] > 0
    assert data["risk_verdict"] in {"BENIGN", "CAUTION", "SUSPICIOUS", "CRITICAL_THREAT", "INCONCLUSIVE"}
    assert "classification_label" in data
    assert "confidence_disclaimer" in data
    assert "evidence_completeness" in data
    assert len(data["recommended_actions"]) > 0


@pytest.mark.asyncio
async def test_e2e_scenario_2_suspicious_url_and_ssrf_defense(client: AsyncClient, normal_user_headers: dict):
    """Scenario 2: URL scanning checks external API paths gracefully and enforces SSRF localhost protection."""
    # Private IP must never be fetched externally and triggers SSRF CRITICAL_THREAT block
    blocked = await client.post(
        "/api/v1/analysis/url",
        headers=normal_user_headers,
        json={"target_url": "http://127.0.0.1:8000/admin"},
    )
    assert blocked.status_code == 200
    assert blocked.json()["risk_verdict"] == "CRITICAL_THREAT"

    # Public suspicious URL with mocked providers
    with (
        patch("app.services.analysis_service.check_url_google_safe_browsing", new_callable=AsyncMock) as gsb,
        patch("app.services.analysis_service.check_url_urlhaus", new_callable=AsyncMock) as uh,
    ):
        gsb.return_value = {
            "status": "THREAT_DETECTED",
            "is_threat": True,
            "risk_contribution": 85.0,
            "threat_types": ["SOCIAL_ENGINEERING"],
            "message": "Matched Google Safe Browsing social engineering list",
            "source": "google_safe_browsing",
        }
        uh.return_value = {
            "status": "CLEAN",
            "is_threat": False,
            "risk_contribution": 0.0,
            "message": "URL not present in URLhaus",
            "source": "urlhaus",
        }
        resp = await client.post(
            "/api/v1/analysis/url",
            headers=normal_user_headers,
            json={"url": "http://paytm-refund-claim-urgent.top/verify"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["risk_score"] >= 50.0
        assert body["risk_verdict"] in {"SUSPICIOUS", "CRITICAL_THREAT"}
        assert len(body["evidence_sources"]) > 0


@pytest.mark.asyncio
async def test_e2e_scenario_3_and_7_community_correlation_and_rbac_gate(
    client: AsyncClient,
    db_session: AsyncSession,
    normal_user_headers: dict,
    moderator_headers: dict,
):
    """Scenarios 3 & 7: Community reports correlate only into pending_association; citizens cannot moderate."""
    h1 = normal_user_headers
    h2 = await _create_extra_user(db_session, "second.reporter@example.com")
    today_iso = datetime.now(timezone.utc).date().isoformat()

    r1 = await client.post(
        "/api/v1/reports",
        headers=h1,
        json={
            "title": "Fake Courier Customs Fee",
            "description": "Caller from +919811223344 threatened parcel seizure unless I pay Rs 1500 to scammer.pay@upi today.",
            "scam_type": "phishing",
            "urgency_level": "high",
            "financial_loss": 1500.0,
            "incident_date": today_iso,
        },
    )
    assert r1.status_code == 201

    r2 = await client.post(
        "/api/v1/reports",
        headers=h2,
        json={
            "title": "Second Customs Parcel Blackmail Call",
            "description": "Received extortion call from 9811223344 asking Rs 3000 transfer immediately to scammer.pay@upi for airport release.",
            "scam_type": "phishing",
            "urgency_level": "high",
            "financial_loss": 3000.0,
            "incident_date": today_iso,
        },
    )
    assert r2.status_code == 201
    report2_id = r2.json()["id"]

    # Scenario 7: Normal citizen MUST be denied moderator endpoints (403 Forbidden)
    forb = await client.patch(
        f"/api/v1/admin/reports/{report2_id}/moderate",
        headers=h1,
        json={"status": "verified", "notes": "Attempt bypass"},
    )
    assert forb.status_code == 403

    forb_prop = await client.get("/api/v1/campaigns/associations/proposed", headers=h1)
    assert forb_prop.status_code == 403

    # Moderator sees proposed association waiting for human approval
    prop = await client.get("/api/v1/campaigns/associations/proposed", headers=moderator_headers)
    assert prop.status_code == 200


@pytest.mark.asyncio
async def test_e2e_scenario_4_and_5_surge_detection_alert_lifecycle_and_preferences(
    client: AsyncClient,
    db_session: AsyncSession,
    normal_user_headers: dict,
    moderator_headers: dict,
):
    """Scenarios 4 & 5: Velocity surge -> pending_verification candidate -> cooldown -> publish -> public feed -> prefs."""
    h1 = normal_user_headers
    h2 = await _create_extra_user(db_session, "surge.reporter2@example.com")
    h3 = await _create_extra_user(db_session, "surge.reporter3@example.com")

    # Configure alert preferences + register + unregister device token
    pref = await client.patch(
        "/api/v1/users/preferences",
        headers=h1,
        json={
            "subscribed_categories": ["upi_fraud", "phishing"],
            "min_severity": "advisory",
            "quiet_hours_start": "23:00",
            "quiet_hours_end": "07:00",
            "notify_push": True,
        },
    )
    assert pref.status_code == 200
    assert pref.json()["min_severity"] == "advisory"
    assert pref.json()["quiet_hours_start"] == "23:00"

    dev = await client.post(
        "/api/v1/alerts/devices",
        headers=h1,
        json={"fcm_token": "sample-fcm-token-xyz-1234567890", "device_type": "android", "region": "ALL"},
    )
    assert dev.status_code == 200

    # Submit 3 urgent upi_fraud reports from 3 contributors within window
    today_iso = datetime.now(timezone.utc).date().isoformat()
    for idx, hdr in enumerate([h1, h2, h3]):
        res = await client.post(
            "/api/v1/reports",
            headers=hdr,
            json={
                "title": f"Fake Electricity KYC Disconnect #{idx}",
                "description": f"Reporter {idx}: Asked for Rs {10 + idx} KYC verification on urgentfake@ybl via SMS disconnection warning.",
                "scam_type": "upi_fraud",
                "urgency_level": "critical",
                "financial_loss": 2000.0,
                "incident_date": today_iso,
            },
        )
        assert res.status_code == 201

    # Detect surges
    surges = await client.get("/api/v1/alerts/surges", headers=moderator_headers)
    assert surges.status_code == 200
    sdata = surges.json()
    assert sdata["total_reports_in_window"] >= 3
    assert any(c["category"] == "upi_fraud" for c in sdata["category_surges"])

    # Propose candidate alert -> created in pending_verification (NOT published publicly)
    propose = await client.post("/api/v1/alerts/surges/propose", headers=moderator_headers)
    assert propose.status_code == 200
    pdata = propose.json()
    assert pdata["candidates_created"] >= 1
    candidate_id = pdata["candidate_alert_ids"][0]

    # Duplicate suppression cooldown check: second propose should create 0 for same category
    propose_again = await client.post("/api/v1/alerts/surges/propose", headers=moderator_headers)
    assert propose_again.status_code == 200
    assert propose_again.json()["candidates_created"] == 0

    # Unverified candidate alert must NOT appear in public active feed
    public_before = await client.get("/api/v1/alerts")
    assert public_before.status_code == 200
    assert not any(a["id"] == candidate_id for a in public_before.json()["items"])

    # Moderator approves & publishes candidate alert -> appears in public feed + creates in-app notification
    pub = await client.patch(
        f"/api/v1/alerts/{candidate_id}/lifecycle",
        headers=moderator_headers,
        json={"target_status": "published", "notes": "Verified UPI surge indicators"},
    )
    assert pub.status_code == 200
    assert pub.json()["alert"]["lifecycle_status"] == "published"
    assert pub.json()["alert"]["is_active"] is True

    public_after = await client.get("/api/v1/alerts")
    assert public_after.status_code == 200
    assert any(a["id"] == candidate_id for a in public_after.json()["items"])

    # Moderator can withdraw false alarm cleanly
    wd = await client.patch(
        f"/api/v1/alerts/{candidate_id}/lifecycle",
        headers=moderator_headers,
        json={"target_status": "withdrawn", "notes": "False alarm test cleanup"},
    )
    assert wd.status_code == 200
    assert wd.json()["alert"]["lifecycle_status"] == "withdrawn"
    assert wd.json()["alert"]["is_active"] is False

    # Delivery stats & device deletion cleanup
    stats = await client.get("/api/v1/alerts/delivery-stats", headers=moderator_headers)
    assert stats.status_code == 200
    assert stats.json()["total_alerts"] >= 1

    del_dev = await client.delete("/api/v1/alerts/devices/sample-fcm-token-xyz-1234567890", headers=h1)
    assert del_dev.status_code == 200


@pytest.mark.asyncio
async def test_e2e_scenario_6_and_8_telemetry_ml_evaluation_and_provider_health(
    client: AsyncClient,
    admin_headers: dict,
):
    """Scenarios 6 & 8: Public telemetry, honest UCI + Indian ML evaluation metrics, and provider readiness."""
    pub = await client.get("/api/v1/telemetry/public")
    assert pub.status_code == 200
    pdata = pub.json()
    assert "total_reports" in pdata
    assert "published_alerts" in pdata

    ml = await client.get("/api/v1/admin/ml-evaluation", headers=admin_headers)
    assert ml.status_code == 200
    mdata = ml.json()
    assert mdata["multiclass_indian_typology"]["total_samples"] == 220
    assert mdata["public_uci_binary_benchmark"]["deduplicated_samples"] == 5105
    assert mdata["public_uci_binary_benchmark"]["test_accuracy"] > 0.90

    health = await client.get("/api/v1/admin/providers-health", headers=admin_headers)
    assert health.status_code == 200
    hdata = health.json()
    assert "google_safe_browsing" in hdata
    assert "abuse_ch_urlhaus" in hdata
    assert "firebase_fcm" in hdata
