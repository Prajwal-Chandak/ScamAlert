"""Schemas for incident reports, indicators, and community feedback."""

from datetime import date, datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class IndicatorOut(BaseModel):
    """Extracted technical indicator representation with PII masking."""

    id: str
    indicator_type: str
    masked_value: str
    threat_score: float
    occurrences_count: int

    model_config = ConfigDict(from_attributes=True)


class ReportCreate(BaseModel):
    """Payload for submitting a new scam incident report."""

    title: str = Field(..., min_length=5, max_length=255)
    description: str = Field(..., min_length=15, description="Full narrative or lure message")
    scam_type: str = Field(..., description="e.g. upi_fraud, job_scam, electricity_bill, phishing")
    urgency_level: str = Field("medium", description="low, medium, high, critical")
    financial_loss: float = Field(0.00, ge=0.0)
    currency: str = Field("INR", max_length=3)
    incident_date: date
    is_anonymous: bool = False
    evidence_url: Optional[str] = None
    metadata_json: Optional[Dict[str, Any]] = None


class ReportUpdate(BaseModel):
    """Payload for updating an existing report."""

    title: Optional[str] = Field(None, min_length=5, max_length=255)
    description: Optional[str] = Field(None, min_length=15)
    scam_type: Optional[str] = None
    urgency_level: Optional[str] = None
    financial_loss: Optional[float] = Field(None, ge=0.0)
    status: Optional[str] = None  # 'submitted', 'under_review', 'verified', 'rejected', 'resolved'


class ReportOut(BaseModel):
    """Public/authorized representation of a scam report."""

    id: str
    reporter_id: Optional[str] = None
    title: str
    description: str
    scam_type: str
    urgency_level: str
    financial_loss: float
    currency: str
    incident_date: date
    status: str
    composite_risk_score: float
    confidence_score: float
    is_anonymous: bool
    evidence_url: Optional[str] = None
    indicators: List[IndicatorOut] = []
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FeedbackCreate(BaseModel):
    """Payload for submitting user verification feedback / community karma."""

    feedback_type: str = Field(..., description="confirm_scam, false_positive, helpful, inaccurate")
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = None


class FeedbackOut(BaseModel):
    """Feedback item response."""

    id: str
    report_id: str
    user_id: str
    feedback_type: str
    rating: Optional[int]
    comment: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
