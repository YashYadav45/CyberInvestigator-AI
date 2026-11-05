from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class EvidenceContext(BaseModel):
    id: str
    name: str
    type: str
    sha256: str
    summary: Optional[str] = None

class InvestigationContext(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    priority: str = "Medium"
    status: str = "Open"
    evidence_list: List[EvidenceContext] = []
    findings: List[Dict[str, Any]] = []

class AssistantChatRequest(BaseModel):
    investigation_id: Optional[str] = None
    investigation_context: Optional[InvestigationContext] = None
    message: str
    history: List[Dict[str, str]] = []

class AssistantChatResponse(BaseModel):
    reply: str
    cited_evidence_ids: List[str] = []
    suggested_actions: List[str] = []
    confidence: str = "HIGH"
