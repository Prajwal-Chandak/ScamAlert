"""Analysis results, threat intelligence sources, external lookups, and model versioning."""

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import VectorType, generate_uuid, utc_now


class AnalysisResult(Base):
    """Historical and real-time scam analysis results with explainability breakdowns."""

    __tablename__ = "analysis_results"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    report_id = Column(String(36), ForeignKey("reports.id", ondelete="SET NULL"), nullable=True, index=True)
    analysis_type = Column(String(30), nullable=False)  # 'message', 'url', 'phone', 'screenshot'
    input_text = Column(Text, nullable=True)
    input_target = Column(String(500), nullable=True)
    risk_score = Column(Float, nullable=False)  # 0.0 to 100.0
    risk_verdict = Column(String(50), nullable=False)  # 'BENIGN', 'CAUTION', 'SUSPICIOUS', 'CRITICAL_THREAT'
    primary_category = Column(String(50), nullable=False)
    confidence = Column(Float, default=0.90, nullable=False)
    model_version = Column(String(50), default="all-MiniLM-L6-v2:1.0", nullable=False)
    explainability_factors = Column(JSON, default=list, nullable=False)
    recommended_actions = Column(JSON, default=list, nullable=False)
    embedding_vector = Column(VectorType(384), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False, index=True)

    report = relationship("Report", back_populates="analysis_results")


class ThreatSource(Base):
    """Registry of external threat intelligence providers (VirusTotal, Google SafeBrowsing, WHOIS)."""

    __tablename__ = "threat_sources"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), unique=True, index=True, nullable=False)
    source_type = Column(String(50), nullable=False)  # 'api', 'feed', 'heuristics', 'crawler'
    base_url = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    reliability_weight = Column(Float, default=1.0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    matches = relationship("ExternalMatch", back_populates="threat_source", cascade="all, delete-orphan")


class ExternalMatch(Base):
    """Correlation log of external security API responses against detected indicators."""

    __tablename__ = "external_matches"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    indicator_id = Column(String(36), ForeignKey("indicators.id", ondelete="CASCADE"), nullable=False, index=True)
    threat_source_id = Column(String(36), ForeignKey("threat_sources.id", ondelete="CASCADE"), nullable=False)
    match_value = Column(String(500), nullable=False)
    is_malicious = Column(Boolean, default=False, nullable=False)
    threat_score = Column(Float, default=0.0, nullable=False)
    details_json = Column(JSON, default=dict, nullable=False)
    checked_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    indicator = relationship("Indicator", back_populates="external_matches")
    threat_source = relationship("ThreatSource", back_populates="matches")


class ModelVersion(Base):
    """Registry of deployed NLP, embedding, and classification models."""

    __tablename__ = "model_versions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    model_name = Column(String(100), nullable=False, index=True)
    version = Column(String(50), nullable=False)
    framework = Column(String(50), default="PyTorch / SentenceTransformers", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    accuracy_f1 = Column(Float, nullable=True)
    description = Column(Text, nullable=True)
    deployed_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
