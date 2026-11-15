"""Scam campaign syndicates and incident report correlation mappings."""

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import generate_uuid, utc_now


class Campaign(Base):
    """Clustered fraud syndicate or coordinated campaign linking multiple reports."""

    __tablename__ = "campaigns"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    primary_category = Column(String(50), nullable=False, index=True)
    severity = Column(String(20), default="medium", nullable=False)  # 'low', 'medium', 'high', 'critical'
    total_reports_count = Column(Integer, default=1, nullable=False)
    total_financial_loss = Column(Numeric(14, 2), default=0.00, nullable=False)
    status = Column(String(30), default="active", nullable=False, index=True)  # 'active', 'contained', 'dormant', 'archived'
    indicators_summary = Column(JSON, default=list, nullable=False)
    first_detected_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    last_active_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    reports = relationship("CampaignReport", back_populates="campaign", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="campaign")
    moderation_logs = relationship("ModerationLog", back_populates="campaign")


class CampaignReport(Base):
    """Many-to-many link between a campaign and its associated incident reports."""

    __tablename__ = "campaign_reports"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    campaign_id = Column(String(36), ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False, index=True)
    report_id = Column(String(36), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False, index=True)
    association_type = Column(String(50), nullable=False)  # 'shared_indicator', 'semantic_similarity', 'manual_moderator'
    confidence_score = Column(Float, default=1.0, nullable=False)
    linked_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    campaign = relationship("Campaign", back_populates="reports")
    report = relationship("Report", back_populates="campaign_associations")
