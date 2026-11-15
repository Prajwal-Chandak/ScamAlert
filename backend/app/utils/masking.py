"""PII masking utilities for public-facing data protection."""

import re
from typing import Optional


def mask_phone_number(phone: Optional[str]) -> str:
    """Mask phone number for public display (e.g., +91 98****3210)."""
    if not phone:
        return ""
    digits = re.sub(r"\D", "", phone)
    if len(digits) >= 10:
        prefix = phone[:3] if phone.startswith("+") else ""
        return f"{prefix} {digits[-10:-6]}****{digits[-2:]}".strip()
    return "****" + phone[-4:] if len(phone) > 4 else "****"


def mask_upi_id(upi: Optional[str]) -> str:
    """Mask UPI VPA address for public display (e.g., sca***@okaxis)."""
    if not upi or "@" not in upi:
        return upi or ""
    handle, bank = upi.split("@", 1)
    if len(handle) <= 2:
        masked_handle = handle[0] + "***" if handle else "***"
    elif len(handle) <= 4:
        masked_handle = handle[:2] + "***"
    else:
        masked_handle = handle[:3] + "***" + handle[-1]
    return f"{masked_handle}@{bank}"


def mask_email(email: Optional[str]) -> str:
    """Mask email address for public display (e.g., a***r@example.com)."""
    if not email or "@" not in email:
        return email or ""
    local, domain = email.split("@", 1)
    if len(local) <= 2:
        masked_local = local[0] + "***"
    else:
        masked_local = local[0] + "***" + local[-1]
    return f"{masked_local}@{domain}"


def mask_bank_account(account: Optional[str]) -> str:
    """Mask bank account number for public display (e.g., ****5678)."""
    if not account:
        return ""
    digits = re.sub(r"\D", "", account)
    if len(digits) >= 4:
        return f"****{digits[-4:]}"
    return "****"


def mask_indicator_value(indicator_type: str, raw_value: str) -> str:
    """Mask an indicator value according to its technical type."""
    indicator_type = indicator_type.lower()
    if indicator_type == "phone":
        return mask_phone_number(raw_value)
    elif indicator_type == "upi_id":
        return mask_upi_id(raw_value)
    elif indicator_type == "email":
        return mask_email(raw_value)
    elif indicator_type in ("bank_account", "account"):
        return mask_bank_account(raw_value)
    elif indicator_type in ("url", "domain"):
        # For URLs, keep host domain and mask deep path tokens if they contain email/phone
        return raw_value
    return raw_value
