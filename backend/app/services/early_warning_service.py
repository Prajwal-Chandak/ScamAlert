"""Intelligent Early Warning & Campaign Surge Detection Engine (Stage 7).

Analyzes temporal report velocity, unique reporter counts, recurring indicators,
and historical baselines to surface emerging scam waves for moderator verification.
Never auto-publishes unverified high-severity warnings to the public.
"""

from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.models.alert import Alert
from app.models.campaign import Campaign
from app.models.report import Indicator, Report
from app.services.ml.classifier import CATEGORY_ACTIONS
from app.services.realtime_bus import publish_event

SEVERITY_MAP = {
    "info": "informational",
    "informational": "informational",
    "advisory": "advisory",
    "warning": "elevated_risk",
    "elevated_risk": "elevated_risk",
    "high_risk": "high_risk",
    "critical": "critical_verified_threat",
    "critical_verified_threat": "critical_verified_threat",
}


async def detect_emerging_surges(
    db: AsyncSession,
    window_hours: Optional[int] = None,
    min_reports: Optional[int] = None,
    min_unique_reporters: Optional[int] = None,
) -> Dict[str, Any]:
    """Scan recent reports and recurring indicators against historical baselines for surge detection."""
    win_h = window_hours or settings.SURGE_WINDOW_HOURS
    min_rep = min_reports or settings.SURGE_MIN_REPORTS
    min_uniq = min_unique_reporters or settings.SURGE_MIN_UNIQUE_REPORTERS

    now = datetime.now(timezone.utc)
    window_start = now - timedelta(hours=win_h)
    baseline_start = window_start - timedelta(days=7)

    # Query recent reports in window
    recent_q = await db.execute(
        select(Report).where(Report.created_at >= window_start)
    )
    recent_reports = recent_q.scalars().all()

    # Query baseline counts per scam_type over prior 7 days
    base_q = await db.execute(
        select(Report.scam_type, func.count(Report.id))
        .where(and_(Report.created_at >= baseline_start, Report.created_at < window_start))
        .group_by(Report.scam_type)
    )
    baseline_counts = {row[0]: int(row[1]) for row in base_q.all()}

    by_category: Dict[str, List[Report]] = defaultdict(list)
    for r in recent_reports:
        by_category[r.scam_type].append(r)

    category_surges: List[Dict[str, Any]] = []
    for cat, reps in by_category.items():
        total_cnt = len(reps)
        unique_users = len({r.reporter_id for r in reps if r.reporter_id}) or 1
        verified_cnt = sum(1 for r in reps if r.status == "verified")
        total_loss = sum(float(r.financial_loss or 0.0) for r in reps)

        # Normalize 7-day baseline to window_hours equivalent
        base_7d = baseline_counts.get(cat, 0)
        baseline_per_window = (base_7d / 168.0) * win_h if base_7d > 0 else 0.5
        velocity_ratio = round(total_cnt / max(0.5, baseline_per_window), 2)

        is_surge = total_cnt >= min_rep and unique_users >= min_uniq
        classification = "VERIFIED_CAMPAIGN_SURGE" if verified_cnt >= 2 else (
            "EMERGING_UNVERIFIED_PATTERN" if is_surge else "MONITORING_BASELINE"
        )

        if is_surge or velocity_ratio >= 2.0:
            category_surges.append({
                "category": cat,
                "report_count": total_cnt,
                "unique_reporters": unique_users,
                "verified_count": verified_cnt,
                "financial_loss": round(total_loss, 2),
                "baseline_expected": round(baseline_per_window, 2),
                "velocity_ratio": velocity_ratio,
                "classification": classification,
                "requires_moderation": verified_cnt < 2,
            })

    category_surges.sort(key=lambda x: (x["velocity_ratio"], x["report_count"]), reverse=True)

    # Recurring indicator surge check inside recent window
    recent_ids = [r.id for r in recent_reports]
    recurring_indicators: List[Dict[str, Any]] = []
    if recent_ids:
        ind_q = await db.execute(
            select(Indicator.indicator_type, Indicator.normalized_value, func.count(Indicator.id))
            .where(Indicator.report_id.in_(recent_ids))
            .group_by(Indicator.indicator_type, Indicator.normalized_value)
            .having(func.count(Indicator.id) >= 2)
            .order_by(func.count(Indicator.id).desc())
            .limit(10)
        )
        for ind_type, norm_val, cnt in ind_q.all():
            recurring_indicators.append({
                "indicator_type": ind_type,
                "value": norm_val,
                "occurrences_in_window": int(cnt),
            })

    # Active campaigns velocity summary
    camp_q = await db.execute(
        select(Campaign).where(Campaign.status == "active").order_by(Campaign.total_reports_count.desc()).limit(5)
    )
    active_campaigns = [
        {
            "id": c.id,
            "title": c.title,
            "category": c.primary_category,
            "severity": c.severity,
            "total_reports_count": c.total_reports_count,
            "total_financial_loss": float(c.total_financial_loss or 0.0),
        }
        for c in camp_q.scalars().all()
    ]

    return {
        "analyzed_at": now.isoformat(),
        "window_hours": win_h,
        "thresholds": {
            "min_reports": min_rep,
            "min_unique_reporters": min_uniq,
            "cooldown_minutes": settings.ALERT_COOLDOWN_MINUTES,
        },
        "total_reports_in_window": len(recent_reports),
        "category_surges": category_surges,
        "recurring_indicators": recurring_indicators,
        "active_campaigns": active_campaigns,
    }


