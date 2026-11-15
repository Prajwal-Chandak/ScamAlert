"""Scam analysis and risk scoring endpoints under /api/v1/analysis."""

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.analysis import (
    AnalysisResponse,
    MessageAnalysisRequest,
    PhoneAnalysisRequest,
    UrlAnalysisRequest,
)
from app.services import analysis_service

router = APIRouter()


@router.post(
    "/message",
    response_model=AnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze communication message text",
)
async def analyze_message(
    payload: MessageAnalysisRequest,
    db: AsyncSession = Depends(get_db),
):
    """Analyze communication message text for scam patterns, urgency, and technical indicators."""
    return await analysis_service.analyze_message_text(
        db=db,
        message_text=payload.message,
    )


@router.post(
    "/url",
    response_model=AnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze suspicious URL or domain target",
)
async def analyze_url(
    payload: UrlAnalysisRequest,
    db: AsyncSession = Depends(get_db),
):
    """Analyze suspicious URL for domain reputation, typosquatting, and malicious downloads."""
    return await analysis_service.analyze_url_target(
        db=db,
        url_string=payload.url,
    )


@router.post(
    "/phone",
    response_model=AnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze suspicious phone number",
)
async def analyze_phone(
    payload: PhoneAnalysisRequest,
    db: AsyncSession = Depends(get_db),
):
    """Inspect phone number against verified scam databases and community reports."""
    return await analysis_service.analyze_phone_target(
        db=db,
        phone_string=payload.phone,
    )


@router.post(
    "/screenshot",
    response_model=AnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze screenshot image evidence",
)
async def analyze_screenshot(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload and analyze screenshot image evidence (PNG, JPG, WebP max 5MB)."""
    return await analysis_service.analyze_screenshot_upload(
        db=db,
        file=file,
    )


@router.get(
    "/{analysis_id}",
    response_model=AnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Get saved analysis result by identifier",
)
async def get_analysis(
    analysis_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details and factor explainability breakdown of a prior analysis."""
    return await analysis_service.get_analysis_by_id(
        db=db,
        analysis_id=analysis_id,
    )
