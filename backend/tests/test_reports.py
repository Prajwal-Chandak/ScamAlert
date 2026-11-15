"""Report ingestion, duplicate detection, indicator harvesting, and community feedback tests."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_submit_report_with_indicator_extraction(client: AsyncClient, normal_user_headers: dict):
    """Test incident report creation and automatic harvesting of phone, UPI, and URL indicators."""
    payload = {
        "title": "Electricity Disconnection Threat SMS",
        "description": "Dear user, your electricity connection will be suspended tonight. Call officer at 9876543210 or pay Rs 500 to payment@okaxis or visit http://quick-power.in/pay",
        "scam_type": "electricity_bill",
        "urgency_level": "high",
        "financial_loss": 500.0,
        "currency": "INR",
        "incident_date": "2026-11-15",
        "is_anonymous": False,
    }

    res = await client.post("/api/v1/reports", json=payload, headers=normal_user_headers)
    assert res.status_code == 201
    data = res.json()

    assert data["title"] == payload["title"]
    assert data["scam_type"] == "electricity_bill"
    assert data["composite_risk_score"] > 60.0  # High urgency + indicators + financial loss
    assert data["status"] == "submitted"

    # Verify extracted indicators
    indicators = data["indicators"]
    types = [i["indicator_type"] for i in indicators]
    assert "phone" in types
    assert "upi_id" in types
    assert "url" in types

    # Verify PII masking on indicators
    for ind in indicators:
        if ind["indicator_type"] == "phone":
            assert "****" in ind["masked_value"]
        if ind["indicator_type"] == "upi_id":
            assert "@okaxis" in ind["masked_value"]
            assert "***" in ind["masked_value"]


@pytest.mark.asyncio
async def test_duplicate_report_detection(client: AsyncClient, normal_user_headers: dict):
    """Test that submitting the exact same report narrative triggers duplicate detection."""
    description_text = "Urgent: You won 25 Lakh in KBC lottery. Contact Rana Pratap at 9988776655 to claim your prize."
    payload = {
        "title": "KBC Lottery Prize Scam",
        "description": description_text,
        "scam_type": "lottery_gift",
        "urgency_level": "medium",
        "financial_loss": 0.0,
        "currency": "INR",
        "incident_date": "2026-11-15",
    }

    # First submission
    res1 = await client.post("/api/v1/reports", json=payload, headers=normal_user_headers)
    assert res1.status_code == 201

    # Second submission with identical narrative
    res2 = await client.post("/api/v1/reports", json=payload, headers=normal_user_headers)
    assert res2.status_code == 201
    rep2_data = res2.json()

    assert rep2_data["confidence_score"] == 0.92  # Flagged with higher duplicate confidence


@pytest.mark.asyncio
async def test_list_and_get_reports(client: AsyncClient, normal_user_headers: dict):
    """Test paginated retrieval and single report lookup."""
    # Ensure at least one report exists
    await client.post(
        "/api/v1/reports",
        json={
            "title": "Part-Time Task Job Scam",
            "description": "Offering Rs 3500 daily for liking YouTube videos. Deposit 1000 to scammer@okaxis.",
            "scam_type": "job_scam",
            "urgency_level": "medium",
            "financial_loss": 1000.0,
            "currency": "INR",
            "incident_date": "2026-11-15",
        },
        headers=normal_user_headers,
    )

    list_res = await client.get("/api/v1/reports?page=1&size=10")
    assert list_res.status_code == 200
    page_data = list_res.json()
    assert "items" in page_data
    assert "total" in page_data
    assert len(page_data["items"]) >= 1

    report_id = page_data["items"][0]["id"]
    get_res = await client.get(f"/api/v1/reports/{report_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == report_id


@pytest.mark.asyncio
async def test_community_feedback_submission(client: AsyncClient, normal_user_headers: dict):
    """Test submitting community verification vote / feedback."""
    list_res = await client.get("/api/v1/reports")
    report_id = list_res.json()["items"][0]["id"]

    feedback_payload = {
        "feedback_type": "confirm_scam",
        "rating": 5,
        "comment": "Confirmed. I received the exact same SMS yesterday.",
    }
    fb_res = await client.post(
        f"/api/v1/reports/{report_id}/feedback",
        json=feedback_payload,
        headers=normal_user_headers,
    )
    assert fb_res.status_code == 201
    fb_data = fb_res.json()
    assert fb_data["feedback_type"] == "confirm_scam"
    assert fb_data["report_id"] == report_id
