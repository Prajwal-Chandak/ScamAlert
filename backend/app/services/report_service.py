"""Incident report ingestion, duplicate detection, indicator extraction, and community feedback."""

from datetime import datetime, timezone
from typing import List, Optional, Tuple
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.core.exceptions import EntityNotFoundException, PermissionDeniedException
from app.models.campaign import Campaign, CampaignReport
from app.models.report import Indicator, Report, UserFeedback
from app.models.user import User
from app.schemas.report import (
    FeedbackCreate,
    FeedbackOut,
    IndicatorOut,
    ReportCreate,
    ReportOut,
    ReportUpdate,
)
from app.services.campaign_service import correlate_incident_report
from app.services.ml.embeddings import find_similar_reports, generate_embedding
from app.services.realtime_bus import publish_event
from app.utils.extractor import extract_indicators_from_text


async def detect_duplicates(
    db: AsyncSession,
    text: str,
    normalized_indicators: List[str],
) -> Tuple[bool, Optional[str]]:
    """Check whether a substantially identical report or shared infrastructure already exists."""
    # 1. Exact or near-exact narrative duplicate check
    clean_text = text.strip()
    narrative_match = await db.execute(
        select(Report.id).where(Report.description == clean_text).limit(1)
    )
    dup_id = narrative_match.scalars().first()
    if dup_id:
        return True, dup_id

    # 2. Check if multiple high-confidence indicators match an existing report
    if normalized_indicators:
        indicator_matches = await db.execute(
            select(Indicator.report_id, func.count(Indicator.id).label("matches"))
            .where(Indicator.normalized_value.in_(normalized_indicators))
            .group_by(Indicator.report_id)
            .having(func.count(Indicator.id) >= 2)
            .limit(1)
        )
        row = indicator_matches.first()
        if row and row[0]:
            return True, row[0]

    return False, None


def calculate_baseline_risk(
    urgency_level: str,
    indicators_count: int,
    loss: float,
    has_apk: bool,
) -> float:
    """Calculate baseline composite risk score (0-100) before ML refinement."""
    score = 40.0  # Base prior

    # Urgency multiplier
    urgency_map = {"low": 0.0, "medium": 15.0, "high": 25.0, "critical": 35.0}
    score += urgency_map.get(urgency_level.lower(), 15.0)

    # Indicator density
    score += min(20.0, indicators_count * 5.0)

    # High risk dropper APK
    if has_apk:
        score += 25.0

    # Incurred financial loss
    if loss > 0:
        score += 15.0

    return min(100.0, score)


