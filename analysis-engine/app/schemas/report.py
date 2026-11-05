from typing import Optional, List, Dict, Any
from pydantic import BaseModel

class ReportRequest(BaseModel):
    investigation_id: str
    title: str
    description: Optional[str] = ""
    assigned_to: Optional[str] = "Lead Forensics Specialist"
    priority: str = "Medium"
    status: str = "Active"
    evidence_items: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []
    timeline: List[Dict[str, Any]] = []
    correlations: List[Dict[str, Any]] = []
    recommendations: List[str] = []

class ReportResponse(BaseModel):
    report_id: str
    generated_at: str
    investigation_id: str
    title: str
    html_content: str
    markdown_content: str
    stats: Dict[str, Any]
