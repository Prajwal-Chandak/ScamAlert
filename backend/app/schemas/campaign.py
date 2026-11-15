"""Schemas for coordinated scam campaigns and syndicate intelligence."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict


class CampaignOut(BaseModel):
    """Campaign overview summary."""

    id: str
    title: str
    description: str
    primary_category: str
    severity: str
    total_reports_count: int
    total_financial_loss: float
    status: str
    indicators_summary: List[Dict[str, Any]] = []
    first_detected_at: datetime
    last_active_at: datetime
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CampaignDetailOut(CampaignOut):
    """Detailed campaign response with linked report identifiers."""

    linked_report_ids: List[str] = []


class GraphNodeData(BaseModel):
    id: str
    label: str
    type: str  # 'campaign', 'domain', 'phone', 'apk', 'upi', 'mule_account', 'victim_cluster'
    riskScore: float = 85.0
    occurrences: Optional[int] = 1
    amount: Optional[str] = None
    status: Optional[str] = None


class GraphNode(BaseModel):
    data: GraphNodeData


class GraphEdgeData(BaseModel):
    id: str
    source: str
    target: str
    label: str
    weight: int = 2


class GraphEdge(BaseModel):
    data: GraphEdgeData


class CampaignGraphResponse(BaseModel):
    """Cytoscape.js compatible graph format with real database nodes and edges."""

    campaign_id: str
    title: str
    nodes: List[GraphNode]
    edges: List[GraphEdge]


class AssociationModerationRequest(BaseModel):
    """Moderator request to approve or reject a proposed campaign correlation."""

    notes: Optional[str] = "Moderator reviewed and updated correlation status."