async def propose_candidate_alert_from_surge(
    db: AsyncSession,
    category: str,
    report_count: int,
    unique_reporters: int,
    velocity_ratio: float,
    recurring_iocs: Optional[List[Dict[str, Any]]] = None,
) -> Optional[Alert]:
    """Create a pending_verification candidate alert with cooldown/duplicate suppression.
    
    Never auto-publishes high-severity alerts without moderator approval.
    """
    now = datetime.now(timezone.utc)
    cooldown_cutoff = now - timedelta(minutes=settings.ALERT_COOLDOWN_MINUTES)

    # Duplicate suppression: check if active/pending alert exists for category within cooldown
    existing_q = await db.execute(
        select(Alert).where(
            Alert.category == category.lower(),
            Alert.created_at >= cooldown_cutoff,
            Alert.lifecycle_status.in_(["draft", "pending_verification", "approved", "published"]),
        )
    )
    if existing_q.scalars().first() is not None:
        return None

    cat_label = category.replace("_", " ").title()
    actions = CATEGORY_ACTIONS.get(category.lower(), CATEGORY_ACTIONS["other"])
    candidate = Alert(
        title=f"Emerging Surge Detected: {cat_label} Activity ({report_count} reports)",
        alert_level="warning",
        severity="elevated_risk",
        lifecycle_status="pending_verification",
        category=category.lower(),
        target_region="ALL",
        message=(
            f"Automated early warning telemetry detected {report_count} reports from "
            f"{unique_reporters} unique contributors ({velocity_ratio}x baseline) in the {cat_label} category. "
            "Pending analyst verification prior to public broadcast."
        ),
        evidence_summary=(
            f"Surge telemetry: {report_count} incidents, {unique_reporters} unique reporters, "
            f"velocity ratio {velocity_ratio}x."
        ),
        recommended_actions=actions,
        source_info="Early Warning Surge Engine (Pending Moderator Approval)",
        indicators_preview=recurring_iocs or [],
        is_active=False,  # Strictly NOT live until moderator approves/publishes
        expires_at=now + timedelta(hours=72),
        created_at=now,
    )
    db.add(candidate)
    await db.commit()
    await db.refresh(candidate)

    await publish_event("surge_candidate_created", {
        "alert_id": candidate.id,
        "category": candidate.category,
        "title": candidate.title,
        "lifecycle_status": candidate.lifecycle_status,
    })

    return candidate
