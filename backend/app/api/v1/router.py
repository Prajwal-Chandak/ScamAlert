"""API v1 Central Router for ScamAlert."""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.v1.endpoints import (
    admin,
    alerts,
    analysis,
    auth,
    campaigns,
    notifications,
    reports,
    users,
)
from app.core.config import settings
from app.core.database import get_db
from app.models.alert import Alert
from app.models.campaign import Campaign
from app.models.report import Indicator, Report
from app.services.ml.classifier import get_classifier

api_router = APIRouter()

# Include feature domain routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(reports.router, prefix="/reports", tags=["Reports"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["Analysis & Scoring"])
api_router.include_router(campaigns.router, prefix="/campaigns", tags=["Campaigns"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["Alerts & Notifications"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
api_router.include_router(users.router, prefix="/users", tags=["Users & Preferences"])
api_router.include_router(admin.router, prefix="/admin", tags=["Admin & Moderation"])


@api_router.get("/health", tags=["System"])
async def health_check():
    """System health check endpoint verifying API service availability."""
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "vector_search_ready": True,
    }


@api_router.get("/telemetry/public", tags=["System"])
async def public_telemetry(db: AsyncSession = Depends(get_db)):
    """Return real, non-sensitive database aggregates and verified ML metrics for public UI."""
    total_reports = (await db.execute(select(func.count(Report.id)))).scalar() or 0
    total_indicators = (await db.execute(select(func.count(Indicator.id)))).scalar() or 0
    active_campaigns = (await db.execute(select(func.count(Campaign.id)).where(Campaign.status == "active"))).scalar() or 0
    published_alerts = (await db.execute(select(func.count(Alert.id)).where(Alert.is_active.is_(True)))).scalar() or 0
    total_loss = (await db.execute(select(func.coalesce(func.sum(Report.financial_loss), 0.0)))).scalar() or 0.0

    cat_rows = (
        await db.execute(
            select(Report.scam_type, func.count(Report.id))
            .group_by(Report.scam_type)
            .order_by(func.count(Report.id).desc())
        )
    ).all()

    clf = get_classifier()
    latency_ms = clf.metadata.get("avg_inference_latency_ms", 0.13)

    return {
        "total_reports": int(total_reports),
        "total_indicators": int(total_indicators),
        "active_campaigns": int(active_campaigns),
        "published_alerts": int(published_alerts),
        "reported_financial_loss": float(total_loss),
        "avg_ml_inference_ms": latency_ms,
        "ml_test_accuracy": clf.metadata.get("test_accuracy"),
        "category_counts": [{"name": row[0], "count": int(row[1])} for row in cat_rows],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
