"""Administration, moderation queues, and operational analytics under /api/v1/admin."""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import require_admin, require_moderator
from app.models.user import User
from app.schemas.admin import (
    AdminAnalyticsOut,
    AdminModerateRequest,
    AdminOverviewOut,
    ModerationLogOut,
)
from app.schemas.campaign import CampaignOut
from app.schemas.common import PaginatedResponse
from app.schemas.report import ReportOut
from app.services import admin_service, campaign_service
from app.services.fcm_service import is_fcm_configured
from app.services.ml.classifier import get_ml_evaluation_summary
from app.services.ml.embeddings import get_embedding_status

router = APIRouter()


@router.get(
    "/overview",
    response_model=AdminOverviewOut,
    status_code=status.HTTP_200_OK,
    summary="Get platform operational overview metrics",
)
async def get_overview(
    current_user: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve national incident counts, loss aggregates, and triage queue depth."""
    return await admin_service.get_admin_overview(db=db)


@router.get(
    "/reports",
    response_model=PaginatedResponse[ReportOut],
    status_code=status.HTTP_200_OK,
    summary="List reports for moderation triage queue",
)
async def list_reports_for_moderation(
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status (submitted, under_review, etc.)"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve unmasked reports for moderation review."""
    items, total = await admin_service.list_admin_reports(
        db=db,
        status=status_filter,
        page=page,
        size=size,
    )
    total_pages = (total + size - 1) // size if total > 0 else 0
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        size=size,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_prev=page > 1,
    )


@router.patch(
    "/reports/{report_id}/moderate",
    response_model=ModerationLogOut,
    status_code=status.HTTP_200_OK,
    summary="Execute moderation action on a report",
)
async def moderate_report(
    report_id: str,
    payload: AdminModerateRequest,
    current_user: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
):
    """Update report verification status and record an immutable moderation audit log."""
    return await admin_service.moderate_report(
        db=db,
        report_id=report_id,
        moderator=current_user,
        payload=payload,
    )


@router.get(
    "/analytics",
    response_model=AdminAnalyticsOut,
    status_code=status.HTTP_200_OK,
    summary="Get detailed fraud analytics and category distributions",
)
async def get_analytics(
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve detailed distribution metrics across scam types, threat statuses, and regions."""
    return await admin_service.get_admin_analytics(db=db)


@router.get(
    "/campaigns",
    response_model=PaginatedResponse[CampaignOut],
    status_code=status.HTTP_200_OK,
    summary="List campaigns for administrative review",
)
async def list_admin_campaigns(
    status_filter: Optional[str] = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
):
    """Administrative review of active, contained, or dormant fraud campaigns."""
    items, total = await campaign_service.list_campaigns(
        db=db,
        status=status_filter,
        page=page,
        size=size,
    )
    total_pages = (total + size - 1) // size if total > 0 else 0
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        size=size,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_prev=page > 1,
    )


@router.get(
    "/ml-evaluation",
    status_code=status.HTTP_200_OK,
    summary="Retrieve ML model evaluation metrics (Indian typology + UCI public benchmark)",
)
async def get_ml_evaluation(
    current_user: User = Depends(require_moderator),
) -> Dict[str, Any]:
    """Return real measured ML evaluation reports across Indian fraud classes and UCI SMS Spam."""
    return get_ml_evaluation_summary()


@router.get(
    "/providers-health",
    status_code=status.HTTP_200_OK,
    summary="Monitor health and configuration status of ML, embedding, FCM, and external threat APIs",
)
async def get_providers_health(
    current_user: User = Depends(require_moderator),
) -> Dict[str, Any]:
    """Return non-secret health and configuration telemetry for all intelligence providers."""
    fcm_ok, fcm_reason = is_fcm_configured()
    emb_status = get_embedding_status()
    return {
        "embeddings": emb_status,
        "google_safe_browsing": {
            "configured": bool((settings.GOOGLE_SAFE_BROWSING_API_KEY or "").strip()),
            "endpoint": "Safe Browsing Lookup v4 (non-commercial)",
        },
        "abuse_ch_urlhaus": {
            "configured": bool((settings.URLHAUS_AUTH_KEY or "").strip()),
            "auth_required_note": "Free Auth-Key from https://auth.abuse.ch/ required for live URLhaus queries",
        },
        "firebase_fcm": {
            "configured": fcm_ok,
            "reason": fcm_reason,
        },
    }
