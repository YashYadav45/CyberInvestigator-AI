import csv
import io
import json
import re
from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import List, Dict, Any, Optional

from app.schemas.log import (
    LogAnalysisRequest,
    LogAnalysisResult,
    NormalizedLogEvent,
    AnomalyItem
)

router = APIRouter(prefix="/analyze/logs", tags=["Log Analysis"])

IP_PATTERN = r"(?:\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b)"
ISO_TIME_PATTERN = r"(\d{4}-\d{2}-\d{2}[T\s]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?)"
SYSLOG_TIME_PATTERN = r"([A-Za-z]{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})"
APACHE_TIME_PATTERN = r"\[(\d{2}/[A-Za-z]{3}/\d{4}:\d{2}:\d{2}:\d{2}\s+[+-]\d{4})\]"

SQLI_PATTERNS = [
    r"(\bUNION\s+SELECT\b)",
    r"(\bOR\s+['\"]?1['\"]?\s*=\s*['\"]?1)",
    r"(\bSLEEP\(\d+\))",
    r"(\bDROP\s+TABLE\b)",
    r"(\bINFORMATION_SCHEMA\b)",
    r"(--\s*$|;\s*--)"
]

TRAVERSAL_PATTERNS = [
    r"(\.\./|\.\.\\|%2e%2e%2f|%2e%2e/)",
    r"(/etc/passwd|/etc/shadow|boot\.ini|win\.ini)"
]

CMD_INJECTION_PATTERNS = [
    r"(;\s*(?:cat|ls|whoami|id|uname|curl|wget)\b)",
    r"(\|\s*(?:sh|bash|cmd|powershell)\b)",
    r"(\$\(.*\)|`.*`)"
]

SENSITIVE_PATHS = [
    r"(/\.env|\.git/config|/wp-login\.php|/phpmyadmin|/actuator/env|/console)"
]

def extract_ip_from_text(text: str) -> Optional[str]:
    match = re.search(IP_PATTERN, text)
    return match.group(0) if match else None

def extract_timestamp_from_text(text: str) -> str:
    m = re.search(ISO_TIME_PATTERN, text)
    if m:
        return m.group(1).replace(" ", "T")
    m = re.search(APACHE_TIME_PATTERN, text)
    if m:
        return m.group(1)
    m = re.search(SYSLOG_TIME_PATTERN, text)
    if m:
        return m.group(1)
    return "Undated"

def parse_csv_logs(text: str) -> List[NormalizedLogEvent]:
    events = []
    f = io.StringIO(text.strip())
    reader = csv.DictReader(f)
    if not reader.fieldnames:
        return []
    
    headers = {h.lower().strip(): h for h in reader.fieldnames if h}
    
    time_col = next((headers[h] for h in ["timestamp", "time", "date", "datetime", "@timestamp"] if h in headers), None)
    ip_col = next((headers[h] for h in ["ip", "source_ip", "src_ip", "client_ip", "remote_addr", "host"] if h in headers), None)
    user_col = next((headers[h] for h in ["user", "username", "account", "login", "identity", "usr"] if h in headers), None)
    status_col = next((headers[h] for h in ["status", "result", "action", "event", "response_code", "status_code"] if h in headers), None)
    msg_col = next((headers[h] for h in ["message", "msg", "details", "description", "request", "uri"] if h in headers), None)

    for row in reader:
        raw_line = ", ".join(f"{k}={v}" for k, v in row.items() if v)
        ts = str(row.get(time_col, "")).strip() if time_col else extract_timestamp_from_text(raw_line)
        ip = str(row.get(ip_col, "")).strip() if ip_col else extract_ip_from_text(raw_line)
        usr = str(row.get(user_col, "")).strip() if user_col else None
        st = str(row.get(status_col, "")).strip() if status_col else ""
        msg = str(row.get(msg_col, "")).strip() if msg_col else raw_line

        events.append(classify_event(ts or "Undated", ip, usr, st or "EVENT", msg, raw_line))
    return events

