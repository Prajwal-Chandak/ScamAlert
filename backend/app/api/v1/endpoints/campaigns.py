"""Scam campaign endpoints under /api/v1/campaigns."""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import require_moderator
from app.models.user import User
from app.schemas.campaign import (
    AssociationModerationRequest,
    CampaignDetailOut,
    CampaignGraphResponse,
    CampaignOut,
)
from app.schemas.common import PaginatedResponse
from app.services import campaign_service

router = APIRouter()


@router.get(
    "",
    response_model=PaginatedResponse[CampaignOut],
    status_code=status.HTTP_200_OK,
    summary="List coordinated scam campaigns",
)
async def list_campaigns(
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status (active, contained, dormant)"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve paginated coordinated scam campaigns and syndicate intelligence."""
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


@router.post(
    "/demo-seed",
    status_code=status.HTTP_200_OK,
    summary="Explicitly populate demonstration campaign data for evaluation",
)
async def seed_demo_campaigns(
    current_user: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    """Explicitly seed demonstration campaign syndicates for presentation/evaluation mode."""
    await campaign_service.ensure_seed_campaigns(db=db, force=True)
    return {
        "status": "success",
        "message": "Demonstration campaign syndicate dataset populated successfully.",
        "mode": "DEMO_EVALUATION",
    }


@router.get(
    "/associations/proposed",
    status_code=status.HTTP_200_OK,
    summary="List proposed campaign report correlations awaiting moderator review",
)
async def list_proposed_associations(
    current_user: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
):
    """Fetch unapproved campaign-report associations proposed by the correlation engine."""
    return await campaign_service.list_proposed_associations(db=db)


@router.get(
    "/{campaign_id}",
    response_model=CampaignDetailOut,
    status_code=status.HTTP_200_OK,
    summary="Get single campaign detail with linked report IDs",
)
async def get_campaign(
    campaign_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Retrieve full campaign overview and linked incident reports."""
    return await campaign_service.get_campaign_by_id(
        db=db,
        campaign_id=campaign_id,
    )


@router.get(
    "/{campaign_id}/graph",
    response_model=CampaignGraphResponse,
    status_code=status.HTTP_200_OK,
    summary="Get real Cytoscape-formatted graph data for campaign",
)
async def get_campaign_graph(
    campaign_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Fetch nodes and edges dynamically correlated from campaign reports and IOCs."""
    return await campaign_service.get_campaign_graph_data(
        db=db,
        campaign_id=campaign_id,
    )


@router.post(
    "/{campaign_id}/reports/{report_id}/approve",
    status_code=status.HTTP_200_OK,
    summary="Moderator approval of proposed report association",
)
async def approve_association(
    campaign_id: str,
    report_id: str,
    payload: Optional[AssociationModerationRequest] = None,
    current_user: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    """Approve a proposed incident report association with this campaign syndicate."""
    notes = payload.notes if payload else None
    return await campaign_service.approve_campaign_association(
        db=db,
        campaign_id=campaign_id,
        report_id=report_id,
        moderator=current_user,
        notes=notes,
    )


@router.post(
    "/{campaign_id}/reports/{report_id}/reject",
    status_code=status.HTTP_200_OK,
    summary="Moderator rejection of proposed report association",
)
async def reject_association(
    campaign_id: str,
    report_id: str,
    payload: Optional[AssociationModerationRequest] = None,
    current_user: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    """Reject a proposed incident report association with this campaign syndicate."""
    notes = payload.notes if payload else None
    return await campaign_service.reject_campaign_association(
        db=db,
        campaign_id=campaign_id,
        report_id=report_id,
        moderator=current_user,
        notes=notes,
    )
