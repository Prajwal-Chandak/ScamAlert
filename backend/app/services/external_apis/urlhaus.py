"""abuse.ch URLhaus threat intelligence API client with caching, timeouts, and rate-limit handling."""

from datetime import datetime, timezone
import time
from typing import Any, Dict, List, Optional, Tuple
import httpx
from app.core.config import settings

URLHAUS_ENDPOINT = "https://urlhaus-api.abuse.ch/v1/url/"

# In-memory TTL cache: {normalized_url: (timestamp, result_dict)}
_CACHE: Dict[str, Tuple[float, Dict[str, Any]]] = {}
CACHE_TTL_SECONDS = 300  # 5 minutes


async def check_url_urlhaus(target_url: str) -> Dict[str, Any]:
    """Query abuse.ch URLhaus database for active malware and phishing campaigns.
    
    Validates API responses, implements timeouts (6s), caching, and stores timestamps.
    Never reports a threat hit unless the provider returns confirmed malicious status.
    """
    clean_url = target_url.strip()
    now_utc = datetime.now(timezone.utc).isoformat()
    now_epoch = time.time()

    # Check cache
    if clean_url in _CACHE:
        cached_time, cached_result = _CACHE[clean_url]
        if now_epoch - cached_time < CACHE_TTL_SECONDS:
            return {
                **cached_result,
                "cached": True,
                "lookup_timestamp": now_utc,
            }

    auth_key = (settings.URLHAUS_AUTH_KEY or "").strip()
    headers = {"User-Agent": "ScamAlert-Threat-Intelligence/1.0"}
    if auth_key:
        headers["Auth-Key"] = auth_key

    try:
        async with httpx.AsyncClient(timeout=6.0) as client:
            resp = await client.post(
                URLHAUS_ENDPOINT,
                data={"url": clean_url},
                headers=headers,
            )

        if resp.status_code == 200:
            data = resp.json()
            query_status = data.get("query_status", "no_results")

            if query_status == "ok":
                threat = data.get("threat", "malware")
                url_status = data.get("url_status", "unknown")
                tags = data.get("tags") or []
                payload_count = len(data.get("payloads") or [])
                result = {
                    "provider": "abuse.ch URLhaus",
                    "source_name": "abuse.ch URLhaus",
                    "lookup_timestamp": now_utc,
                    "status": "THREAT_DETECTED",
                    "is_threat": True,
                    "threat": threat,
                    "url_status": url_status,
                    "tags": tags,
                    "payload_count": payload_count,
                    "risk_contribution": 50.0,
                    "message": f"Confirmed malicious URL listed in URLhaus ({threat}, status: {url_status}, tags: {', '.join(tags) if tags else 'none'}).",
                    "raw_response": data,
                }
            elif query_status == "no_results":
                result = {
                    "provider": "abuse.ch URLhaus",
                    "source_name": "abuse.ch URLhaus",
                    "lookup_timestamp": now_utc,
                    "status": "CLEAN",
                    "is_threat": False,
                    "threat": None,
                    "url_status": None,
                    "tags": [],
                    "payload_count": 0,
                    "risk_contribution": 0.0,
                    "message": "URL not found in URLhaus malicious database.",
                    "raw_response": data,
                }
            else:
                result = {
                    "provider": "abuse.ch URLhaus",
                    "source_name": "abuse.ch URLhaus",
                    "lookup_timestamp": now_utc,
                    "status": "NOT_FOUND",
                    "is_threat": False,
                    "threat": None,
                    "url_status": None,
                    "tags": [],
                    "payload_count": 0,
                    "risk_contribution": 0.0,
                    "message": f"URLhaus returned query status: {query_status}",
                    "raw_response": data,
                }
        elif resp.status_code in (401, 403):
            result = {
                "provider": "abuse.ch URLhaus",
                "source_name": "abuse.ch URLhaus",
                "lookup_timestamp": now_utc,
                "status": "AUTH_REQUIRED",
                "is_threat": False,
                "threat": None,
                "url_status": None,
                "tags": [],
                "payload_count": 0,
                "risk_contribution": 0.0,
                "message": "URLhaus API requires a free Auth-Key from https://auth.abuse.ch/. Configure URLHAUS_AUTH_KEY in backend/.env.",
                "raw_response": None,
            }
        elif resp.status_code == 429:
            result = {
                "provider": "abuse.ch URLhaus",
                "source_name": "abuse.ch URLhaus",
                "lookup_timestamp": now_utc,
                "status": "RATE_LIMITED",
                "is_threat": False,
                "threat": None,
                "url_status": None,
                "tags": [],
                "payload_count": 0,
                "risk_contribution": 0.0,
                "message": "URLhaus API rate limit reached (HTTP 429).",
                "raw_response": None,
            }
        else:
            result = {
                "provider": "abuse.ch URLhaus",
                "source_name": "abuse.ch URLhaus",
                "lookup_timestamp": now_utc,
                "status": "API_ERROR",
                "is_threat": False,
                "threat": None,
                "url_status": None,
                "tags": [],
                "payload_count": 0,
                "risk_contribution": 0.0,
                "message": f"URLhaus API returned HTTP {resp.status_code}",
                "raw_response": None,
            }
    except httpx.TimeoutException:
        result = {
            "provider": "abuse.ch URLhaus",
            "source_name": "abuse.ch URLhaus",
            "lookup_timestamp": now_utc,
            "status": "TIMEOUT",
            "is_threat": False,
            "threat": None,
            "url_status": None,
            "tags": [],
            "payload_count": 0,
            "risk_contribution": 0.0,
            "message": "Connection to URLhaus timed out after 6 seconds.",
            "raw_response": None,
        }
    except Exception as e:
        result = {
            "provider": "abuse.ch URLhaus",
            "source_name": "abuse.ch URLhaus",
            "lookup_timestamp": now_utc,
            "status": "UNAVAILABLE",
            "is_threat": False,
            "threat": None,
            "url_status": None,
            "tags": [],
            "payload_count": 0,
            "risk_contribution": 0.0,
            "message": f"URLhaus service unavailable: {str(e)}",
            "raw_response": None,
        }

    # Store in cache
    _CACHE[clean_url] = (now_epoch, result)
    return result
