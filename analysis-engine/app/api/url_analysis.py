import math
import re
from urllib.parse import urlparse, parse_qs
import ipaddress
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any

from app.schemas.url import (
    UrlAnalysisRequest,
    UrlAnalysisResult,
    UrlStructure,
    UrlFinding
)

router = APIRouter(prefix="/analyze/url", tags=["URL Analysis"])

SUSPICIOUS_TLDS = {
    "zip", "mov", "tk", "ml", "ga", "cf", "gq", "top", "xyz", "buzz",
    "surf", "monster", "icu", "click", "rest", "cam", "fit", "work"
}

CREDENTIAL_KEYWORDS = [
    "login", "signin", "sign-in", "log-in", "verify", "verification", "secure",
    "account", "banking", "authenticate", "auth", "token", "recover", "update",
    "wallet", "credential", "password", "security", "portal", "support"
]

COMMON_BRANDS = [
    "microsoft", "apple", "google", "paypal", "amazon", "netflix", "bankofamerica",
    "chase", "wellsfargo", "outlook", "office365", "dropbox", "docusign", "facebook"
]

def calculate_shannon_entropy(text: str) -> float:
    if not text:
        return 0.0
    freq: Dict[str, int] = {}
    for char in text:
        freq[char] = freq.get(char, 0) + 1
    entropy = 0.0
    text_len = len(text)
    for count in freq.values():
        p = count / text_len
        entropy -= p * math.log2(p)
    return round(entropy, 3)

def split_domain_parts(hostname: str) -> tuple[str, str, str]:
    if not hostname:
        return "", "", ""
    parts = hostname.split(".")
    if len(parts) == 1:
        return "", parts[0], ""
    if len(parts) == 2:
        return "", parts[0], parts[1]
    
    # Check for known two-part ccTLDs like .co.uk, .com.au
    if len(parts) >= 3 and parts[-2] in ["co", "com", "org", "gov", "edu", "net"] and len(parts[-1]) == 2:
        tld = ".".join(parts[-2:])
        domain = parts[-3]
        subdomain = ".".join(parts[:-3])
        return subdomain, domain, tld
        
    tld = parts[-1]
    domain = parts[-2]
    subdomain = ".".join(parts[:-2])
    return subdomain, domain, tld

