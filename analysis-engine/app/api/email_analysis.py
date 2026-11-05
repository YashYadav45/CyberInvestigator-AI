import re
import email
from email import policy
from email.parser import Parser
from urllib.parse import urlparse
import ipaddress
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Optional, List, Dict, Any

from app.schemas.email import (
    EmailAnalysisRequest,
    EmailAnalysisResult,
    HeaderSummary,
    ExtractedUrl,
    FindingItem
)

router = APIRouter(prefix="/analyze/email", tags=["Email Analysis"])

SUSPICIOUS_KEYWORDS = [
    "urgent", "immediate action required", "account suspended", "password reset",
    "wire transfer", "payment failed", "unauthorized login", "verify your account",
    "security alert", "crypto", "gift card", "bank update", "invoice attached",
    "payroll", "tax refund", "final notice", "confirm credentials"
]

HIGH_RISK_EXTENSIONS = {
    ".exe", ".scr", ".vbs", ".js", ".bat", ".cmd", ".iso", ".img",
    ".hta", ".wsf", ".ps1", ".jar", ".cpl", ".msc", ".xlsm", ".docm"
}

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "is.gd", "buff.ly", "ow.ly", "cutt.ly"}

def extract_domain(email_str: str) -> str:
    if not email_str:
        return ""
    match = re.search(r"@([\w.-]+)", email_str)
    return match.group(1).lower() if match else ""

def clean_address(email_str: str) -> str:
    if not email_str:
        return ""
    match = re.search(r"<([^>]+)>", email_str)
    if match:
        return match.group(1).strip().lower()
    match = re.search(r"[\w.-]+@[\w.-]+", email_str)
    return match.group(0).strip().lower() if match else email_str.strip().lower()

def is_ip_address(host: str) -> bool:
    try:
        ipaddress.ip_address(host.split(":")[0])
        return True
    except ValueError:
        return False

def parse_auth_results(auth_hdr: str, spf_hdr: str) -> tuple[str, str, str]:
    spf = "none"
    dkim = "none"
    dmarc = "none"
    
    combined = f"{auth_hdr} {spf_hdr}".lower()
    
    if "spf=pass" in combined or "pass (spf" in combined:
        spf = "pass"
    elif "spf=fail" in combined or "fail (spf" in combined:
        spf = "fail"
    elif "spf=softfail" in combined:
        spf = "softfail"
    elif "spf=neutral" in combined:
        spf = "neutral"
        
    if "dkim=pass" in combined:
        dkim = "pass"
    elif "dkim=fail" in combined:
        dkim = "fail"
        
    if "dmarc=pass" in combined:
        dmarc = "pass"
    elif "dmarc=fail" in combined:
        dmarc = "fail"
        
    return spf, dkim, dmarc

