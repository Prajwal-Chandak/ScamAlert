"""Text preprocessing and Hinglish normalization pipeline for cyber fraud messages."""

import re
from typing import List

# Hinglish to normalized canonical fraud terms dictionary
HINGLISH_MAP = {
    "bijli": "electricity",
    "bill": "bill",
    "batti": "electricity",
    "light": "electricity",
    "kat": "disconnect",
    "kategi": "disconnect",
    "kaat": "disconnect",
    "turant": "immediately",
    "jaldi": "immediately",
    "sampark": "contact",
    "karo": "do",
    "karein": "do",
    "adhikari": "officer",
    "naukri": "job",
    "kamai": "earn",
    "paisa": "money",
    "paise": "money",
    "rupya": "money",
    "rupaye": "money",
    "inam": "lottery reward",
    "jeeta": "won reward",
    "jeeto": "win reward",
    "khata": "account",
    "band": "blocked",
    "ruk": "stopped",
    "dhamki": "threat blackmail",
    "police": "police law enforcement",
    "thana": "police station",
    "giraftar": "arrest",
    "giraftari": "arrest",
}

URL_REGEX = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
PHONE_REGEX = re.compile(r"(?:\+91[\-\s]?)?[6-9]\d{9}\b")
UPI_REGEX = re.compile(r"[\w\.\-]+@(?:okhdfcbank|okaxis|okicici|oksbi|ybl|paytm|apl|ibl|axl)\b", re.IGNORECASE)


def normalize_hinglish(text: str) -> str:
    """Replace common Hinglish fraud words with canonical tokens."""
    tokens = text.split()
    normalized = []
    for t in tokens:
        clean_t = re.sub(r"[^\w]", "", t.lower())
        if clean_t in HINGLISH_MAP:
            normalized.append(HINGLISH_MAP[clean_t])
        else:
            normalized.append(t)
    return " ".join(normalized)


def clean_text(text: str, preserve_indicators: bool = False) -> str:
    """Preprocess text for feature extraction and machine learning classification."""
    if not text:
        return ""

    # Replace newlines and multi-spaces
    t = text.replace("\r", " ").replace("\n", " ")

    # Expand Hinglish terms
    t = normalize_hinglish(t)

    if not preserve_indicators:
        # Mask URLs and Phones as semantic tokens
        t = URL_REGEX.sub(" URL_TOKEN ", t)
        t = PHONE_REGEX.sub(" PHONE_TOKEN ", t)
        t = UPI_REGEX.sub(" UPI_TOKEN ", t)

    # Convert to lowercase
    t = t.lower()

    # Remove extraneous symbols while keeping semantic words
    t = re.sub(r"[^\w\s_]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()

    return t