def inspect_url(raw_url: str) -> UrlAnalysisResult:
    url_cleaned = raw_url.strip()
    if not url_cleaned:
        raise ValueError("URL cannot be empty")
        
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url_cleaned):
        normalized = "https://" + url_cleaned
    else:
        normalized = url_cleaned
        
    try:
        parsed = urlparse(normalized)
    except Exception as e:
        raise ValueError(f"Failed to parse URL syntax: {e}")

    scheme = parsed.scheme.lower()
    netloc = parsed.netloc
    path = parsed.path
    query = parsed.query
    fragment = parsed.fragment

    has_credentials = bool(parsed.username or parsed.password)
    hostname = (parsed.hostname or "").lower()
    port = parsed.port

    is_ip = False
    is_private_ip = False
    try:
        ip_obj = ipaddress.ip_address(hostname)
        is_ip = True
        is_private_ip = ip_obj.is_private or ip_obj.is_loopback
    except ValueError:
        is_ip = False

    subdomain, domain, tld = split_domain_parts(hostname)

    query_params = parse_qs(query)
    params_count = len(query_params)

    structure = UrlStructure(
        scheme=scheme,
        host=hostname,
        domain=domain,
        subdomain=subdomain,
        tld=tld,
        port=port,
        path=path,
        query=query,
        params_count=params_count,
        fragment=fragment,
        has_credentials=has_credentials,
        is_ip_literal=is_ip,
        is_private_ip=is_private_ip
    )

    entropy = calculate_shannon_entropy(hostname + path)
    findings: List[UrlFinding] = []
    suspicious_keywords: List[str] = []
    score = 0

    # 1. IP Literal Check
    if is_ip:
        score += 35
        findings.append(UrlFinding(
            title="IP-Based Destination URL",
            severity="HIGH",
            category="Evasion / Hostname Concealment",
            description=f"Destination uses direct IP '{hostname}' instead of a registered domain. Threat actors frequently host phishing portals on raw IPs to bypass domain reputation checks."
        ))
        if is_private_ip:
            findings.append(UrlFinding(
                title="Internal / RFC 1918 Private IP Address",
                severity="MEDIUM",
                category="Infrastructure",
                description=f"Host '{hostname}' falls within an internal or loopback address space (SSRF or internal pivot risk)."
            ))

    # 2. Scheme check
    if scheme == "http":
        score += 15
        findings.append(UrlFinding(
            title="Unencrypted HTTP Protocol",
            severity="LOW",
            category="Transport Security",
            description="URL uses cleartext HTTP without TLS encryption. Credentials submitted over this channel can be intercepted in transit."
        ))

    # 3. Credentials in authority section
    if has_credentials:
        score += 40
        findings.append(UrlFinding(
            title="Embedded User Credentials in Authority",
            severity="CRITICAL",
            category="URL Obfuscation",
            description="URL contains userinfo syntax (`username:password@host`). This tactic is often used to deceive users into misidentifying the true target domain."
        ))

    # 4. Punycode / IDN
    if "xn--" in hostname:
        score += 40
        findings.append(UrlFinding(
            title="Punycode Homoglyph Domain",
            severity="CRITICAL",
            category="Deception",
            description=f"Domain '{hostname}' contains Punycode prefix (`xn--`), commonly used in homograph attacks to impersonate legitimate Latin characters."
        ))

    # 5. Suspicious TLD
    if tld in SUSPICIOUS_TLDS:
        score += 25
        findings.append(UrlFinding(
            title=f"High-Abuse Top-Level Domain (.{tld})",
            severity="MEDIUM",
            category="Domain Reputation",
            description=f"The TLD '.{tld}' is statistically associated with high rates of automated disposable spam and malware infrastructure."
        ))

    # 6. Excessive subdomains
    sub_count = len(subdomain.split(".")) if subdomain else 0
    if sub_count >= 3:
        score += 20
        findings.append(UrlFinding(
            title="Deeply Nested Subdomains",
            severity="MEDIUM",
            category="Evasion",
            description=f"Detected {sub_count} subdomain levels (`{subdomain}`). Attackers use excessive subdomain nesting to push the real domain off-screen on mobile viewports."
        ))

    # 7. Brand spoofing & Credential Harvesting
    full_url_lower = normalized.lower()
    for kw in CREDENTIAL_KEYWORDS:
        if kw in full_url_lower:
            suspicious_keywords.append(kw)

    found_brands = []
    for brand in COMMON_BRANDS:
        if brand in full_url_lower and brand != domain:
            found_brands.append(brand)

    if found_brands:
        score += 45
        findings.append(UrlFinding(
            title=f"Brand Name Impersonation Detected ({', '.join(found_brands)})",
            severity="CRITICAL",
            category="Phishing / Brand Impersonation",
            description=f"URL targets legitimate brand name(s) '{', '.join(found_brands)}' in path or subdomain, but the authoritative registered domain is '{domain or hostname}'."
        ))

    if suspicious_keywords:
        score += min(len(suspicious_keywords) * 8, 30)
        findings.append(UrlFinding(
            title="Credential Harvest & Authentication Indicators",
            severity="HIGH" if len(suspicious_keywords) >= 2 else "MEDIUM",
            category="Phishing Lure",
            description=f"URL path/parameters contain sensitive authentication terms: {', '.join(suspicious_keywords[:5])}."
        ))

    # 8. High Entropy
    if entropy > 4.5 and len(hostname + path) > 30:
        score += 20
        findings.append(UrlFinding(
            title="High Shannon Entropy Detected",
            severity="MEDIUM",
            category="Obfuscation / DGA",
            description=f"Calculated Shannon entropy is {entropy:.2f} bits/symbol, characteristic of algorithmic domain generation (DGA) or encoded tracking payloads."
        ))

    # 9. Dangerous file extension in path
    for ext in [".exe", ".scr", ".bat", ".ps1", ".vbs", ".apk", ".iso", ".zip"]:
        if path.lower().endswith(ext):
            score += 35
            findings.append(UrlFinding(
                title=f"Direct Executable Download ({ext})",
                severity="CRITICAL",
                category="Payload Delivery",
                description=f"URL directly references executable or archive extension '{ext}'."
            ))
            break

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
        f"Inspected URL pointing to host '{hostname}' (scheme: {scheme.upper()}). "
        f"Evaluated {len(findings)} potential indicator(s) resulting in risk score {score}/100 ({risk_level}). "
        f"Entropy: {entropy:.2f} bits/symbol."
    )

    reputation = {
        "status": "Suspicious" if score >= 50 else ("Uncertain" if score >= 25 else "Clean"),
        "ip_literal": is_ip,
        "flagged_keywords": suspicious_keywords,
        "impersonated_brands": found_brands
    }

    return UrlAnalysisResult(
        input_url=raw_url,
        normalized_url=normalized,
        structure=structure,
        entropy=entropy,
        risk_score=score,
        risk_level=risk_level,
        findings=findings,
        suspicious_keywords=suspicious_keywords,
        reputation=reputation,
        summary=summary
    )

@router.post("", response_model=UrlAnalysisResult)
async def analyze_url_endpoint(request: UrlAnalysisRequest):
    try:
        return inspect_url(request.url)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
