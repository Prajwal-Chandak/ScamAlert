"""API v1 Central Router for ScamAlert."""

from datetime import datetime, timezone
from fastapi import APIRouter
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
