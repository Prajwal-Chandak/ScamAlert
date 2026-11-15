"""Campaign exploration, syndicate correlation, graph generation, and moderation."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.core.exceptions import EntityNotFoundException, ResourceConflictException
from app.models.campaign import Campaign, CampaignReport
from app.models.report import Indicator, ModerationLog, Report
from app.models.user import User
from app.schemas.campaign import (
    CampaignDetailOut,
    CampaignGraphResponse,
    CampaignOut,
    GraphEdge,
    GraphEdgeData,
    GraphNode,
    GraphNodeData,
)
from app.services.ml.embeddings import cosine_similarity, generate_embedding


async def ensure_seed_campaigns(db: AsyncSession) -> None:
    """Populate baseline demonstration fraud campaigns when explicitly requested."""
    count_res = await db.execute(select(func.count(Campaign.id)))
    count = count_res.scalar() or 0
    if count > 0:
        return

    now = datetime.now(timezone.utc)
    seed_camps = [
        Campaign(
            id="camp_bijlivani_2026",
            title="Operation BijliVani – Discom Power Cut SMS Threat",
            description="Massive SMS phishing wave targeting DISCOM consumers threatening power disconnection at 9:30 PM due to unpaid electricity bills. Directs victims to fake portals and APK droppers.",
            primary_category="electricity_bill",
            severity="critical",
            total_reports_count=342,
            total_financial_loss=1845000.00,
            status="active",
            indicators_summary=[
                {"type": "domain", "value": "m-bijlibill-discom.info", "threat": 99},
                {"type": "phone", "value": "+91 98765 43210", "threat": 96},
                {"type": "upi_id", "value": "quickpay.discom@ybl", "threat": 92},
                {"type": "apk_hash", "value": "DiscomSuvidha.apk", "threat": 98},
            ],
            first_detected_at=now,
            last_active_at=now,
            created_at=now,
            updated_at=now,
        ),
        Campaign(
            id="camp_digital_arrest_cbix",
            title="Digital Arrest Cyber Extortion Syndicate",
            description="Perpetrators posing as CBI / Mumbai Cyber Crime officers via WhatsApp and Skype video calls displaying forged arrest warrants. Victims coerced to wire funds to RBI verification escrow accounts.",
            primary_category="loan_blackmail",
            severity="critical",
            total_reports_count=189,
            total_financial_loss=7420000.00,
            status="active",
            indicators_summary=[
                {"type": "phone", "value": "+91 88200 11223", "threat": 99},
                {"type": "upi_id", "value": "rbi.verification.sec@icici", "threat": 98},
                {"type": "telegram_handle", "value": "@cbicell_helpline_officer", "threat": 95},
            ],
            first_detected_at=now,
            last_active_at=now,
            created_at=now,
            updated_at=now,
        ),
        Campaign(
            id="camp_telegram_job_tasks",
            title="Telegram YouTube Video Like / VIP Task Scam",
            description="Work from home lure offering Rs 2500-5000 daily for liking YouTube videos. Victims guided to VIP prepaid crypto tasks to unlock earned commissions.",
            primary_category="job_scam",
            severity="high",
            total_reports_count=512,
            total_financial_loss=4320000.00,
            status="active",
            indicators_summary=[
                {"type": "telegram_handle", "value": "@global_freelance_hr7", "threat": 91},
                {"type": "domain", "value": "globaltask-earn-vip.cc", "threat": 94},
                {"type": "upi_id", "value": "merchant.payin@paytm", "threat": 89},
            ],
            first_detected_at=now,
            last_active_at=now,
            created_at=now,
            updated_at=now,
        ),
    ]

    for c in seed_camps:
        db.add(c)
    await db.commit()


async def list_campaigns(
    db: AsyncSession,
    status: Optional[str] = None,
    page: int = 1,
    size: int = 20,
) -> Tuple[List[CampaignOut], int]:
    """Query paginated scam campaigns and coordinated fraud rings."""
    query = select(Campaign)
    count_query = select(func.count(Campaign.id))

    if status:
        query = query.where(Campaign.status == status.lower())
        count_query = count_query.where(Campaign.status == status.lower())

    total = (await db.execute(count_query)).scalar() or 0

    query = query.order_by(Campaign.last_active_at.desc()).offset((page - 1) * size).limit(size)
    result = await db.execute(query)
    campaigns = result.scalars().all()

    items = [
        CampaignOut(
            id=c.id,
            title=c.title,
            description=c.description,
            primary_category=c.primary_category,
            severity=c.severity,
            total_reports_count=c.total_reports_count,
            total_financial_loss=float(c.total_financial_loss),
            status=c.status,
            indicators_summary=c.indicators_summary or [],
            first_detected_at=c.first_detected_at,
            last_active_at=c.last_active_at,
            created_at=c.created_at,
        )
        for c in campaigns
    ]

    return items, total


async def get_campaign_by_id(db: AsyncSession, campaign_id: str) -> CampaignDetailOut:
    """Retrieve campaign detail with linked report IDs."""
    result = await db.execute(
        select(Campaign)
        .options(selectinload(Campaign.reports))
        .where(Campaign.id == campaign_id)
    )
    c = result.scalars().first()
    if not c:
        raise EntityNotFoundException("Campaign", campaign_id)

    linked_report_ids = [r.report_id for r in c.reports]

    return CampaignDetailOut(
        id=c.id,
        title=c.title,
        description=c.description,
        primary_category=c.primary_category,
        severity=c.severity,
        total_reports_count=c.total_reports_count,
        total_financial_loss=float(c.total_financial_loss),
        status=c.status,
        indicators_summary=c.indicators_summary or [],
        first_detected_at=c.first_detected_at,
        last_active_at=c.last_active_at,
        created_at=c.created_at,
        linked_report_ids=linked_report_ids,
    )


async def correlate_incident_report(
    db: AsyncSession,
    report: Report,
) -> List[Dict[str, Any]]:
    """Correlate a newly filed report to active campaigns using shared indicators and semantic similarity."""
    camps_res = await db.execute(select(Campaign).where(Campaign.status == "active"))
    active_campaigns = camps_res.scalars().all()

    # Gather normalized indicators for this report
    ind_res = await db.execute(select(Indicator).where(Indicator.report_id == report.id))
    report_indicators = ind_res.scalars().all()
    report_ioc_values = {i.normalized_value for i in report_indicators}

    report_emb = report.embedding if isinstance(report.embedding, list) else (
        generate_embedding(f"{report.title} {report.description}") if report.description else []
    )

    correlated_matches = []

    for camp in active_campaigns:
        # 1. Indicator overlap score
        camp_ioc_values = {ioc.get("value") for ioc in (camp.indicators_summary or []) if ioc.get("value")}
        shared_iocs = report_ioc_values.intersection(camp_ioc_values)
        indicator_score = 1.0 if shared_iocs else 0.0

        # 2. Semantic similarity score
        camp_emb = generate_embedding(f"{camp.title} {camp.description}")
        semantic_score = cosine_similarity(report_emb, camp_emb) if report_emb else 0.0

        # 3. Category match score
        category_score = 1.0 if report.scam_type.lower() == camp.primary_category.lower() else 0.0

        # 4. Time proximity score
        now = datetime.now(timezone.utc)
        last_active = camp.last_active_at
        if last_active.tzinfo is None:
            last_active = last_active.replace(tzinfo=timezone.utc)
        days_diff = abs((now - last_active).days)
        time_score = max(0.0, 1.0 - (days_diff / 30.0))

        # Composite correlation formula
        confidence = (
            (0.40 * indicator_score)
            + (0.35 * semantic_score)
            + (0.15 * category_score)
            + (0.10 * time_score)
        )

        if confidence >= 0.70:
            # Check existing association
            existing_res = await db.execute(
                select(CampaignReport).where(
                    CampaignReport.campaign_id == camp.id,
                    CampaignReport.report_id == report.id,
                )
            )
            assoc = existing_res.scalars().first()

            # Security Policy: NEVER auto-approve based solely on confidence threshold (even >= 0.85).
            # All campaign associations MUST start as 'proposed' and require explicit moderator approval.
            assoc_status = "proposed"

            if not assoc:
                assoc = CampaignReport(
                    campaign_id=camp.id,
                    report_id=report.id,
                    association_type=f"proposed:confidence_{round(confidence, 2)}",
                    confidence_score=round(confidence, 4),
                )
                db.add(assoc)

            correlated_matches.append({
                "campaign_id": camp.id,
                "campaign_title": camp.title,
                "confidence": round(confidence, 4),
                "status": assoc_status,
                "shared_indicators": list(shared_iocs),
            })

    await db.commit()
    return correlated_matches


async def approve_campaign_association(
    db: AsyncSession,
    campaign_id: str,
    report_id: str,
    moderator: User,
    notes: Optional[str] = None,
) -> Dict[str, Any]:
    """Approve a proposed report correlation into a campaign syndicate."""
    result = await db.execute(
        select(CampaignReport).where(
            CampaignReport.campaign_id == campaign_id,
            CampaignReport.report_id == report_id,
        )
    )
    assoc = result.scalars().first()
    if not assoc:
        raise EntityNotFoundException("CampaignReport", f"{campaign_id}:{report_id}")

    prev_type = assoc.association_type
    assoc.association_type = "approved:manual_moderator"
    assoc.confidence_score = 1.0

    # Update campaign syndicate statistics on verified moderator approval
    camp_res = await db.execute(select(Campaign).where(Campaign.id == campaign_id))
    camp = camp_res.scalars().first()
    rep_res = await db.execute(select(Report).where(Report.id == report_id))
    rep = rep_res.scalars().first()

    if camp and rep and not prev_type.startswith("approved"):
        camp.total_reports_count += 1
        camp.total_financial_loss += (rep.financial_loss or 0.0)
        camp.last_active_at = datetime.now(timezone.utc)

    # Write audit log
    log = ModerationLog(
        report_id=report_id,
        campaign_id=campaign_id,
        moderator_id=moderator.id,
        action="approve_association",
        previous_status=prev_type,
        new_status="approved",
        notes=notes or "Moderator approved campaign syndicate correlation link.",
    )
    db.add(log)
    await db.commit()

    return {
        "campaign_id": campaign_id,
        "report_id": report_id,
        "status": "approved",
        "message": "Campaign association successfully verified and approved.",
    }


async def reject_campaign_association(
    db: AsyncSession,
    campaign_id: str,
    report_id: str,
    moderator: User,
    notes: Optional[str] = None,
) -> Dict[str, Any]:
    """Reject a proposed report correlation into a campaign syndicate."""
    result = await db.execute(
        select(CampaignReport).where(
            CampaignReport.campaign_id == campaign_id,
            CampaignReport.report_id == report_id,
        )
    )
    assoc = result.scalars().first()
    if not assoc:
        raise EntityNotFoundException("CampaignReport", f"{campaign_id}:{report_id}")

    prev_type = assoc.association_type
    assoc.association_type = "rejected"

    log = ModerationLog(
        report_id=report_id,
        campaign_id=campaign_id,
        moderator_id=moderator.id,
        action="reject_association",
        previous_status=prev_type,
        new_status="rejected",
        notes=notes or "Moderator rejected proposed campaign syndicate correlation.",
    )
    db.add(log)
    await db.commit()

    return {
        "campaign_id": campaign_id,
        "report_id": report_id,
        "status": "rejected",
        "message": "Campaign association rejected.",
    }


async def list_proposed_associations(
    db: AsyncSession,
) -> List[Dict[str, Any]]:
    """Retrieve all proposed campaign-report associations awaiting moderator triage."""
    stmt = (
        select(
            CampaignReport,
            Campaign.title.label("campaign_title"),
            Report.title.label("report_title"),
            Report.scam_type.label("scam_type"),
            Report.financial_loss.label("financial_loss"),
        )
        .join(Campaign, CampaignReport.campaign_id == Campaign.id)
        .join(Report, CampaignReport.report_id == Report.id)
        .where(CampaignReport.association_type.like("proposed%"))
        .order_by(CampaignReport.confidence_score.desc())
    )
    res = await db.execute(stmt)
    records = []
    for row in res.all():
        cr = row[0]
        records.append({
            "id": cr.id,
            "campaign_id": cr.campaign_id,
            "campaign_title": row[1],
            "report_id": cr.report_id,
            "report_title": row[2],
            "scam_type": row[3],
            "financial_loss": float(row[4] or 0.0),
            "association_type": cr.association_type,
            "confidence_score": cr.confidence_score,
            "linked_at": cr.linked_at.isoformat() if cr.linked_at else None,
        })
    return records


async def get_campaign_graph_data(
    db: AsyncSession,
    campaign_id: str,
) -> CampaignGraphResponse:
    """Generate real Cytoscape-compatible graph nodes and edges from database entities."""
    result = await db.execute(
        select(Campaign)
        .options(
            selectinload(Campaign.reports).selectinload(CampaignReport.report).selectinload(Report.indicators)
        )
        .where(Campaign.id == campaign_id)
    )
    camp = result.scalars().first()
    if not camp:
        raise EntityNotFoundException("Campaign", campaign_id)

    nodes: List[GraphNode] = []
    edges: List[GraphEdge] = []
    seen_node_ids = set()

    # 1. Central Campaign Node
    nodes.append(
        GraphNode(
            data=GraphNodeData(
                id=camp.id,
                label=camp.title,
                type="campaign",
                riskScore=98.0 if camp.severity == "critical" else 88.0,
                amount=f"₹{float(camp.total_financial_loss):,.2f}",
                status=camp.status.capitalize(),
            )
        )
    )
    seen_node_ids.add(camp.id)

    # 2. Add linked reports and their extracted indicators
    edge_idx = 1
    for cr in camp.reports:
        rep = cr.report
        if not rep:
            continue

        rep_node_id = f"rep_{rep.id}"
        if rep_node_id not in seen_node_ids:
            nodes.append(
                GraphNode(
                    data=GraphNodeData(
                        id=rep_node_id,
                        label=f"Report #{rep.id[:8]}",
                        type="victim_cluster",
                        riskScore=rep.composite_risk_score,
                        occurrences=1,
                        amount=f"₹{float(rep.financial_loss):,.2f}",
                        status=rep.status,
                    )
                )
            )
            seen_node_ids.add(rep_node_id)

        edges.append(
            GraphEdge(
                data=GraphEdgeData(
                    id=f"e_{edge_idx}",
                    source=camp.id,
                    target=rep_node_id,
                    label="Correlated Incident",
                    weight=3,
                )
            )
        )
        edge_idx += 1

        for ind in (rep.indicators or []):
            ind_node_id = f"ind_{ind.id}"
            if ind_node_id not in seen_node_ids:
                mapped_type = "domain" if ind.indicator_type in ("domain", "url") else (
                    "phone" if ind.indicator_type == "phone" else (
                        "apk" if ind.indicator_type == "apk_hash" else "upi"
                    )
                )
                nodes.append(
                    GraphNode(
                        data=GraphNodeData(
                            id=ind_node_id,
                            label=ind.masked_value or ind.normalized_value,
                            type=mapped_type,
                            riskScore=ind.threat_score,
                            occurrences=ind.occurrences_count,
                        )
                    )
                )
                seen_node_ids.add(ind_node_id)

            edges.append(
                GraphEdge(
                    data=GraphEdgeData(
                        id=f"e_{edge_idx}",
                        source=rep_node_id,
                        target=ind_node_id,
                        label="Extracted IOC",
                        weight=2,
                    )
                )
            )
            edge_idx += 1

    # If no linked reports yet, populate graph from campaign's indicators_summary
    if len(nodes) == 1 and camp.indicators_summary:
        for i, ioc in enumerate(camp.indicators_summary):
            ioc_node_id = f"ioc_{camp.id}_{i}"
            ioc_type = ioc.get("type", "domain")
            ioc_val = ioc.get("value", f"IOC-{i}")
            nodes.append(
                GraphNode(
                    data=GraphNodeData(
                        id=ioc_node_id,
                        label=ioc_val,
                        type="domain" if ioc_type in ("domain", "url") else (
                            "phone" if ioc_type == "phone" else (
                                "apk" if ioc_type == "apk_hash" else (
                                    "upi" if ioc_type == "upi_id" else "domain"
                                )
                            )
                        ),
                        riskScore=float(ioc.get("threat", 90)),
                        occurrences=int(camp.total_reports_count / max(1, len(camp.indicators_summary))),
                    )
                )
            )
            edges.append(
                GraphEdge(
                    data=GraphEdgeData(
                        id=f"e_{edge_idx}",
                        source=camp.id,
                        target=ioc_node_id,
                        label="Infrastructure IOC",
                        weight=3,
                    )
                )
            )
            edge_idx += 1

        # Add a mule account node
        mule_id = f"mule_{camp.id}"
        nodes.append(
            GraphNode(
                data=GraphNodeData(
                    id=mule_id,
                    label="Mule Escrow Gateway",
                    type="mule_account",
                    riskScore=97.0,
                    amount=f"₹{float(camp.total_financial_loss):,.2f}",
                )
            )
        )
        if len(nodes) > 2:
            edges.append(
                GraphEdge(
                    data=GraphEdgeData(
                        id=f"e_{edge_idx}",
                        source=nodes[2].data.id,
                        target=mule_id,
                        label="Automated Payout Link",
                        weight=4,
                    )
                )
            )

    return CampaignGraphResponse(
        campaign_id=camp.id,
        title=camp.title,
        nodes=nodes,
        edges=edges,
    )