async def create_report(
    db: AsyncSession,
    user: Optional[User],
    payload: ReportCreate,
) -> ReportOut:
    """Ingest a new scam report, harvest indicators, detect duplicates, and associate with campaigns."""
    # 1. Extract technical indicators from description text
    extracted = extract_indicators_from_text(payload.description)
    norm_vals = [i["normalized_value"] for i in extracted]

    # Generate 384-dimensional dense semantic embedding
    embedding_vec = generate_embedding(f"{payload.title} {payload.description}")

    # 2. Check for duplicate incidents (heuristic + semantic vector similarity)
    is_dup, duplicate_of_id = await detect_duplicates(db, payload.description, norm_vals)
    if not is_dup:
        sem_matches = await find_similar_reports(db, embedding_vec, similarity_threshold=0.88, limit=1)
        if sem_matches:
            is_dup = True
            duplicate_of_id = sem_matches[0][0].id

    has_apk = any(i["indicator_type"] == "apk_hash" for i in extracted)
    risk_score = calculate_baseline_risk(
        payload.urgency_level,
        len(extracted),
        payload.financial_loss,
        has_apk,
    )

    metadata = payload.metadata_json or {}
    if is_dup:
        metadata["duplicate_detection"] = {
            "is_duplicate": True,
            "matched_report_id": duplicate_of_id,
        }

    report = Report(
        reporter_id=user.id if user and not payload.is_anonymous else None,
        title=payload.title.strip(),
        description=payload.description.strip(),
        scam_type=payload.scam_type.strip().lower(),
        urgency_level=payload.urgency_level.strip().lower(),
        financial_loss=payload.financial_loss,
        currency=payload.currency.upper(),
        incident_date=payload.incident_date,
        status="submitted",
        composite_risk_score=risk_score,
        confidence_score=0.92 if is_dup else 0.85,
        is_anonymous=payload.is_anonymous or (user is None),
        evidence_url=payload.evidence_url,
        metadata_json=metadata,
        embedding=embedding_vec,
    )
    db.add(report)
    await db.flush()

    # 3. Save extracted technical indicators
    indicator_models = []
    for item in extracted:
        ind = Indicator(
            report_id=report.id,
            indicator_type=item["indicator_type"],
            raw_value=item["raw_value"],
            normalized_value=item["normalized_value"],
            masked_value=item["masked_value"],
            threat_score=85.0 if item["indicator_type"] == "apk_hash" else 65.0,
            occurrences_count=1,
        )
        db.add(ind)
        indicator_models.append(ind)

    # 4. Campaign Syndicate Correlation Engine
    await correlate_incident_report(db, report)

    # 5. Reward reporter with reputation karma
    if user and not payload.is_anonymous:
        user.reputation_score += 5

    await db.commit()
    await db.refresh(report)

    await publish_event("report_submitted", {
        "report_id": report.id,
        "scam_type": report.scam_type,
        "urgency_level": report.urgency_level,
        "status": report.status,
    })

    # Reload indicators for clean schema serialization
    res = await db.execute(
        select(Report)
        .options(selectinload(Report.indicators))
        .where(Report.id == report.id)
    )
    refreshed_report = res.scalars().first()

    return ReportOut(
        id=refreshed_report.id,
        reporter_id=refreshed_report.reporter_id,
        title=refreshed_report.title,
        description=refreshed_report.description,
        scam_type=refreshed_report.scam_type,
        urgency_level=refreshed_report.urgency_level,
        financial_loss=float(refreshed_report.financial_loss),
        currency=refreshed_report.currency,
        incident_date=refreshed_report.incident_date,
        status=refreshed_report.status,
        composite_risk_score=refreshed_report.composite_risk_score,
        confidence_score=refreshed_report.confidence_score,
        is_anonymous=refreshed_report.is_anonymous,
        evidence_url=refreshed_report.evidence_url,
        indicators=[
            IndicatorOut(
                id=ind.id,
                indicator_type=ind.indicator_type,
                masked_value=ind.masked_value,
                threat_score=ind.threat_score,
                occurrences_count=ind.occurrences_count,
            )
            for ind in refreshed_report.indicators
        ],
        created_at=refreshed_report.created_at,
        updated_at=refreshed_report.updated_at,
    )


async def list_reports(
    db: AsyncSession,
    scam_type: Optional[str] = None,
    status: Optional[str] = None,
    page: int = 1,
    size: int = 20,
) -> Tuple[List[ReportOut], int]:
    """List paginated scam reports with optional category and status filters."""
    query = select(Report).options(selectinload(Report.indicators))

    if scam_type:
        query = query.where(Report.scam_type == scam_type.lower())
    if status:
        query = query.where(Report.status == status.lower())

    count_query = select(func.count(Report.id))
    if scam_type:
        count_query = count_query.where(Report.scam_type == scam_type.lower())
    if status:
        count_query = count_query.where(Report.status == status.lower())

    total_count = (await db.execute(count_query)).scalar() or 0

    query = query.order_by(Report.created_at.desc()).offset((page - 1) * size).limit(size)
    result = await db.execute(query)
    reports = result.scalars().all()

    items = [
        ReportOut(
            id=r.id,
            reporter_id=r.reporter_id,
            title=r.title,
            description=r.description,
            scam_type=r.scam_type,
            urgency_level=r.urgency_level,
            financial_loss=float(r.financial_loss),
            currency=r.currency,
            incident_date=r.incident_date,
            status=r.status,
            composite_risk_score=r.composite_risk_score,
            confidence_score=r.confidence_score,
            is_anonymous=r.is_anonymous,
            evidence_url=r.evidence_url,
            indicators=[
                IndicatorOut(
                    id=ind.id,
                    indicator_type=ind.indicator_type,
                    masked_value=ind.masked_value,
                    threat_score=ind.threat_score,
                    occurrences_count=ind.occurrences_count,
                )
                for ind in r.indicators
            ],
            created_at=r.created_at,
            updated_at=r.updated_at,
        )
        for r in reports
    ]

    return items, total_count