def parse_email_content(raw_text: str) -> EmailAnalysisResult:
    msg = Parser(policy=policy.default).parsestr(raw_text)
    
    from_header = str(msg.get("From", "") or "")
    from_addr = clean_address(from_header)
    from_name = ""
    if "<" in from_header:
        from_name = from_header.split("<")[0].strip().strip('"').strip("'")
        
    from_domain = extract_domain(from_addr)
    
    to_header = str(msg.get("To", "") or "")
    cc_header = str(msg.get("Cc", "") or "")
    
    reply_to = str(msg.get("Reply-To", "") or "")
    reply_to_addr = clean_address(reply_to)
    reply_to_domain = extract_domain(reply_to_addr)
    
    return_path = str(msg.get("Return-Path", "") or "")
    return_path_addr = clean_address(return_path)
    return_path_domain = extract_domain(return_path_addr)
    
    subject = str(msg.get("Subject", "") or "")
    date = str(msg.get("Date", "") or "")
    message_id = str(msg.get("Message-ID", "") or "")
    
    auth_results_raw = str(msg.get("Authentication-Results", "") or "")
    spf_raw = str(msg.get("Received-SPF", "") or "")
    
    spf, dkim, dmarc = parse_auth_results(auth_results_raw, spf_raw)
    
    # Received hops
    received_hops = []
    for r in msg.get_all("Received", []):
        hop_text = str(r)
        ip_matches = re.findall(r"\[(\d{1,3}(?:\.\d{1,3}){3})\]", hop_text)
        hop_ip = ip_matches[0] if ip_matches else ""
        received_hops.append({
            "header": hop_text[:180],
            "ip": hop_ip
        })
        
    # Body extraction
    body_text = ""
    attachments = []
    
    if msg.is_multipart():
        for part in msg.walk():
            content_disposition = str(part.get("Content-Disposition", ""))
            filename = part.get_filename()
            if filename:
                attachments.append(filename)
            elif "attachment" in content_disposition:
                attachments.append(part.get_param("name") or "unnamed_attachment")
            else:
                ctype = part.get_content_type()
                if ctype in ["text/plain", "text/html"]:
                    try:
                        payload = part.get_payload(decode=True)
                        if payload:
                            body_text += " " + payload.decode(errors="replace")
                    except Exception:
                        pass
    else:
        try:
            payload = msg.get_payload(decode=True)
            if payload:
                body_text = payload.decode(errors="replace")
            else:
                body_text = str(msg.get_payload())
        except Exception:
            body_text = str(raw_text)
            
    # URL extraction
    full_search_text = f"{raw_text} {body_text}"
    raw_urls = list(set(re.findall(r"https?://[^\s<>\"'()]+", full_search_text, re.IGNORECASE)))
    
    extracted_urls: List[ExtractedUrl] = []
    for u in raw_urls:
        try:
            parsed = urlparse(u)
            host = (parsed.hostname or "").lower()
            is_ip = is_ip_address(host)
            has_homoglyph = "xn--" in host
            is_short = host in SHORTENERS
            susp_pats = []
            if is_ip:
                susp_pats.append("Direct IP address in link")
            if has_homoglyph:
                susp_pats.append("Internationalized Punycode homoglyph detected")
            if is_short:
                susp_pats.append("URL shortener obscures destination")
            if "@" in parsed.netloc:
                susp_pats.append("Embedded credentials in authority section")
                
            extracted_urls.append(ExtractedUrl(
                url=u,
                domain=host,
                is_ip=is_ip,
                has_homoglyphs=has_homoglyph,
                is_shortener=is_short,
                suspicious_patterns=susp_pats
            ))
        except Exception:
            continue

    # Heuristic scoring and findings
    findings: List[FindingItem] = []
    score = 0
    
    # 1. Reply-To mismatch
    if reply_to_addr and from_addr and reply_to_domain != from_domain:
        score += 30
        findings.append(FindingItem(
            title="Sender and Reply-To Domain Mismatch",
            severity="HIGH",
            category="Identity Spoofing",
            description=f"Outbound messages claim to originate from '{from_domain}', but responses are redirected to '{reply_to_domain}' ({reply_to_addr}).",
            evidence_text=f"From: {from_header}\nReply-To: {reply_to}",
            recommendation="Inspect mail routing headers and avoid replying until authenticity is confirmed out-of-band."
        ))

    # 2. Display Name Spoofing
    if from_name:
        for brand in ["microsoft", "google", "apple", "paypal", "helpdesk", "admin", "it support", "security desk", "bank"]:
            if brand in from_name.lower() and brand not in from_domain:
                score += 35
                findings.append(FindingItem(
                    title="Executive / Brand Display Name Impersonation",
                    severity="CRITICAL",
                    category="Phishing",
                    description=f"The display name '{from_name}' mimics a trusted brand/system authority, but sender address domain is '{from_domain}'.",
                    evidence_text=f"From: {from_header}",
                    recommendation="Quarantine the email and warn the recipient about display-name spoofing."
                ))
                break

    # 3. Authentication Failures
    if spf == "fail":
        score += 25
        findings.append(FindingItem(
            title="SPF Authentication Failure",
            severity="HIGH",
            category="Email Authentication",
            description=f"The sending MTA is not authorized in DNS SPF records for domain '{from_domain}'.",
            evidence_text=auth_results_raw or spf_raw,
            recommendation="Enforce DMARC rejection policy or flag message as forged."
        ))
    elif spf == "softfail":
        score += 15
        findings.append(FindingItem(
            title="SPF Softfail Detected",
            severity="MEDIUM",
            category="Email Authentication",
            description=f"The sending server is not explicitly listed in SPF (~all).",
            evidence_text=spf_raw or auth_results_raw
        ))
        
    if dkim == "fail":
        score += 25
        findings.append(FindingItem(
            title="DKIM Signature Verification Failed",
            severity="HIGH",
            category="Email Integrity",
            description="The cryptographic DKIM signature failed verification or was modified in transit.",
            evidence_text=auth_results_raw
        ))
        
    if dmarc == "fail":
        score += 30
        findings.append(FindingItem(
            title="DMARC Policy Check Failed",
            severity="CRITICAL",
            category="Domain Authentication",
            description=f"Message failed both SPF/DKIM alignment checks under DMARC for '{from_domain}'.",
            evidence_text=auth_results_raw
        ))

    # 4. Dangerous Attachments
    for att in attachments:
        ext = "." + att.split(".")[-1].lower() if "." in att else ""
        if ext in HIGH_RISK_EXTENSIONS:
            score += 40
            findings.append(FindingItem(
                title="High-Risk Executable or Script Attachment",
                severity="CRITICAL",
                category="Malware Delivery",
                description=f"Attachment '{att}' uses executable or script extension '{ext}', commonly leveraged in payload delivery.",
                evidence_text=f"Attachment: {att}",
                recommendation="Do not execute or extract attachment; submit to isolated sandbox for static disassembly."
            ))

    # 5. Suspicious URLs in Body
    ip_urls = [u for u in extracted_urls if u.is_ip]
    if ip_urls:
        score += 35
        findings.append(FindingItem(
            title="Direct IP-Based URL in Email Body",
            severity="HIGH",
            category="Evasion Technique",
            description=f"Found {len(ip_urls)} link(s) navigating directly to raw IP addresses instead of legitimate registered domain names.",
            evidence_text="\n".join([u.url for u in ip_urls[:3]]),
            recommendation="Block outbound HTTP/HTTPS requests to the destination IP at perimeter firewall."
        ))

    homoglyph_urls = [u for u in extracted_urls if u.has_homoglyphs]
    if homoglyph_urls:
        score += 40
        findings.append(FindingItem(
            title="Punycode / Homoglyph Domain Deception",
            severity="CRITICAL",
            category="Phishing Deception",
            description=f"Found {len(homoglyph_urls)} URL(s) containing internationalized domain names (IDN/Punycode) designed to spoof authentic character glyphs.",
            evidence_text="\n".join([u.url for u in homoglyph_urls[:3]])
        ))

    # 6. Keyword analysis
    matched_keywords = []
    text_to_scan = f"{subject} {body_text}".lower()
    for kw in SUSPICIOUS_KEYWORDS:
        if kw in text_to_scan:
            matched_keywords.append(kw)
            
    if matched_keywords:
        score += min(len(matched_keywords) * 5, 20)
        findings.append(FindingItem(
            title="Social Engineering & Phishing Lure Keywords",
            severity="MEDIUM" if len(matched_keywords) < 3 else "HIGH",
            category="Social Engineering",
            description=f"Detected urgent psychological trigger phrases: {', '.join(matched_keywords[:6])}.",
            evidence_text=f"Subject: {subject}"
        ))

    score = min(max(score, 0), 100)
    
    if score >= 70:
        risk_level = "CRITICAL"
    elif score >= 50:
        risk_level = "HIGH"
    elif score >= 25:
        risk_level = "MEDIUM"
    elif score > 5:
        risk_level = "LOW"
    else:
        risk_level = "INFO"

    summary = (
        f"Analyzed email from '{from_addr or 'Unknown'}' with subject '{subject or 'No subject'}'. "
        f"Identified {len(findings)} indicator(s) resulting in a risk score of {score}/100 ({risk_level}). "
        f"Authentication: SPF={spf.upper()}, DKIM={dkim.upper()}, DMARC={dmarc.upper()}."
    )

    headers_summary = HeaderSummary(
        from_header=from_header,
        from_name=from_name,
        from_address=from_addr,
        from_domain=from_domain,
        to_header=to_header,
        cc_header=cc_header,
        reply_to=reply_to,
        reply_to_address=reply_to_addr,
        reply_to_domain=reply_to_domain,
        return_path=return_path,
        subject=subject,
        date=date,
        message_id=message_id,
        spf_result=spf,
        dkim_result=dkim,
        dmarc_result=dmarc,
        auth_results_raw=auth_results_raw,
        received_hops=received_hops
    )

    return EmailAnalysisResult(
        headers=headers_summary,
        extracted_urls=extracted_urls,
        attachments=attachments,
        risk_score=score,
        risk_level=risk_level,
        findings=findings,
        summary=summary
    )

@router.post("", response_model=EmailAnalysisResult)
async def analyze_email_json(request: EmailAnalysisRequest):
    if not request.raw_content or not request.raw_content.strip():
        raise HTTPException(status_code=400, detail="raw_content must not be empty.")
    return parse_email_content(request.raw_content)

@router.post("/upload", response_model=EmailAnalysisResult)
async def analyze_email_upload(file: UploadFile = File(...)):
    content_bytes = await file.read()
    raw_text = content_bytes.decode(errors="replace")
    return parse_email_content(raw_text)
