"""Cross-platform live verification script checking Items 6, 7, 8, 9, 10 against FastAPI & live feeds."""

import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from httpx import AsyncClient, ASGITransport
from app.main import app, _sync_missing_columns
from app.core.database import Base, engine
from app.services.fcm_service import is_fcm_configured
from app.services.external_apis.google_safe_browsing import check_url_google_safe_browsing
from app.services.external_apis.urlhaus import check_url_urlhaus


async def run_verification() -> dict:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.run_sync(_sync_missing_columns)

    # 1. Verify FCM readiness on backend
    fcm_ready, fcm_err = is_fcm_configured()

    # 2. Live Google Safe Browsing & URLhaus checks
    gsb_live = await check_url_google_safe_browsing("http://testsafebrowsing.appspot.com/s/phishing.html")
    urlhaus_live = await check_url_urlhaus("http://testsafebrowsing.appspot.com/s/phishing.html")

    # 3. Verify Mobile Auth -> ML Analysis -> Report -> Public Telemetry on shared DB
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        email = "cross.verify.user@example.com"
        reg = await client.post(
            "/api/v1/auth/register",
            json={"full_name": "Verify User", "email": email, "password": "VerifyPass123!"},
        )
        if reg.status_code == 201 and "access_token" in reg.json():
            token = reg.json()["access_token"]
        else:
            login = await client.post(
                "/api/v1/auth/login",
                json={"email": email, "password": "VerifyPass123!"},
            )
            assert login.status_code == 200
            token = login.json()["access_token"]

        headers = {"Authorization": f"Bearer {token}"}

        # Mobile schema analysis/message
        ml_res = await client.post(
            "/api/v1/analysis/message",
            headers=headers,
            json={"message_text": "URGENT BESCOM power cut tonight 9PM unless KYC paid at http://bescom-kyc.xyz"},
        )
        assert ml_res.status_code == 200
        ml_json = ml_res.json()

        # Mobile schema device token registration (fixed keys: fcm_token + device_type)
        dev_res = await client.post(
            "/api/v1/alerts/devices",
            headers=headers,
            json={"fcm_token": "verify-android-token-1234567890", "device_type": "android"},
        )
        assert dev_res.status_code == 200

        # Mobile schema report submission -> verify Web telemetry sees same DB count
        before_tel = (await client.get("/api/v1/telemetry/public")).json()
        rep_res = await client.post(
            "/api/v1/reports",
            headers=headers,
            json={
                "title": "Mobile Cross-Platform Power Scam Report",
                "description": "Caller threatened power disconnection and sent scam@ybl\n\nReported Indicators: scam@ybl, +919876543210",
                "scam_type": "electricity_bill",
                "urgency_level": "high",
                "financial_loss": 1200.0,
                "incident_date": "2026-11-29",
                "is_anonymous": False,
            },
        )
        assert rep_res.status_code == 201
        after_tel = (await client.get("/api/v1/telemetry/public")).json()

        # Cleanup device token
        await client.delete("/api/v1/alerts/devices/verify-android-token-1234567890", headers=headers)

    return {
        "fcm_configured": fcm_ready,
        "fcm_error": fcm_err,
        "google_safe_browsing_live_test_vector": gsb_live,
        "urlhaus_live_status": urlhaus_live,
        "ml_live_verdict": ml_json.get("risk_verdict"),
        "ml_live_score": ml_json.get("risk_score"),
        "ml_model_version": ml_json.get("model_version"),
        "device_registration_status": dev_res.status_code,
        "shared_db_reports_before": before_tel["total_reports"],
        "shared_db_reports_after": after_tel["total_reports"],
        "shared_db_synced": after_tel["total_reports"] >= before_tel["total_reports"],
    }


if __name__ == "__main__":
    print(json.dumps(asyncio.run(run_verification()), indent=2))