def parse_json_logs(text: str) -> List[NormalizedLogEvent]:
    events = []
    try:
        data = json.loads(text.strip())
        if isinstance(data, dict):
            data = [data]
        elif not isinstance(data, list):
            return []
            
        for item in data:
            if not isinstance(item, dict):
                continue
            raw_line = json.dumps(item)
            item_lower = {k.lower(): v for k, v in item.items()}
            
            ts = item_lower.get("timestamp") or item_lower.get("time") or item_lower.get("date") or extract_timestamp_from_text(raw_line)
            ip = item_lower.get("ip") or item_lower.get("source_ip") or item_lower.get("client_ip") or extract_ip_from_text(raw_line)
            usr = item_lower.get("user") or item_lower.get("username") or item_lower.get("account")
            st = str(item_lower.get("status") or item_lower.get("action") or item_lower.get("event") or "")
            msg = str(item_lower.get("message") or item_lower.get("request") or raw_line)
            
            events.append(classify_event(str(ts or "Undated"), str(ip) if ip else None, str(usr) if usr else None, st, msg, raw_line))
    except Exception:
        pass
    return events

def classify_event(ts: str, ip: Optional[str], usr: Optional[str], action: str, msg: str, raw_line: str) -> NormalizedLogEvent:
    combined = f"{action} {msg} {raw_line}".lower()
    severity = "INFO"
    status_label = "NORMAL"

    # Attack pattern matching
    is_sqli = any(re.search(pat, combined, re.IGNORECASE) for pat in SQLI_PATTERNS)
    is_traversal = any(re.search(pat, combined, re.IGNORECASE) for pat in TRAVERSAL_PATTERNS)
    is_cmd_inj = any(re.search(pat, combined, re.IGNORECASE) for pat in CMD_INJECTION_PATTERNS)
    is_sens_scan = any(re.search(pat, combined, re.IGNORECASE) for pat in SENSITIVE_PATHS)

    is_failure = any(w in combined for w in ["fail", "failed", "failure", "invalid", "denied", "unauthorized", "error", "401", "403"])
    is_success = any(w in combined for w in ["success", "accepted", "logged in", "login_ok", "200 ok", "authenticated"])

    if is_cmd_inj or is_sqli:
        severity = "CRITICAL"
        status_label = "EXPLOIT_ATTEMPT"
    elif is_traversal or is_sens_scan:
        severity = "HIGH"
        status_label = "RECON_ATTEMPT"
    elif is_failure:
        severity = "MEDIUM"
        status_label = "FAILURE"
    elif is_success:
        severity = "INFO"
        status_label = "SUCCESS"
        
    return NormalizedLogEvent(
        timestamp=ts,
        ip=ip,
        user=usr,
        action=action[:60] if action else "AUTH_EVENT",
        status=status_label,
        severity=severity,
        message=msg[:250],
        raw_line=raw_line[:300]
    )

def parse_raw_text_logs(text: str) -> List[NormalizedLogEvent]:
    events = []
    lines = text.strip().splitlines()
    for line in lines:
        line = line.strip()
        if not line:
            continue
        ts = extract_timestamp_from_text(line)
        ip = extract_ip_from_text(line)
        
        # User extraction heuristic
        user_match = re.search(r"\b(?:user|username|for|account)=?['\"]?([a-zA-Z0-9._-]+)['\"]?", line, re.IGNORECASE)
        usr = user_match.group(1) if user_match else None
        
        events.append(classify_event(ts, ip, usr, "LOG_ENTRY", line, line))
    return events

