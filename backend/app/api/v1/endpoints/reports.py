"""Incident reporting endpoints under /api/v1/reports."""

from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user, get_optional_current_user
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.report import (
    FeedbackCreate,
    FeedbackOut,
    ReportCreate,
    ReportOut,
    ReportUpdate,
)
from app.services import report_service

router = APIRouter()


@router.post(
    "",
    response_model=ReportOut,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a new scam incident report",
)
async def submit_report(
    payload: ReportCreate,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Ingest a new citizen incident report.

    Automatically extracts indicators, checks for duplicate reports,
    evaluates baseline risk score, and maps to campaigns.
    """
    return await report_service.create_report(
        db=db,
        user=current_user,
        payload=payload,
    )


@router.get(
    "",
    response_model=PaginatedResponse[ReportOut],
    status_code=status.HTTP_200_OK,
    summary="List scam incident reports with optional filters",
)
async def list_reports(
    scam_type: Optional[str] = Query(None, description="Filter by scam category (e.g. upi_fraud, job_scam)"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status (e.g. submitted, verified)"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve public paginated scam reports with masked personal identifiers."""
    items, total = await report_service.list_reports(
        db=db,
        scam_type=scam_type,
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
    "/{report_id}",
    response_model=ReportOut,
    status_code=status.HTTP_200_OK,
    summary="Get single scam report details",
)
async def get_report(
    report_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Retrieve a specific scam incident report by identifier."""
    return await report_service.get_report_by_id(db=db, report_id=report_id)


@router.patch(
    "/{report_id}",
    response_model=ReportOut,
    status_code=status.HTTP_200_OK,
    summary="Update report details",
)
async def update_report(
    report_id: str,
    payload: ReportUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update fields of an existing report (permitted for reporter, moderator, or admin)."""
    return await report_service.update_report(
        db=db,
        report_id=report_id,
        user=current_user,
        payload=payload,
    )


@router.post(
    "/{report_id}/feedback",
    response_model=FeedbackOut,
    status_code=status.HTTP_201_CREATED,
    summary="Submit community feedback / verification karma",
)
async def add_feedback(
    report_id: str,
    payload: FeedbackCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Submit community verification or false positive confirmation."""
    return await report_service.add_report_feedback(
        db=db,
        report_id=report_id,
        user=current_user,
        payload=payload,
    )
