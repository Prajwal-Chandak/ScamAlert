"""Schemas for real-time scam analysis across message text, URLs, phone numbers, and screenshots."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class MessageAnalysisRequest(BaseModel):
    """Payload to analyze a message text (SMS, WhatsApp, email, social)."""

    message: str = Field(..., min_length=5, description="Suspicious communication text")


class UrlAnalysisRequest(BaseModel):
    """Payload to analyze a suspicious link or domain."""

    url: str = Field(..., min_length=4, description="URL or domain string to inspect")


class PhoneAnalysisRequest(BaseModel):
    """Payload to inspect a caller / WhatsApp phone number."""

    phone: str = Field(..., min_length=7, description="Phone number with or without country prefix")


class ExplainabilityFactor(BaseModel):
    """Single explainable risk contribution factor."""

    factor: str
    impact: str
    description: str


class AnalysisResponse(BaseModel):
    """Explainable scam risk assessment response."""

    id: str
    analysis_type: str
    input_target: Optional[str] = None
    risk_score: float
    risk_verdict: str  # 'BENIGN', 'CAUTION', 'SUSPICIOUS', 'CRITICAL_THREAT'
    primary_category: str
    confidence: float
    model_version: str
    explainability_factors: List[ExplainabilityFactor] = []
    recommended_actions: List[str] = []
    extracted_indicators: List[Dict[str, Any]] = []
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
