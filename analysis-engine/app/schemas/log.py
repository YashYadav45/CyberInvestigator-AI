from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class LogAnalysisRequest(BaseModel):
    raw_content: Optional[str] = Field(None, description="Raw log, CSV or JSON content")
    log_format: Optional[str] = Field("auto", description="auto, csv, json, syslog, combined")
    investigation_id: Optional[str] = None
    evidence_id: Optional[str] = None

class NormalizedLogEvent(BaseModel):
    timestamp: str
    ip: Optional[str] = None
    user: Optional[str] = None
    action: str = ""
    status: str = ""
    severity: str = "INFO"  # INFO, LOW, MEDIUM, HIGH, CRITICAL
    message: str = ""
    raw_line: str = ""

class AnomalyItem(BaseModel):
    type: str  # brute_force, password_spray, injection, traversal, high_failure_rate
    target: str
    count: int
    severity: str
    description: str
    first_seen: Optional[str] = None
    last_seen: Optional[str] = None

class LogAnalysisResult(BaseModel):
    total_lines: int = 0
    parsed_events: int = 0
    unique_ips: List[str] = []
    unique_users: List[str] = []
    failed_logins: int = 0
    successful_logins: int = 0
    anomalies: List[AnomalyItem] = []
    events: List[NormalizedLogEvent] = []
    risk_score: int = 0
    risk_level: str = "LOW"
    summary: str = ""
