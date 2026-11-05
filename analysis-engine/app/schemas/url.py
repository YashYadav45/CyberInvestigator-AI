from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class UrlAnalysisRequest(BaseModel):
    url: str = Field(..., description="Target URL to inspect without visiting")
    investigation_id: Optional[str] = None
    evidence_id: Optional[str] = None

class UrlStructure(BaseModel):
    scheme: str = ""
    host: str = ""
    domain: str = ""
    subdomain: str = ""
    tld: str = ""
    port: Optional[int] = None
    path: str = ""
    query: str = ""
    params_count: int = 0
    fragment: str = ""
    has_credentials: bool = False
    is_ip_literal: bool = False
    is_private_ip: bool = False

class UrlFinding(BaseModel):
    title: str
    severity: str  # INFO, LOW, MEDIUM, HIGH, CRITICAL
    category: str
    description: str

class UrlAnalysisResult(BaseModel):
    input_url: str
    normalized_url: str
    structure: UrlStructure
    entropy: float = 0.0
    risk_score: int = 0  # 0 to 100
    risk_level: str = "LOW"
    findings: List[UrlFinding] = []
    suspicious_keywords: List[str] = []
    reputation: Dict[str, Any] = {}
    summary: str = ""
