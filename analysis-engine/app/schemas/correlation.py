from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class IndicatorItem(BaseModel):
    evidence_id: str
    evidence_name: str
    indicator_type: str  # ip, domain, email, hash, username
    indicator_value: str
    context: Optional[str] = None
    timestamp: Optional[str] = None

class CorrelationRequest(BaseModel):
    investigation_id: Optional[str] = None
    indicators: List[IndicatorItem] = []

class CorrelationMatch(BaseModel):
    indicator_type: str
    indicator_value: str
    matched_evidence_ids: List[str]
    matched_evidence_names: List[str]
    occurrences_count: int
    severity: str = "MEDIUM"
    explanation: str

class GraphNode(BaseModel):
    id: str
    label: str
    type: str  # evidence, ip, domain, hash, user
    evidence_id: Optional[str] = None

class GraphLink(BaseModel):
    source: str
    target: str
    relationship: str

class CorrelationResult(BaseModel):
    total_indicators: int
    correlations_found: int
    matches: List[CorrelationMatch]
    nodes: List[GraphNode]
    links: List[GraphLink]
    disclaimer: str = "CORRELATION DOES NOT PROVE CAUSATION: Shared IP addresses, domains, or infrastructure represent leads and hypotheses, not definitive proof of compromise, identity, or common authorship."
    summary: str
