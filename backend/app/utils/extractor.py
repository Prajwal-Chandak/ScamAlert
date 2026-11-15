"""Technical indicator extraction from text using regular expressions and heuristics."""

import re
from typing import Dict, List
from urllib.parse import urlparse
from app.utils.masking import mask_indicator_value

# Known UPI bank handle suffixes in India
KNOWN_UPI_HANDLES = {
    "okaxis", "okhdfcbank", "okicici", "oksbi", "ybl", "ibl", "axl", "paytm",
    "apl", "barodampay", "fbl", "idfcbank", "upi", "postbank", "federal",
    "indus", "kotak", "allbank", "pnb", "cnrb", "unionbank", "aubank",
}

# Regex Patterns
RE_UPI = re.compile(r"\b([a-zA-Z0-9.\-_]{2,64}@([a-zA-Z]{2,32}))\b", re.IGNORECASE)
RE_INDIAN_PHONE = re.compile(
    r"(?:(?:\+|0{0,2})91[\s-]*)?([6-9]\d{9})\b"
)
RE_URL = re.compile(
    r"(https?://(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&//=]*))",
    re.IGNORECASE,
)
RE_TELEGRAM = re.compile(r"(?:@|(?:https?://)?t\.me/)([a-zA-Z0-9_]{5,32})\b", re.IGNORECASE)
RE_APK = re.compile(r"https?://[^\s]+\.(?:apk|bin)(?:\?[^\s]*)?", re.IGNORECASE)


def extract_indicators_from_text(text: str) -> List[Dict[str, str]]:
    """Extract and canonicalize technical indicators (UPI, phone, URL, APK, Telegram) from incident text.

    Returns a list of dicts with keys: indicator_type, raw_value, normalized_value, masked_value.
    """
    if not text:
        return []

    indicators = []
    seen = set()

    # 1. Extract APKs (prioritize high risk download links)
    for apk_match in RE_APK.findall(text):
        normalized = apk_match.strip().lower()
        key = ("apk_hash", normalized)
        if key not in seen:
            seen.add(key)
            indicators.append({
                "indicator_type": "apk_hash",
                "raw_value": apk_match.strip(),
                "normalized_value": normalized,
                "masked_value": normalized,
            })

    # 2. Extract URLs
    for url_match in RE_URL.findall(text):
        raw = url_match.strip()
        parsed = urlparse(raw)
        domain = parsed.netloc.lower()
        normalized = raw.lower()
        key = ("url", normalized)
        if key not in seen and not raw.lower().endswith((".apk", ".bin")):
            seen.add(key)
            indicators.append({
                "indicator_type": "url",
                "raw_value": raw,
                "normalized_value": normalized,
                "masked_value": mask_indicator_value("url", raw),
            })
            # Also extract domain as distinct indicator if valid
            if domain and ("domain", domain) not in seen:
                seen.add(("domain", domain))
                indicators.append({
                    "indicator_type": "domain",
                    "raw_value": parsed.netloc,
                    "normalized_value": domain,
                    "masked_value": domain,
                })

    # 3. Extract UPI VPAs
    for upi_match, handle in RE_UPI.findall(text):
        raw_upi = upi_match.strip()
        norm_upi = raw_upi.lower()
        key = ("upi_id", norm_upi)
        if key not in seen:
            seen.add(key)
            indicators.append({
                "indicator_type": "upi_id",
                "raw_value": raw_upi,
                "normalized_value": norm_upi,
                "masked_value": mask_indicator_value("upi_id", norm_upi),
            })

    # 4. Extract Indian Phone Numbers
    for phone_digits in RE_INDIAN_PHONE.findall(text):
        canonical_phone = f"+91{phone_digits}"
        key = ("phone", canonical_phone)
        if key not in seen:
            seen.add(key)
            indicators.append({
                "indicator_type": "phone",
                "raw_value": phone_digits,
                "normalized_value": canonical_phone,
                "masked_value": mask_indicator_value("phone", canonical_phone),
            })

    # 5. Extract Telegram Handles
    for tg_handle in RE_TELEGRAM.findall(text):
        clean_handle = tg_handle.strip().lstrip("@").lower()
        key = ("telegram_handle", clean_handle)
        if key not in seen:
            seen.add(key)
            indicators.append({
                "indicator_type": "telegram_handle",
                "raw_value": f"@{clean_handle}",
                "normalized_value": clean_handle,
                "masked_value": f"@{clean_handle[:2]}***{clean_handle[-1]}",
            })

    return indicators
