"""Schemas for administration, moderation workflows, and platform analytics."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class AdminModerateRequest(BaseModel):
    """Payload for submitting a moderation decision."""

    status: str = Field(..., description="verified, rejected, under_review, resolved")
    campaign_id: Optional[str] = None
    notes: str = Field(..., min_length=3, description="Justification for moderation audit log")


class ModerationLogOut(BaseModel):
    """Audit log entry representation."""

    id: str
    report_id: Optional[str] = None
    campaign_id: Optional[str] = None
    moderator_id: str
    action: str
    previous_status: Optional[str] = None
    new_status: Optional[str] = None
    notes: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminOverviewOut(BaseModel):
    """Platform-wide operational overview statistics."""

    total_users: int
    total_reports: int
    total_verified_scams: int
    active_campaigns: int
    total_financial_loss_reported: float
    unreviewed_reports_count: int

    model_config = ConfigDict(from_attributes=True)


class AdminAnalyticsOut(BaseModel):
    """Detailed analytics aggregation for administrative review."""

    reports_by_scam_type: Dict[str, int]
    reports_by_status: Dict[str, int]
    top_threat_indicators_count: int
    active_alerts_count: int
    monthly_loss_aggregation: List[Dict[str, Any]] = []
    ml_metrics: Optional[Dict[str, Any]] = None

    model_config = ConfigDict(from_attributes=True)
