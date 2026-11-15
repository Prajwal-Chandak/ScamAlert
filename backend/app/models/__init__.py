"""Export all 16 core SQLAlchemy models for centralized access and Alembic migration discovery."""

from app.models.user import User, UserSession, UserPreference, RegisteredDevice
from app.models.report import Report, Indicator, UserFeedback, ModerationLog
from app.models.analysis import AnalysisResult, ThreatSource, ExternalMatch, ModelVersion
from app.models.campaign import Campaign, CampaignReport
from app.models.alert import Alert, Notification

__all__ = [
    # 1. users
    "User",
    # 2. user_sessions
    "UserSession",
    # 3. reports
    "Report",
    # 4. indicators
    "Indicator",
    # 5. analysis_results
    "AnalysisResult",
    # 6. external_matches
    "ExternalMatch",
    # 7. threat_sources
    "ThreatSource",
    # 8. campaigns
    "Campaign",
    # 9. campaign_reports
    "CampaignReport",
    # 10. alerts
    "Alert",
    # 11. notifications
    "Notification",
    # 12. user_preferences
    "UserPreference",
    # 13. registered_devices
    "RegisteredDevice",
    # 14. moderation_logs
    "ModerationLog",
    # 15. user_feedback
    "UserFeedback",
    # 16. model_versions
    "ModelVersion",
]
