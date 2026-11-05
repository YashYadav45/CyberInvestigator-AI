import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from app.api.email_analysis import parse_email_content
from app.api.url_analysis import inspect_url
from app.api.log_analysis import analyze_logs_internal
from app.api.correlation import correlate_indicators
from app.schemas.correlation import CorrelationRequest, IndicatorItem
from app.api.assistant import generate_offline_forensic_response
from app.schemas.assistant import InvestigationContext, EvidenceContext
from app.api.reports import generate_investigation_report
from app.schemas.report import ReportRequest

def test_email_analysis_phishing_detection():
    sample_email = """From: Security Team <admin@trusted-bank.test>
Reply-To: phisher@evil-domain.test
To: victim@company.test
Subject: Urgent: Account Suspended Immediately
Date: Mon, 03 Nov 2026 12:00:00 +0000
Authentication-Results: spf=fail; dkim=fail; dmarc=fail

Dear customer,
Your account has been suspended due to unauthorized access.
Verify credentials here: http://192.168.1.100/login
Immediate action required.
"""
    result = parse_email_content(sample_email)
    assert result.risk_score >= 70
    assert result.risk_level in ["HIGH", "CRITICAL"]
    assert any("Mismatch" in f.title for f in result.findings)
    assert any("SPF" in f.title for f in result.findings)
    assert len(result.extracted_urls) >= 1
    assert result.extracted_urls[0].is_ip is True

def test_url_analysis_features():
    url = "http://admin:pass@192.0.2.10/paypal/login.php"
    result = inspect_url(url)
    assert result.structure.is_ip_literal is True
    assert result.structure.has_credentials is True
    assert result.risk_score >= 60
    assert any("IP-Based" in f.title for f in result.findings)
    assert any("Brand" in f.title for f in result.findings)

def test_log_analysis_brute_force_detection():
    sample_logs = """2026-11-03T10:00:01Z ip=203.0.113.5 user=admin status=failed message="invalid password"
2026-11-03T10:00:03Z ip=203.0.113.5 user=admin status=failed message="invalid password"
2026-11-03T10:00:05Z ip=203.0.113.5 user=admin status=failed message="invalid password"
2026-11-03T10:00:07Z ip=203.0.113.5 user=admin status=failed message="invalid password"
2026-11-03T10:00:10Z ip=203.0.113.5 user=admin status=failed message="invalid password"
"""
    result = analyze_logs_internal(sample_logs, "auto")
    assert result.failed_logins == 5
    assert len(result.anomalies) >= 1
    assert result.anomalies[0].type == "brute_force"
    assert "203.0.113.5" in result.unique_ips
    assert result.risk_score >= 50

def test_correlation_engine():
    req = CorrelationRequest(
        investigation_id="CASE-2026-001",
        indicators=[
            IndicatorItem(evidence_id="EVD-01", evidence_name="phish.eml", indicator_type="ip", indicator_value="198.51.100.24"),
            IndicatorItem(evidence_id="EVD-02", evidence_name="auth.log", indicator_type="ip", indicator_value="198.51.100.24"),
            IndicatorItem(evidence_id="EVD-03", evidence_name="dns.log", indicator_type="domain", indicator_value="malicious-portal.test")
        ]
    )
    result = correlate_indicators(req)
    assert result.correlations_found >= 1
    assert "198.51.100.24" in result.matches[0].indicator_value
    assert "CORRELATION DOES NOT PROVE CAUSATION" in result.disclaimer

def test_ai_assistant_grounding():
    ctx = InvestigationContext(
        id="CASE-2026-001",
        title="Corporate Phishing Triage",
        priority="High",
        status="Under investigation",
        evidence_list=[
            EvidenceContext(id="EVD-2026-001", name="lure.eml", type="Email", sha256="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
        ]
    )
    res = generate_offline_forensic_response("Give me an overview of the evidence in this case.", ctx, [])
    assert "EVD-2026-001" in res.reply
    assert len(res.suggested_actions) > 0

def test_report_generation():
    req = ReportRequest(
        investigation_id="CASE-2026-001",
        title="Credential Harvest Incident",
        evidence_items=[
            {"id": "EVD-01", "name": "email.eml", "type": "Email", "hash": "abcd1234efgh5678"}
        ],
        findings=[
            {"title": "SPF Failure", "severity": "HIGH", "category": "Authentication", "description": "SPF softfail observed"}
        ],
        timeline=[
            {"time": "2026-11-03 10:00:00", "title": "Email received", "desc": "Message routed through gateway"}
        ],
        correlations=[]
    )
    res = generate_investigation_report(req)
    assert "CASE-2026-001" in res.report_id
    assert "EVD-01" in res.html_content
    assert "SPF Failure" in res.markdown_content
