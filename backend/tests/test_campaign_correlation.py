"""Tests for campaign correlation engine, Cytoscape graph data, and moderator association triage."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.campaign import Campaign, CampaignReport
from app.models.report import Indicator, ModerationLog, Report
from app.services.campaign_service import (
    correlate_incident_report,
    ensure_seed_campaigns,
    get_campaign_graph_data,
)


@pytest.mark.asyncio
async def test_campaign_correlation_shared_indicator(db_session: AsyncSession):
    """Verify newly lodged incident report correlates to campaign sharing identical IOC."""
    await ensure_seed_campaigns(db_session)

    # Create a report with an indicator matching the seed campaign
    report = Report(
        title="Received APK link for electricity bill",
        description="Message from +919876543210 claiming power cut at 9:30pm with apk download link",
        scam_type="electricity_bill",
        urgency_level="critical",
        financial_loss=12000.0,
        status="submitted",
    )
    db_session.add(report)
    await db_session.commit()
    await db_session.refresh(report)

    # Add shared indicator matching seed campaign IOC (+91 98765 43210)
    ioc = Indicator(
        report_id=report.id,
        indicator_type="phone",
        raw_value="+91 98765 43210",
        normalized_value="+91 98765 43210",
        masked_value="+91 98765 ***10",
        threat_score=95.0,
    )
    db_session.add(ioc)
    await db_session.commit()

    matches = await correlate_incident_report(db_session, report)
    assert len(matches) >= 1
    top = matches[0]
    assert top["campaign_id"] == "camp_bijlivani_2026"
    assert top["confidence"] >= 0.70
    assert "+91 98765 43210" in top["shared_indicators"]


@pytest.mark.asyncio
async def test_get_campaign_graph_endpoint(client: AsyncClient, db_session: AsyncSession):
    """Verify GET /api/v1/campaigns/{id}/graph returns valid Cytoscape nodes and edges."""
    await ensure_seed_campaigns(db_session)

    response = await client.get("/api/v1/campaigns/camp_bijlivani_2026/graph")
    assert response.status_code == 200
    data = response.json()

    assert "nodes" in data
    assert "edges" in data
    assert data["campaign_id"] == "camp_bijlivani_2026"

    # Must contain root campaign node
    node_ids = [n["data"]["id"] for n in data["nodes"]]
    assert "camp_bijlivani_2026" in node_ids
    assert len(data["nodes"]) >= 3


@pytest.mark.asyncio
async def test_proposed_associations_and_moderator_approval(
    client: AsyncClient,
    moderator_headers: dict,
    db_session: AsyncSession,
):
    """Verify moderator can review proposed associations and approve or reject them."""
    await ensure_seed_campaigns(db_session)

    # Create dummy report
    report = Report(
        title="Part-time task review scam deposit loss",
        description="Telegram task scam requested deposit of 5000 rs",
        scam_type="job_scam",
        financial_loss=5000.0,
        status="submitted",
    )
    db_session.add(report)
    await db_session.commit()
    await db_session.refresh(report)

    # Create proposed association
    camp_id = "camp_telegram_job_tasks"
    assoc = CampaignReport(
        campaign_id=camp_id,
        report_id=report.id,
        association_type="proposed:confidence_0.78",
        confidence_score=0.78,
    )
    db_session.add(assoc)
    await db_session.commit()

    # 1. Fetch proposed associations list
    res_list = await client.get("/api/v1/campaigns/associations/proposed", headers=moderator_headers)
    assert res_list.status_code == 200
    proposed_items = res_list.json()
    assert any(p["report_id"] == report.id for p in proposed_items)

    # 2. Approve association
    res_app = await client.post(
        f"/api/v1/campaigns/{camp_id}/reports/{report.id}/approve",
        json={"notes": "Confirmed by CERT analyst via shared telegram handle."},
        headers=moderator_headers,
    )
    assert res_app.status_code == 200
    assert res_app.json()["status"] == "approved"

    # Verify updated in DB
    await db_session.refresh(assoc)
    assert "approved" in assoc.association_type
