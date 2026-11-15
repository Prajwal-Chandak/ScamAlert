"""Incident reports, technical indicators, user feedback, and moderation audit logs."""

from datetime import date
from sqlalchemy import (
    Boolean,
    Column,
    Date,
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


class Report(Base):
    """Citizen-submitted scam incident report."""

    __tablename__ = "reports"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    reporter_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    scam_type = Column(String(50), nullable=False, index=True)
    urgency_level = Column(String(20), default="medium", nullable=False)
    financial_loss = Column(Numeric(14, 2), default=0.00, nullable=False)
    currency = Column(String(3), default="INR", nullable=False)
    incident_date = Column(Date, default=date.today, nullable=False)
    status = Column(
        String(30),
        default="submitted",
        index=True,
        nullable=False,
    )  # 'submitted', 'under_review', 'verified', 'rejected', 'resolved'
    composite_risk_score = Column(Float, default=0.0, index=True, nullable=False)
    confidence_score = Column(Float, default=0.0, nullable=False)
    embedding = Column(JSON, nullable=True)
    is_anonymous = Column(Boolean, default=False, nullable=False)
    evidence_url = Column(String(500), nullable=True)
    metadata_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False, index=True)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    # Relationships
    reporter = relationship("User", back_populates="reports")
    indicators = relationship("Indicator", back_populates="report", cascade="all, delete-orphan")
    feedback = relationship("UserFeedback", back_populates="report", cascade="all, delete-orphan")
    moderation_logs = relationship("ModerationLog", back_populates="report")
    analysis_results = relationship("AnalysisResult", back_populates="report")
    campaign_associations = relationship("CampaignReport", back_populates="report", cascade="all, delete-orphan")


class Indicator(Base):
    """Normalized technical indicator extracted from incident report (UPI, phone, URL, APK, etc.)."""

    __tablename__ = "indicators"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    report_id = Column(String(36), ForeignKey("reports.id", ondelete="CASCADE"), nullable=True, index=True)
    indicator_type = Column(String(30), nullable=False, index=True)  # 'phone', 'upi_id', 'url', 'domain', 'apk_hash'
    raw_value = Column(String(500), nullable=False)
    normalized_value = Column(String(500), nullable=False, index=True)
    masked_value = Column(String(500), nullable=False)
    threat_score = Column(Float, default=0.0, nullable=False)
    occurrences_count = Column(Integer, default=1, nullable=False)
    first_seen_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    last_seen_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    report = relationship("Report", back_populates="indicators")
    external_matches = relationship("ExternalMatch", back_populates="indicator", cascade="all, delete-orphan")


class UserFeedback(Base):
    """Community verification, karma ratings, and crowdsourced feedback."""

    __tablename__ = "user_feedback"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    report_id = Column(String(36), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    feedback_type = Column(String(50), nullable=False)  # 'confirm_scam', 'false_positive', 'helpful', 'inaccurate'
    rating = Column(Integer, nullable=True)  # 1 to 5
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    report = relationship("Report", back_populates="feedback")
    user = relationship("User", back_populates="feedback")


class ModerationLog(Base):
    """Immutable audit trail of moderator and administrator decisions."""

    __tablename__ = "moderation_logs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    report_id = Column(String(36), ForeignKey("reports.id", ondelete="SET NULL"), nullable=True, index=True)
    campaign_id = Column(String(36), ForeignKey("campaigns.id", ondelete="SET NULL"), nullable=True, index=True)
    moderator_id = Column(String(36), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    action = Column(String(50), nullable=False)  # 'status_change', 'verify_scam', 'reject_scam', 'escalate'
    previous_status = Column(String(50), nullable=True)
    new_status = Column(String(50), nullable=True)
    notes = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    report = relationship("Report", back_populates="moderation_logs")
    campaign = relationship("Campaign", back_populates="moderation_logs")
    moderator = relationship("User", back_populates="moderation_logs")
