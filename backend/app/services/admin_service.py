"""Administrative control, operational overview, analytics aggregation, and moderation review."""

from datetime import datetime, timezone
from typing import List, Optional, Tuple
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.core.exceptions import EntityNotFoundException, ScamAlertException
from app.models.alert import Alert
from app.models.campaign import Campaign, CampaignReport
from app.models.report import Indicator, ModerationLog, Report
from app.models.user import User
from app.schemas.admin import (
    AdminAnalyticsOut,
    AdminModerateRequest,
    AdminOverviewOut,
    ModerationLogOut,
)
from app.schemas.report import IndicatorOut, ReportOut


async def get_admin_overview(db: AsyncSession) -> AdminOverviewOut:
    """Compute high-level operational metrics across the platform."""
    users_count = (await db.execute(select(func.count(User.id)))).scalar() or 0
    reports_count = (await db.execute(select(func.count(Report.id)))).scalar() or 0
    verified_count = (
        await db.execute(
            select(func.count(Report.id)).where(Report.status == "verified")
        )
    ).scalar() or 0
    campaigns_count = (
        await db.execute(
            select(func.count(Campaign.id)).where(Campaign.status == "active")
        )
    ).scalar() or 0
    total_loss = (
        await db.execute(select(func.sum(Report.financial_loss)))
    ).scalar() or 0.0
    unreviewed_count = (
        await db.execute(
            select(func.count(Report.id)).where(Report.status.in_(["submitted", "under_review"]))
        )
    ).scalar() or 0

    return AdminOverviewOut(
        total_users=users_count,
        total_reports=reports_count,
        total_verified_scams=verified_count,
        active_campaigns=campaigns_count,
        total_financial_loss_reported=float(total_loss),
        unreviewed_reports_count=unreviewed_count,
    )


async def get_admin_analytics(db: AsyncSession) -> AdminAnalyticsOut:
    """Aggregate detailed category and status distributions for admin analytics."""
    # Scam type distribution
    type_query = await db.execute(
        select(Report.scam_type, func.count(Report.id)).group_by(Report.scam_type)
    )
    by_type = {row[0]: row[1] for row in type_query.all()}

    # Status distribution
    status_query = await db.execute(
        select(Report.status, func.count(Report.id)).group_by(Report.status)
    )
    by_status = {row[0]: row[1] for row in status_query.all()}

    indicators_count = (await db.execute(select(func.count(Indicator.id)))).scalar() or 0
    active_alerts = (
        await db.execute(
            select(func.count(Alert.id)).where(Alert.is_active.is_(True))
        )
    ).scalar() or 0

    # Load real trained ML metadata
    from app.services.ml.classifier import get_classifier
    clf = get_classifier()
    ml_metrics = clf.metadata if clf else None

    return AdminAnalyticsOut(
        reports_by_scam_type=by_type,
        reports_by_status=by_status,
        top_threat_indicators_count=indicators_count,
        active_alerts_count=active_alerts,
        monthly_loss_aggregation=[],
        ml_metrics=ml_metrics,
    )


async def list_admin_reports(
    db: AsyncSession,
    status: Optional[str] = None,
    page: int = 1,
    size: int = 20,
) -> Tuple[List[ReportOut], int]:
    """Retrieve unmasked reports for administrative review queue."""
    query = select(Report).options(selectinload(Report.indicators))
    count_query = select(func.count(Report.id))

    if status:
        query = query.where(Report.status == status.lower())
        count_query = count_query.where(Report.status == status.lower())

    total = (await db.execute(count_query)).scalar() or 0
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

    return items, total


async def moderate_report(
    db: AsyncSession,
    report_id: str,
    moderator: User,
    payload: AdminModerateRequest,
) -> ModerationLogOut:
    """Execute moderation action on an incident report, update status, and write immutable audit log."""
    allowed_statuses = ["submitted", "under_review", "verified", "rejected", "resolved"]
    target_status = payload.status.lower()
    if target_status not in allowed_statuses:
        raise ScamAlertException(
            f"Invalid status '{payload.status}'. Allowed values: {', '.join(allowed_statuses)}"
        )

    result = await db.execute(select(Report).where(Report.id == report_id))
    report = result.scalars().first()
    if not report:
        raise EntityNotFoundException("Report", report_id)

    previous_status = report.status
    report.status = target_status

    # Associate with campaign if provided
    if payload.campaign_id:
        camp_check = await db.execute(select(Campaign.id).where(Campaign.id == payload.campaign_id))
        if not camp_check.scalars().first():
            raise EntityNotFoundException("Campaign", payload.campaign_id)

        # Check existing association
        existing_assoc = await db.execute(
            select(CampaignReport).where(
                CampaignReport.campaign_id == payload.campaign_id,
                CampaignReport.report_id == report.id,
            )
        )
        if not existing_assoc.scalars().first():
            assoc = CampaignReport(
                campaign_id=payload.campaign_id,
                report_id=report.id,
                association_type="manual_moderator",
                confidence_score=1.0,
            )
            db.add(assoc)

    # Record immutable audit log
    log = ModerationLog(
        report_id=report.id,
        campaign_id=payload.campaign_id,
        moderator_id=moderator.id,
        action="status_change",
        previous_status=previous_status,
        new_status=target_status,
        notes=payload.notes.strip(),
    )
    db.add(log)

    # If verified, reward original reporter
    if target_status == "verified" and report.reporter_id:
        rep_user = (await db.execute(select(User).where(User.id == report.reporter_id))).scalars().first()
        if rep_user:
            rep_user.reputation_score += 15

    await db.commit()
    await db.refresh(log)

    return ModerationLogOut(
        id=log.id,
        report_id=log.report_id,
        campaign_id=log.campaign_id,
        moderator_id=log.moderator_id,
        action=log.action,
        previous_status=log.previous_status,
        new_status=log.new_status,
        notes=log.notes,
        created_at=log.created_at,
    )
