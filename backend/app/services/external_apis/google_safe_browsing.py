"""Google Safe Browsing Lookup API v4 client with secure key handling, caching, and timeouts."""

from datetime import datetime, timezone
import time
from typing import Any, Dict, List, Optional, Tuple
import httpx
from app.core.config import settings

SAFE_BROWSING_ENDPOINT = "https://safebrowsing.googleapis.com/v4/threatMatches:find"

# In-memory TTL cache: {normalized_url: (timestamp, result_dict)}
_CACHE: Dict[str, Tuple[float, Dict[str, Any]]] = {}
CACHE_TTL_SECONDS = 300  # 5 minutes


async def check_url_google_safe_browsing(target_url: str) -> Dict[str, Any]:
    """Query Google Safe Browsing v4 for malicious URL matches.
    
    Returns structured threat intelligence dictionary.
    Handles unconfigured credentials, upstream network timeouts, caching, and rate limits gracefully.
    Never reports a match unless the provider returns confirmed matches.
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

    api_key = (settings.GOOGLE_SAFE_BROWSING_API_KEY or "").strip()
    if not api_key:
        result = {
            "provider": "Google Safe Browsing Lookup v4",
            "source_name": "Google Safe Browsing",
            "lookup_timestamp": now_utc,
            "status": "NOT_CONFIGURED",
            "is_threat": False,
            "threat_types": [],
            "risk_contribution": 0.0,
            "message": "Google Safe Browsing is not configured. Set GOOGLE_SAFE_BROWSING_API_KEY to enable.",
            "details": "Provider disabled: GOOGLE_SAFE_BROWSING_API_KEY environment variable is missing or blank.",
            "raw_response": None,
        }
        return result

    payload = {
        "client": {
            "clientId": "scamalert-defense-node",
            "clientVersion": settings.VERSION,
        },
        "threatInfo": {
            "threatTypes": [
                "MALWARE",
                "SOCIAL_ENGINEERING",
                "UNWANTED_SOFTWARE",
                "POTENTIALLY_HARMFUL_APPLICATION",
            ],
            "platformTypes": ["ANY_PLATFORM", "WINDOWS", "ANDROID"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": clean_url}],
        },
    }

    try:
        async with httpx.AsyncClient(timeout=6.0) as client:
            resp = await client.post(
                SAFE_BROWSING_ENDPOINT,
                params={"key": api_key},
                json=payload,
            )

        if resp.status_code == 200:
            data = resp.json()
            matches = data.get("matches", [])
            if matches:
                threat_types = list({m.get("threatType", "UNKNOWN") for m in matches if isinstance(m, dict)})
                result = {
                    "provider": "Google Safe Browsing Lookup v4",
                    "source_name": "Google Safe Browsing",
                    "lookup_timestamp": now_utc,
                    "status": "THREAT_DETECTED",
                    "is_threat": True,
                    "threat_types": threat_types,
                    "risk_contribution": 45.0,
                    "message": f"Confirmed malicious threat by Google Safe Browsing: {', '.join(threat_types)}",
                    "raw_response": data,
                }
            else:
                result = {
                    "provider": "Google Safe Browsing Lookup v4",
                    "source_name": "Google Safe Browsing",
                    "lookup_timestamp": now_utc,
                    "status": "CLEAN",
                    "is_threat": False,
                    "threat_types": [],
                    "risk_contribution": 0.0,
                    "message": "URL not flagged by Google Safe Browsing blacklist.",
                    "raw_response": data,
                }
        elif resp.status_code == 429:
            result = {
                "provider": "Google Safe Browsing Lookup v4",
                "source_name": "Google Safe Browsing",
                "lookup_timestamp": now_utc,
                "status": "RATE_LIMITED",
                "is_threat": False,
                "threat_types": [],
                "risk_contribution": 0.0,
                "message": "Google Safe Browsing query rate limit reached (HTTP 429).",
                "raw_response": None,
            }
        else:
            result = {
                "provider": "Google Safe Browsing Lookup v4",
                "source_name": "Google Safe Browsing",
                "lookup_timestamp": now_utc,
                "status": "API_ERROR",
                "is_threat": False,
                "threat_types": [],
                "risk_contribution": 0.0,
                "message": f"Google Safe Browsing API returned HTTP {resp.status_code}",
                "raw_response": None,
            }
    except httpx.TimeoutException:
        result = {
            "provider": "Google Safe Browsing Lookup v4",
            "source_name": "Google Safe Browsing",
            "lookup_timestamp": now_utc,
            "status": "TIMEOUT",
            "is_threat": False,
            "threat_types": [],
            "risk_contribution": 0.0,
            "message": "Connection to Google Safe Browsing timed out after 6 seconds.",
            "raw_response": None,
        }
    except Exception as e:
        result = {
            "provider": "Google Safe Browsing Lookup v4",
            "source_name": "Google Safe Browsing",
            "lookup_timestamp": now_utc,
            "status": "UNAVAILABLE",
            "is_threat": False,
            "threat_types": [],
            "risk_contribution": 0.0,
            "message": f"Google Safe Browsing service unavailable: {str(e)}",
            "raw_response": None,
        }

    # Store in cache
    _CACHE[clean_url] = (now_epoch, result)
    return result
