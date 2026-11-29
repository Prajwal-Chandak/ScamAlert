"""Schemas for early warning community alerts, notifications, and device registration."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class AlertCreate(BaseModel):
    """Payload to dispatch or draft a targeted early warning threat alert."""

    title: str = Field(..., min_length=5, max_length=255)
    alert_level: str = Field("warning", description="info, warning, or critical")
    severity: Optional[str] = Field(None, description="informational, advisory, elevated_risk, high_risk, critical_verified_threat")
    lifecycle_status: str = Field("published", description="draft, pending_verification, approved, published")
    category: str = Field(..., description="Modus operandi category")
    target_region: str = Field("ALL", description="State or ALL")
    message: str = Field(..., min_length=10)
    evidence_summary: Optional[str] = None
    recommended_actions: List[str] = []
    source_info: str = "ScamAlert Intelligence Desk"
    campaign_id: Optional[str] = None
    indicators_preview: List[Dict[str, Any]] = []
    expires_in_hours: int = Field(72, ge=1, le=720)


class AlertLifecycleTransitionRequest(BaseModel):
    """Moderator/Admin action to transition an alert's lifecycle status."""

    target_status: str = Field(..., description="approved, published, updated, withdrawn, expired")
    notes: Optional[str] = None
    severity: Optional[str] = None
    message: Optional[str] = None


class AlertOut(BaseModel):
    """Broadcast early warning alert representation."""

    id: str
    campaign_id: Optional[str] = None
    title: str
    alert_level: str
    severity: str = "advisory"
    lifecycle_status: str = "published"
    category: str
    target_region: str
    message: str
    evidence_summary: Optional[str] = None
    recommended_actions: List[str] = []
    source_info: str = "ScamAlert Intelligence Desk"
    indicators_preview: List[Dict[str, Any]] = []
    is_active: bool
    approved_by: Optional[str] = None
    published_at: Optional[datetime] = None
    expires_at: datetime
    updated_at: Optional[datetime] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NotificationOut(BaseModel):
    """In-app citizen notification representation."""

    id: str
    user_id: Optional[str] = None
    alert_id: Optional[str] = None
    title: str
    body: str
    notification_type: str
    is_read: bool
    data_payload: Dict[str, Any] = {}
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DeviceRegisterRequest(BaseModel):
    """Payload to register an FCM device token."""

    fcm_token: str = Field(..., min_length=10)
    device_type: str = Field(..., description="android, ios, or web")
    device_model: Optional[str] = None
    app_version: Optional[str] = None
