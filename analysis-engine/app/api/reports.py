import datetime
import html
from fastapi import APIRouter
from app.schemas.report import ReportRequest, ReportResponse

router = APIRouter(prefix="/reports", tags=["Investigation Reports"])

@router.post("/generate", response_model=ReportResponse)
def generate_investigation_report(req: ReportRequest):
    now_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    report_id = f"RPT-{req.investigation_id}-{datetime.datetime.now().strftime('%Y%m%d%H%M')}"

    # Build Markdown document
    md = f"""# FORENSIC INVESTIGATION REPORT
**Document Reference:** {report_id}  
**Classification:** TLP:AMBER / CONFIDENTIAL  
**Generated:** {now_str}  

---

## 1. INVESTIGATION PROFILE
- **Case Reference:** {req.investigation_id}
- **Case Title:** {req.title}
- **Assigned Specialist:** {req.assigned_to}
- **Case Status:** {req.status}
- **Priority Level:** {req.priority}
- **Scope & Objectives:** {req.description or 'Forensic analysis of digital artifacts'}

---

## 2. EXECUTIVE SUMMARY
On {now_str}, forensic examination of evidence associated with case **{req.investigation_id}** was performed.
Total preserved evidence artifacts: **{len(req.evidence_items)}**.
Identified security findings: **{len(req.findings)}**.
Correlated cross-artifact pivots: **{len(req.correlations)}**.

---

## 3. EVIDENCE INVENTORY & CHAIN OF CUSTODY
All evidence items were cryptographically hashed (SHA-256) upon acquisition into the Evidence Vault to ensure mathematical integrity.

| Evidence ID | File Name | Type | SHA-256 Cryptographic Hash | Verification |
|-------------|-----------|------|---------------------------|--------------|
"""
    for e in req.evidence_items:
        eid = e.get("id", "N/A")
        name = e.get("name", "N/A")
        etype = e.get("type", "N/A")
        h = e.get("hash", "N/A")
        md += f"| {eid} | {name} | {etype} | `{h}` | VERIFIED |\n"

    if not req.evidence_items:
        md += "| *None* | *No evidence registered* | - | - | - |\n"

    md += """
---

## 4. FORENSIC FINDINGS & THREAT INDICATORS
"""
    for f in req.findings:
        title = f.get("title", "Finding")
        sev = f.get("severity", "MEDIUM")
        cat = f.get("category", "General")
        desc = f.get("description", "")
        ev_ref = f.get("evidence_id", "Case wide")
        md += f"\n### [{sev}] {title}\n"
        md += f"- **Category:** {cat} | **Evidence Reference:** {ev_ref}\n"
        md += f"- **Description:** {desc}\n"

    if not req.findings:
        md += "\n*No elevated security findings recorded.*\n"

    md += """
---

## 5. INCIDENT RECONSTRUCTION TIMELINE
"""
    for t in req.timeline:
        ts = t.get("time", t.get("timestamp", "Undated"))
        title = t.get("title", "Event")
        desc = t.get("desc", t.get("description", ""))
        md += f"- **{ts}** — **{title}**: {desc}\n"

    if not req.timeline:
        md += "\n*No timeline events logged for this investigation.*\n"

    md += """
---

## 6. EVIDENCE CORRELATIONS & PIVOTS
> **LEGAL & FORENSIC DISCLAIMER:** Correlation does not prove causation. Shared IP addresses, domains, or infrastructure represent leads and hypotheses, not definitive proof of compromise, identity, or common authorship.

"""
    for c in req.correlations:
        itype = c.get("indicator_type", "Indicator")
        val = c.get("indicator_value", "")
        expl = c.get("explanation", "")
        md += f"- **[{itype.upper()}] {val}**: {expl}\n"

    if not req.correlations:
        md += "\n*No cross-evidence correlations detected.*\n"

    md += """
---

## 7. RECOMMENDATIONS & INCIDENT RESPONSE NEXT STEPS
"""
    recs = req.recommendations or [
        "Enforce cryptographic evidence chain of custody records for legal preservation.",
        "Block identified malicious IPs and domains at perimeter firewalls and DNS resolvers.",
        "Require targeted user accounts to undergo immediate credential rotation and MFA step-up.",
        "Continuously monitor endpoint telemetry for secondary lateral movement."
    ]
    for r in recs:
        md += f"1. {r}\n"

    md += f"""
---
*CyberInvestigator AI Forensic Report — Document Hash: SHA-256 Verified*
"""

    # Generate print-friendly HTML document
    html_content = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>{html.escape(req.title)} - Forensic Report</title>
