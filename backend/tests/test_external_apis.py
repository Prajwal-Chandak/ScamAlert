"""Tests for external threat intelligence providers: Google Safe Browsing and URLhaus."""

import pytest
import httpx
from app.services.external_apis.google_safe_browsing import check_url_google_safe_browsing
from app.services.external_apis.urlhaus import check_url_urlhaus


@pytest.mark.asyncio
async def test_google_safe_browsing_unconfigured(monkeypatch):
    """Verify Google Safe Browsing returns honest NOT_CONFIGURED state without API key."""
    monkeypatch.delenv("GOOGLE_SAFE_BROWSING_API_KEY", raising=False)
    from app.core import config
    monkeypatch.setattr(config.settings, "GOOGLE_SAFE_BROWSING_API_KEY", None)

    res = await check_url_google_safe_browsing("https://suspicious-test-phish.info")

    assert res["provider"] == "Google Safe Browsing Lookup v4"
    assert res["status"] == "NOT_CONFIGURED"
    assert res["is_threat"] is False
    assert "lookup_timestamp" in res
    assert "GOOGLE_SAFE_BROWSING_API_KEY" in res["details"]


@pytest.mark.asyncio
async def test_google_safe_browsing_mock_match(monkeypatch):
    """Verify confirmed threat match from Google Safe Browsing generates proper threat status."""
    from app.core import config
    monkeypatch.setattr(config.settings, "GOOGLE_SAFE_BROWSING_API_KEY", "test_key_fake")

    class MockResponse:
        status_code = 200
        def json(self):
            return {
                "matches": [
                    {
                        "threatType": "SOCIAL_ENGINEERING",
                        "platformType": "ANY_PLATFORM",
                        "threat": {"url": "https://malicious-phishing-bank.top"},
                    }
                ]
            }

    async def mock_post(*args, **kwargs):
        return MockResponse()

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    res = await check_url_google_safe_browsing("https://malicious-phishing-bank.top")
    assert res["is_threat"] is True
    assert res["status"] == "THREAT_DETECTED"
    assert "SOCIAL_ENGINEERING" in res["threat_types"]
    assert res["risk_contribution"] == 45.0
    assert "lookup_timestamp" in res


@pytest.mark.asyncio
async def test_urlhaus_query_structure():
    """Verify URLhaus client queries abuse.ch and handles response gracefully."""
    res = await check_url_urlhaus("https://example.com")

    assert res["provider"] == "abuse.ch URLhaus"
    assert "is_threat" in res
    assert "status" in res
    assert "lookup_timestamp" in res
    assert isinstance(res["is_threat"], bool)
    assert res["status"] in ["CLEAN", "THREAT_DETECTED", "NOT_FOUND", "UNAVAILABLE", "TIMEOUT", "API_ERROR", "RATE_LIMITED", "AUTH_REQUIRED"]


@pytest.mark.asyncio
async def test_urlhaus_confirmed_malware_mock(monkeypatch):
    """Verify that only confirmed malicious status sets is_threat to True."""
    class MockMalwareResponse:
        status_code = 200
        def json(self):
            return {
                "query_status": "ok",
                "id": "1002931",
                "url": "http://malware-dropper.cc/payload.exe",
                "url_status": "online",
                "threat": "malware_download",
                "tags": ["Mirai", "ELF", "botnet"],
                "payloads": [{"filename": "payload.exe"}],
            }

    async def mock_post(*args, **kwargs):
        return MockMalwareResponse()

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    res = await check_url_urlhaus("http://malware-dropper.cc/payload.exe")
    assert res["is_threat"] is True
    assert res["status"] == "THREAT_DETECTED"
    assert res["threat"] == "malware_download"
    assert "Mirai" in res["tags"]
    assert res["risk_contribution"] == 50.0


@pytest.mark.asyncio
async def test_urlhaus_timeout_handling(monkeypatch):
    """Verify timeout in external provider is handled gracefully without raising exception."""
    async def mock_post(*args, **kwargs):
        raise httpx.TimeoutException("Connection timed out")

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    res = await check_url_urlhaus("https://any-domain-slow-test.com")
    assert res["provider"] == "abuse.ch URLhaus"
    assert res["is_threat"] is False
    assert res["status"] == "TIMEOUT"
