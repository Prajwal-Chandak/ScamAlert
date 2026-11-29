"""Early warning community alerts and user notification models."""

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import generate_uuid, utc_now


class Alert(Base):
    """Broadcast early warning alerts issued for widespread or critical campaigns."""

    __tablename__ = "alerts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    campaign_id = Column(String(36), ForeignKey("campaigns.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(255), nullable=False)
    alert_level = Column(String(30), nullable=False, index=True)  # 'info', 'warning', 'critical' or 5-tier severity
    severity = Column(String(40), default="advisory", nullable=False, index=True)  # informational, advisory, elevated_risk, high_risk, critical_verified_threat
    lifecycle_status = Column(String(30), default="published", nullable=False, index=True)  # draft, pending_verification, approved, published, updated, expired, withdrawn
    category = Column(String(50), nullable=False, index=True)
    target_region = Column(String(100), default="ALL", nullable=False, index=True)
    message = Column(Text, nullable=False)
    evidence_summary = Column(Text, nullable=True)
    recommended_actions = Column(JSON, default=list, nullable=False)
    source_info = Column(String(255), default="ScamAlert Intelligence Desk", nullable=False)
    indicators_preview = Column(JSON, default=list, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    approved_by = Column(String(36), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    campaign = relationship("Campaign", back_populates="alerts")
    notifications = relationship("Notification", back_populates="alert", cascade="all, delete-orphan")


class Notification(Base):
    """Targeted and broadcast in-app notifications for users."""

    __tablename__ = "notifications"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    alert_id = Column(String(36), ForeignKey("alerts.id", ondelete="CASCADE"), nullable=True, index=True)
    title = Column(String(255), nullable=False)
    body = Column(Text, nullable=False)
    notification_type = Column(String(50), default="alert", nullable=False)  # 'alert', 'report_update', 'security', 'system'
    is_read = Column(Boolean, default=False, nullable=False, index=True)
    data_payload = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False, index=True)

    user = relationship("User", back_populates="notifications")
    alert = relationship("Alert", back_populates="notifications")
