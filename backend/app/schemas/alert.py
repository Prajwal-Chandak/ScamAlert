"""Schemas for early warning community alerts, notifications, and device registration."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class AlertCreate(BaseModel):
    """Payload to dispatch a new targeted early warning threat alert."""

    title: str = Field(..., min_length=5, max_length=255)
    alert_level: str = Field("warning", description="info, warning, or critical")
    category: str = Field(..., description="Modus operandi category")
    target_region: str = Field("ALL", description="State or ALL")
    message: str = Field(..., min_length=10)
    campaign_id: Optional[str] = None
    indicators_preview: List[Dict[str, Any]] = []
    expires_in_hours: int = Field(72, ge=1, le=720)


class AlertOut(BaseModel):
    """Broadcast early warning alert representation."""

    id: str
    campaign_id: Optional[str] = None
    title: str
    alert_level: str
    category: str
    target_region: str
    message: str
    indicators_preview: List[Dict[str, Any]] = []
    is_active: bool
    expires_at: datetime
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