def analyze_logs_internal(raw_text: str, log_format: str = "auto") -> LogAnalysisResult:
    cleaned = raw_text.strip()
    if not cleaned:
        raise ValueError("Log content is empty.")

    events: List[NormalizedLogEvent] = []
    
    if log_format == "json" or (log_format == "auto" and (cleaned.startswith("[") or cleaned.startswith("{"))):
        events = parse_json_logs(cleaned)
        
    if not events and (log_format == "csv" or (log_format == "auto" and "," in cleaned.splitlines()[0])):
        events = parse_csv_logs(cleaned)
        
    if not events:
        events = parse_raw_text_logs(cleaned)

    if not events:
        raise ValueError("Could not parse valid log events from provided input.")

    # Aggregations
    ip_failure_counts: Dict[str, int] = {}
    ip_users_targeted: Dict[str, set] = {}
    user_failure_counts: Dict[str, int] = {}
    unique_ips = set()
    unique_users = set()
    failed_logins = 0
    successful_logins = 0
    anomalies: List[AnomalyItem] = []

    for ev in events:
        if ev.ip:
            unique_ips.add(ev.ip)
        if ev.user:
            unique_users.add(ev.user)
            
        if ev.status == "FAILURE":
            failed_logins += 1
            if ev.ip:
                ip_failure_counts[ev.ip] = ip_failure_counts.get(ev.ip, 0) + 1
                if ev.user:
                    ip_users_targeted.setdefault(ev.ip, set()).add(ev.user)
            if ev.user:
                user_failure_counts[ev.user] = user_failure_counts.get(ev.user, 0) + 1
        elif ev.status == "SUCCESS":
            successful_logins += 1

    # Detect Brute Force (> 3 failures from single IP)
    for ip, count in ip_failure_counts.items():
        if count >= 3:
            sev = "CRITICAL" if count >= 10 else "HIGH"
            anomalies.append(AnomalyItem(
                type="brute_force",
                target=f"IP: {ip}",
                count=count,
                severity=sev,
                description=f"Source IP '{ip}' triggered {count} repeated authentication failures, consistent with an automated credential brute-force attack."
            ))

    # Detect Password Spraying (Single IP targeting >= 3 distinct users)
    for ip, users in ip_users_targeted.items():
        if len(users) >= 3:
            anomalies.append(AnomalyItem(
                type="password_spray",
                target=f"IP: {ip}",
                count=len(users),
                severity="HIGH",
                description=f"Source IP '{ip}' attempted authentication against {len(users)} different user accounts ({', '.join(list(users)[:4])}), indicating a horizontal password spraying campaign."
            ))

    # Detect Web Exploitation attempts in events
    exploit_events = [e for e in events if e.severity in ["HIGH", "CRITICAL"]]
    if exploit_events:
        anomalies.append(AnomalyItem(
            type="exploit_patterns",
            target=f"{len(exploit_events)} suspicious requests",
            count=len(exploit_events),
            severity="CRITICAL",
            description=f"Identified {len(exploit_events)} requests exhibiting web exploitation signatures (SQL injection, path traversal, or command injection)."
        ))

    # Calculate overall risk score
    risk_score = 0
    if any(a.severity == "CRITICAL" for a in anomalies):
        risk_score += 75
    elif any(a.severity == "HIGH" for a in anomalies):
        risk_score += 50
    elif failed_logins > 0:
        risk_score += min(failed_logins * 5, 35)

    risk_score = min(max(risk_score, 0), 100)
    if risk_score >= 70:
        risk_level = "CRITICAL"
    elif risk_score >= 45:
        risk_level = "HIGH"
    elif risk_score >= 20:
        risk_level = "MEDIUM"
    elif risk_score > 0:
        risk_level = "LOW"
    else:
        risk_level = "INFO"

    summary = (
        f"Analyzed {len(events)} log records across {len(unique_ips)} unique IP address(es) and {len(unique_users)} user account(s). "
        f"Found {failed_logins} failed login event(s), {successful_logins} successful login(s), and {len(anomalies)} security anomaly pattern(s). "
        f"Risk Level: {risk_level} (Score {risk_score}/100)."
    )

    return LogAnalysisResult(
        total_lines=len(cleaned.splitlines()),
        parsed_events=len(events),
        unique_ips=sorted(list(unique_ips)),
        unique_users=sorted(list(unique_users)),
        failed_logins=failed_logins,
        successful_logins=successful_logins,
        anomalies=anomalies,
        events=events[:100],  # Return up to first 100 parsed events for UI performance
        risk_score=risk_score,
        risk_level=risk_level,
        summary=summary
    )

@router.post("", response_model=LogAnalysisResult)
async def analyze_logs_endpoint(request: LogAnalysisRequest):
    try:
        return analyze_logs_internal(request.raw_content or "", request.log_format or "auto")
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))

@router.post("/upload", response_model=LogAnalysisResult)
async def analyze_logs_upload(file: UploadFile = File(...)):
    content_bytes = await file.read()
    raw_text = content_bytes.decode(errors="replace")
    ext = file.filename.split(".")[-1].lower() if file.filename and "." in file.filename else "auto"
    fmt = "csv" if ext == "csv" else ("json" if ext == "json" else "auto")
    return analyze_logs_internal(raw_text, fmt)
