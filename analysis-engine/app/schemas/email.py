from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class EmailAnalysisRequest(BaseModel):
    raw_content: Optional[str] = Field(None, description="Raw email RFC 822 / MIME text or headers")
    investigation_id: Optional[str] = Field(None, description="Optional associated case ID")
    evidence_id: Optional[str] = Field(None, description="Optional evidence ID reference")

class HeaderSummary(BaseModel):
    from_header: str = ""
    from_name: str = ""
    from_address: str = ""
    from_domain: str = ""
    to_header: str = ""
    cc_header: str = ""
    reply_to: str = ""
    reply_to_address: str = ""
    reply_to_domain: str = ""
    return_path: str = ""
    subject: str = ""
    date: str = ""
    message_id: str = ""
    spf_result: str = "none"
    dkim_result: str = "none"
    dmarc_result: str = "none"
    auth_results_raw: str = ""
    received_hops: List[Dict[str, str]] = []

class ExtractedUrl(BaseModel):
    url: str
    domain: str
    is_ip: bool = False
    has_homoglyphs: bool = False
    is_shortener: bool = False
    suspicious_patterns: List[str] = []

class FindingItem(BaseModel):
    title: str
    severity: str  # INFO, LOW, MEDIUM, HIGH, CRITICAL
    category: str
    description: str
    evidence_text: Optional[str] = None
    recommendation: Optional[str] = None

class EmailAnalysisResult(BaseModel):
    headers: HeaderSummary
    extracted_urls: List[ExtractedUrl] = []
    attachments: List[str] = []
    risk_score: int = 0  # 0 to 100
    risk_level: str = "LOW"  # INFO, LOW, MEDIUM, HIGH, CRITICAL
    findings: List[FindingItem] = []
    summary: str = ""