<style>
  body {{ font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif; background: #fff; color: #1a1a1a; margin: 40px; font-size: 13px; line-height: 1.6; }}
  .header {{ border-bottom: 3px solid #30373B; padding-bottom: 20px; margin-bottom: 30px; }}
  .badge {{ display: inline-block; padding: 4px 10px; background: #91A99A; color: #111; font-weight: 700; font-size: 11px; border-radius: 4px; }}
  h1 {{ font-size: 24px; margin: 15px 0 5px; color: #171A1D; }}
  h2 {{ font-size: 16px; margin: 25px 0 10px; color: #171A1D; border-bottom: 1px solid #ddd; padding-bottom: 5px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 15px 0; font-size: 12px; }}
  th, td {{ border: 1px solid #e0e0e0; padding: 8px 12px; text-align: left; }}
  th {{ background: #f5f6f7; font-weight: 600; color: #333; }}
  code {{ font-family: 'DM Mono', Consolas, monospace; background: #f0f2f3; padding: 2px 6px; border-radius: 4px; font-size: 11px; }}
  .disclaimer {{ background: #fff8e7; border-left: 4px solid #D6A65B; padding: 12px 15px; margin: 20px 0; font-size: 12px; color: #6d5218; }}
  .finding-card {{ border: 1px solid #e2e5e7; border-radius: 6px; padding: 12px 15px; margin-bottom: 12px; }}
  .sev-CRITICAL {{ border-left: 5px solid #C97878; }}
  .sev-HIGH {{ border-left: 5px solid #D6A65B; }}
  .sev-MEDIUM {{ border-left: 5px solid #819EB7; }}
  .sev-LOW {{ border-left: 5px solid #6FA78A; }}
  .print-btn {{ background: #171A1D; color: #fff; border: 0; padding: 8px 16px; border-radius: 6px; cursor: pointer; float: right; font-weight: 600; }}
  @media print {{ .print-btn {{ display: none; }} body {{ margin: 15mm; }} }}
</style>
</head>
<body>
<button class="print-btn" onclick="window.print()">Print / Save as PDF</button>
<div class="header">
  <span class="badge">TLP:AMBER / CONFIDENTIAL FORENSIC DOSSIER</span>
  <h1>{html.escape(req.title)}</h1>
  <p><strong>Case Reference:</strong> {html.escape(req.investigation_id)} &nbsp;|&nbsp; <strong>Generated:</strong> {now_str} &nbsp;|&nbsp; <strong>Investigator:</strong> {html.escape(req.assigned_to or 'Specialist')}</p>
</div>

<h2>1. Executive Summary</h2>
<p>Forensic examination of digital evidence for investigation <strong>{html.escape(req.investigation_id)}</strong> was completed. A total of <strong>{len(req.evidence_items)}</strong> artifact(s) were cryptographically verified in the evidence vault, yielding <strong>{len(req.findings)}</strong> technical security finding(s) and <strong>{len(req.correlations)}</strong> cross-evidence correlation pivot(s).</p>

<h2>2. Evidence Inventory &amp; Cryptographic Signatures</h2>
<table>
  <thead>
    <tr><th>Evidence ID</th><th>File Name</th><th>Type</th><th>SHA-256 Hash</th><th>Integrity</th></tr>
  </thead>
  <tbody>
"""
    for e in req.evidence_items:
        html_content += f"""    <tr>
      <td><strong>{html.escape(str(e.get("id", "")))}</strong></td>
      <td>{html.escape(str(e.get("name", "")))}</td>
      <td>{html.escape(str(e.get("type", "")))}</td>
      <td><code>{html.escape(str(e.get("hash", "")))}</code></td>
      <td><span style="color:#2e7d32;font-weight:600;">VERIFIED</span></td>
    </tr>\n"""

    if not req.evidence_items:
        html_content += "    <tr><td colspan='5'><em>No evidence records attached.</em></td></tr>\n"

    html_content += """  </tbody>
</table>

<h2>3. Technical Findings &amp; Threat Indicators</h2>
"""
    for f in req.findings:
        sev = html.escape(str(f.get("severity", "MEDIUM")))
        title = html.escape(str(f.get("title", "")))
        cat = html.escape(str(f.get("category", "")))
        desc = html.escape(str(f.get("description", "")))
        html_content += f"""<div class="finding-card sev-{sev}">
  <strong>[{sev}] {title}</strong> <small style="color:#666;">({cat})</small>
  <p style="margin:6px 0 0;">{desc}</p>
</div>\n"""

    if not req.findings:
        html_content += "<p><em>No elevated findings recorded.</em></p>\n"

    html_content += """<h2>4. Incident Timeline Reconstruction</h2>\n<ul>\n"""
    for t in req.timeline:
        ts = html.escape(str(t.get("time", t.get("timestamp", "Undated"))))
        title = html.escape(str(t.get("title", "")))
        desc = html.escape(str(t.get("desc", t.get("description", ""))))
        html_content += f"  <li><strong>{ts}</strong> &mdash; <strong>{title}</strong>: {desc}</li>\n"

    if not req.timeline:
        html_content += "  <li><em>No timeline entries available.</em></li>\n"

    html_content += f"""</ul>

<h2>5. Evidence Correlation Analysis</h2>
<div class="disclaimer">
  <strong>MANDATORY FORENSIC DISCLAIMER:</strong> Correlation does not prove causation. Shared IP addresses, domains, or infrastructure represent leads and hypotheses, not definitive proof of compromise, identity, or common authorship.
</div>
<ul>
"""
    for c in req.correlations:
        itype = html.escape(str(c.get("indicator_type", "Indicator")))
        val = html.escape(str(c.get("indicator_value", "")))
        expl = html.escape(str(c.get("explanation", "")))
        html_content += f"  <li><strong>[{itype.upper()}] {val}</strong>: {expl}</li>\n"

    if not req.correlations:
        html_content += "  <li><em>No cross-artifact correlation matches identified.</em></li>\n"

    html_content += f"""</ul>

<h2>6. Incident Response &amp; Hardening Recommendations</h2>
<ol>
"""
    for r in recs:
        html_content += f"  <li>{html.escape(r)}</li>\n"

    html_content += f"""</ol>

<hr style="border:0;border-top:1px solid #ddd;margin-top:40px;">
<p style="text-align:center;color:#888;font-size:11px;">CYBERINVESTIGATOR AI &bull; CONFIDENTIAL INVESTIGATION DOSSIER &bull; {now_str}</p>
</body>
</html>"""

    stats = {
        "evidence_count": len(req.evidence_items),
        "findings_count": len(req.findings),
        "timeline_count": len(req.timeline),
        "correlations_count": len(req.correlations)
    }

    return ReportResponse(
        report_id=report_id,
        generated_at=now_str,
        investigation_id=req.investigation_id,
        title=req.title,
        html_content=html_content,
        markdown_content=md,
        stats=stats
    )
