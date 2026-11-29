"""Scam analysis, urgency heuristics, URL scanning, and file upload tests."""

import io
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_analyze_message_electricity_scam(client: AsyncClient):
    """Test message text analysis detecting utility fraud, urgency triggers, and APK payload."""
    payload = {
        "message": "Dear consumer, your electricity power will be disconnected tonight at 9:30 PM due to pending bill update. Immediately call electricity officer at 9876543210 or install update APK from http://quick-power.in/bill.apk",
    }
    res = await client.post("/api/v1/analysis/message", json=payload)
    assert res.status_code == 200
    data = res.json()

    assert data["primary_category"] == "electricity_bill"
    assert data["risk_score"] >= 80.0
    assert data["risk_verdict"] == "CRITICAL_THREAT"

    factor_names = [f["factor"] for f in data["explainability_factors"]]
    assert any("Utility Disconnection" in name for name in factor_names)
    assert any("Artificial Time Pressure" in name for name in factor_names)
    assert any("Unverified Android App" in name for name in factor_names)

    # Verify extracted indicators
    ind_types = [i["indicator_type"] for i in data["extracted_indicators"]]
    assert "phone" in ind_types
    assert "apk_hash" in ind_types


@pytest.mark.asyncio
async def test_analyze_url_phishing_and_apk(client: AsyncClient):
    """Test URL inspection detecting HTTP insecurity and direct APK download."""
    payload = {"url": "http://sbi-secure-update.com/download/app.apk"}
    res = await client.post("/api/v1/analysis/url", json=payload)
    assert res.status_code == 200
    data = res.json()

    assert data["risk_score"] >= 75.0
    factor_names = [f["factor"] for f in data["explainability_factors"]]
    assert any("Insecure Unencrypted HTTP" in name for name in factor_names)
    assert any("Direct Executable / APK" in name for name in factor_names)
    assert any("Brand Impersonation" in name for name in factor_names)


@pytest.mark.asyncio
async def test_analyze_phone_number(client: AsyncClient):
    """Test inspecting a phone number."""
    payload = {"phone": "9876543210"}
    res = await client.post("/api/v1/analysis/phone", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "risk_score" in data
    assert "explainability_factors" in data


@pytest.mark.asyncio
async def test_analyze_screenshot_valid_png(client: AsyncClient):
    """Test uploading a valid PNG screenshot with proper magic bytes."""
    # Create valid 1x1 PNG bytes
    png_bytes = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\nIDATx\x9cc\x00\x01"
        b"\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    files = {"file": ("screenshot.png", io.BytesIO(png_bytes), "image/png")}

    res = await client.post("/api/v1/analysis/screenshot", files=files)
    assert res.status_code == 200
    data = res.json()
    assert data["analysis_type"] == "screenshot"
    assert data["evidence_completeness"] in ["OCR_UNAVAILABLE", "OCR_COMPLETE"]
    assert data["risk_verdict"] in ["INCONCLUSIVE", "BENIGN", "CAUTION", "SUSPICIOUS", "CRITICAL_THREAT"]


@pytest.mark.asyncio
async def test_analyze_screenshot_invalid_file_type(client: AsyncClient):
    """Test that non-image file uploads are rejected with 415 Unsupported Media Type."""
    files = {"file": ("malicious.sh", io.BytesIO(b"echo hack"), "text/x-shellscript")}
    res = await client.post("/api/v1/analysis/screenshot", files=files)
    assert res.status_code == 415
    assert "Unsupported file type" in res.json()["detail"]


@pytest.mark.asyncio
async def test_get_analysis_by_id(client: AsyncClient):
    """Test retrieving previously created analysis result."""
    msg_res = await client.post(
        "/api/v1/analysis/message",
        json={"message": "You won a lucky gift card from Amazon. Claim now!"},
    )
    analysis_id = msg_res.json()["id"]

    get_res = await client.get(f"/api/v1/analysis/{analysis_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == analysis_id


@pytest.mark.asyncio
async def test_analyze_url_ssrf_blocked(client: AsyncClient):
    """Test that requests targeting internal/loopback IPs are blocked with CRITICAL_THREAT verdict."""
    payload = {"url": "http://127.0.0.1:8000/internal-metrics"}
    res = await client.post("/api/v1/analysis/url", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["risk_verdict"] == "CRITICAL_THREAT"
    assert data["risk_score"] >= 90.0
    factor_names = [f["factor"] for f in data["explainability_factors"]]
    assert any("SSRF" in name for name in factor_names)