async def get_report_by_id(db: AsyncSession, report_id: str) -> ReportOut:
    """Retrieve full details of a single report with extracted indicators."""
    result = await db.execute(
        select(Report)
        .options(selectinload(Report.indicators))
        .where(Report.id == report_id)
    )
    r = result.scalars().first()
    if not r:
        raise EntityNotFoundException("Report", report_id)

    return ReportOut(
        id=r.id,
        reporter_id=r.reporter_id,
        title=r.title,
        description=r.description,
        scam_type=r.scam_type,
        urgency_level=r.urgency_level,
        financial_loss=float(r.financial_loss),
        currency=r.currency,
        incident_date=r.incident_date,
        status=r.status,
        composite_risk_score=r.composite_risk_score,
        confidence_score=r.confidence_score,
        is_anonymous=r.is_anonymous,
        evidence_url=r.evidence_url,
        indicators=[
            IndicatorOut(
                id=ind.id,
                indicator_type=ind.indicator_type,
                masked_value=ind.masked_value,
                threat_score=ind.threat_score,
                occurrences_count=ind.occurrences_count,
            )
            for ind in r.indicators
        ],
        created_at=r.created_at,
        updated_at=r.updated_at,
    )


async def update_report(
    db: AsyncSession,
    report_id: str,
    user: User,
    payload: ReportUpdate,
) -> ReportOut:
    """Update fields on an existing report (permitted for reporter, moderator, or admin)."""
    result = await db.execute(
        select(Report)
        .options(selectinload(Report.indicators))
        .where(Report.id == report_id)
    )
    report = result.scalars().first()
    if not report:
        raise EntityNotFoundException("Report", report_id)

    # Check permission: must be owner or moderator/admin
    if report.reporter_id != user.id and user.role not in ("moderator", "admin"):
        raise PermissionDeniedException("You do not have permission to modify this report.")

    if payload.title is not None:
        report.title = payload.title.strip()
    if payload.description is not None:
        report.description = payload.description.strip()
    if payload.scam_type is not None:
        report.scam_type = payload.scam_type.strip().lower()
    if payload.urgency_level is not None:
        report.urgency_level = payload.urgency_level.strip().lower()
    if payload.financial_loss is not None:
        report.financial_loss = payload.financial_loss
    if payload.status is not None:
        # Only moderators and admins can directly alter report status
        if user.role in ("moderator", "admin"):
            report.status = payload.status.lower()

    await db.commit()
    await db.refresh(report)
    return await get_report_by_id(db, report.id)


async def add_report_feedback(
    db: AsyncSession,
    report_id: str,
    user: User,
    payload: FeedbackCreate,
) -> FeedbackOut:
    """Record community validation feedback or false positive flag."""
    report_check = await db.execute(select(Report.id).where(Report.id == report_id))
    if not report_check.scalars().first():
        raise EntityNotFoundException("Report", report_id)

    feedback = UserFeedback(
        report_id=report_id,
        user_id=user.id,
        feedback_type=payload.feedback_type.lower(),
        rating=payload.rating,
        comment=payload.comment.strip() if payload.comment else None,
    )
    db.add(feedback)

    # Award community karma to voter
    user.reputation_score += 1

    await db.commit()
    await db.refresh(feedback)

    return FeedbackOut(
        id=feedback.id,
        report_id=feedback.report_id,
        user_id=feedback.user_id,
        feedback_type=feedback.feedback_type,
        rating=feedback.rating,
        comment=feedback.comment,
        created_at=feedback.created_at,
    )
