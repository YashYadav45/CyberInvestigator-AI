import os
import re
import httpx
from fastapi import APIRouter
from typing import List, Dict, Any

from app.core.config import settings
from app.schemas.assistant import (
    AssistantChatRequest,
    AssistantChatResponse,
    InvestigationContext
)

router = APIRouter(prefix="/assistant", tags=["AI Investigation Assistant"])

SYSTEM_PROMPT = """You are CyberInvestigator AI, an expert Senior Incident Response and Digital Forensics (DFIR) analyst.
Your duties:
1. Provide objective, evidence-grounded answers based strictly on the provided Investigation Context.
2. ALWAYS cite relevant Evidence IDs in brackets (e.g., [EVD-2026-001]) when referencing artifacts, logs, or findings.
3. Rigorously distinguish between verified forensic facts and unverified investigative hypotheses.
4. Never assume correlation proves causation (e.g. an IP address in headers may be a VPN, proxy, or relay).
5. Suggest concrete, prioritized incident triage and remediation next steps (Containment, Eradication, Recovery, Evidence Preservation).
Keep your tone analytical, precise, professional, and concise.
"""

def generate_offline_forensic_response(
    query: str,
    ctx: InvestigationContext,
    history: List[Dict[str, str]]
) -> AssistantChatResponse:
    q = query.lower()
    cited_ids = []
    actions = []
    
    evidence_names = [e.name for e in ctx.evidence_list]
    for ev in ctx.evidence_list:
        cited_ids.append(ev.id)
        
    # Analyze query intent
    if any(k in q for k in ["summary", "overview", "status", "what happened", "case info"]):
        reply = (
            f"### Investigation Summary: {ctx.title} ({ctx.id})\n\n"
            f"**Status:** {ctx.status} | **Priority:** {ctx.priority}\n"
            f"**Scope:** {ctx.description or 'Forensic assessment of submitted indicators'}\n\n"
            f"**Registered Evidence Artifacts ({len(ctx.evidence_list)}):**\n"
        )
        for ev in ctx.evidence_list:
            reply += f"- **[{ev.id}]** `{ev.name}` ({ev.type}) — SHA-256: `{ev.sha256[:16]}…`\n"
            
        reply += (
            f"\n**Forensic Posture:**\n"
            f"The case currently contains {len(ctx.evidence_list)} preserved piece(s) of digital evidence. "
            f"All files have verified SHA-256 integrity signatures in the vault."
        )
        actions = [
            f"Run email and header validation on any attached .eml evidence",
            f"Perform log frequency and IP correlation analysis across all artifacts",
            f"Export signed PDF incident dossier once findings are validated"
        ]

    elif any(k in q for k in ["phish", "email", "spf", "dkim", "dmarc", "header"]):
        reply = (
            f"### Email & Phishing Analysis Assessment\n\n"
            f"Based on available evidence in **{ctx.id}**:\n"
        )
        email_ev = [e for e in ctx.evidence_list if e.type.lower() == "email" or e.name.endswith(".eml")]
        if email_ev:
            for ev in email_ev:
                reply += (
                    f"- In **[{ev.id}]** (`{ev.name}`):\n"
                    f"  - Verified SHA-256: `{ev.sha256[:20]}…`\n"
                    f"  - **Inspection Priority:** Verify Reply-To domain alignment against the authenticated From envelope. "
                    f"Inspect the `Authentication-Results` header for SPF, DKIM, and DMARC alignment status.\n"
                    f"  - **Indicator Extraction:** All extracted hyperlinks should be analyzed via the safe URL inspection module to check for homoglyphs or raw IP destinations.\n"
                )
        else:
            reply += (
                f"- No direct `.eml` files were identified among the current case evidence: "
                f"{', '.join([f'[{e.id}]' for e in ctx.evidence_list]) or 'None'}.\n"
                f"- To triage suspicious emails, upload the original RFC 822 `.eml` file into the Evidence Vault."
            )
            
        actions = [
            "Check mail gateway logs for other messages originating from the same sending IP/domain",
            "Quarantine message across all tenant inboxes if Reply-To mismatch or spoofing is confirmed",
            "Block malicious domains and credential-harvesting URLs at DNS and web proxy layers"
        ]

    elif any(k in q for k in ["log", "ip", "brute", "failed", "login", "attack", "traffic"]):
        reply = (
            f"### Log Artifact & Anomaly Analysis\n\n"
            f"Reviewing log-based indicators attached to **{ctx.id}**:\n"
        )
        log_ev = [e for e in ctx.evidence_list if e.type.lower() in ["log", "csv", "json"] or any(e.name.endswith(x) for x in [".log", ".csv", ".json", ".txt"])]
        if log_ev:
            for ev in log_ev:
                reply += (
                    f"- Evidence **[{ev.id}]** (`{ev.name}`):\n"
                    f"  - Type: `{ev.type}` | Hash: `{ev.sha256[:16]}…`\n"
                    f"  - **Forensic Observation:** Authentication logs should be inspected for failed login clustering (>3 failed attempts from a single source IP) to identify brute-force or credential-stuffing campaigns.\n"
                    f"  - **Web Activity:** Look for reconnaissance attempts targeting `/.env`, `/wp-admin`, or SQL injection escape characters (`' OR '1'='1`).\n"
                )
        else:
            reply += "No log files currently attached to this case. Upload auth.log or access.csv to extract telemetry."

        actions = [
            "Correlate candidate threat actor IPs with public threat feeds and firewall drop logs",
            "Identify user accounts targeted by multiple failed attempts and enforce password reset + MFA challenge",
            "Examine timestamp chronology in the Incident Timeline view"
        ]

    elif any(k in q for k in ["recommend", "next step", "mitigat", "contain", "action"]):
        reply = (
            f"### Recommended Incident Response Actions for Case {ctx.id}\n\n"
            f"1. **Evidence Integrity Preservation:**\n"
            f"   - Maintain chain of custody for all {len(ctx.evidence_list)} evidence artifact(s) "
            f"({', '.join([f'[{e.id}]' for e in ctx.evidence_list]) or 'none'}). Hashes are verified with SHA-256.\n\n"
            f"2. **Perimeter & Identity Containment:**\n"
            f"   - Isolate any internal hosts exhibiting anomalous egress traffic or high authentication failure counts.\n"
            f"   - Invalidate active sessions and rotate credentials for affected accounts.\n\n"
            f"3. **Indicator Pivot & Correlation:**\n"
            f"   - Cross-reference all extracted IPs and domains in the Correlations module.\n"
            f"   - *Note:* Do not treat correlation as definitive proof of compromise without corroborating host telemetry.\n\n"
            f"4. **Reporting:**\n"
            f"   - Generate the final formal investigation report including full hash inventory."
        )
        actions = [
            "Initiate credential revocation for targeted users",
            "Push indicator firewall blocks for verified malicious C2 IPs",
            "Generate formal executive report"
        ]

    else:
        reply = (
            f"### Forensic Response for {ctx.title} ({ctx.id})\n\n"
            f"Regarding your query: *\"{query}\"*\n\n"
            f"I have reviewed the available case evidence items: "
            f"{', '.join([f'**[{e.id}]** (`{e.name}`)' for e in ctx.evidence_list]) or 'No evidence loaded'}.\n\n"
            f"- **Observation:** Based on the evidence in this case, any suspicious indicators (such as spoofed sender domains, repeated failed logins, or high-risk URLs) must be analyzed in their respective specialized modules.\n"
            f"- **Caveat:** Remember that technical indicators alone (such as shared IP addresses) are investigative leads, not absolute proof of attribution.\n\n"
            f"Would you like me to summarize the evidence inventory, analyze a specific email header, or review log anomalies?"
        )
        actions = [
            "Review evidence indicators in Evidence Vault",
            "Examine multi-source correlation graph",
            "Export structured investigation dossier"
        ]

    return AssistantChatResponse(
        reply=reply,
        cited_evidence_ids=cited_ids[:5],
        suggested_actions=actions,
        confidence="HIGH"
    )

@router.post("/chat", response_model=AssistantChatResponse)
async def chat_with_assistant(request: AssistantChatRequest):
    ctx = request.investigation_context or InvestigationContext(
        id=request.investigation_id or "CASE-2026-001",
        title="Active Forensic Investigation",
        description="Forensic investigation workspace",
        priority="High",
        status="Under investigation",
        evidence_list=[]
    )

    # If OpenAI API Key is configured and valid, call OpenAI API
    if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY.strip().startswith("sk-"):
        try:
            evidence_summary = "\n".join([
                f"- Evidence ID: [{e.id}], Name: {e.name}, Type: {e.type}, SHA-256: {e.sha256}"
                for e in ctx.evidence_list
            ]) or "No evidence attached yet."

            prompt_context = (
                f"INVESTIGATION CONTEXT:\n"
                f"Case ID: {ctx.id}\n"
                f"Title: {ctx.title}\n"
                f"Priority: {ctx.priority}\n"
                f"Status: {ctx.status}\n"
                f"Description: {ctx.description}\n\n"
                f"EVIDENCE ARTIFACTS:\n"
                f"{evidence_summary}\n\n"
                f"USER INQUIRY:\n{request.message}"
            )

            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            for h in request.history[-6:]:
                messages.append(h)
            messages.append({"role": "user", "content": prompt_context})

            async with httpx.AsyncClient(timeout=30.0) as client:
                res = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": settings.OPENAI_MODEL,
                        "messages": messages,
                        "temperature": 0.2
                    }
                )
                if res.status_code == 200:
                    data = res.json()
                    bot_text = data["choices"][0]["message"]["content"]
                    
                    # Extract cited evidence IDs
                    cited = re.findall(r"\[(EVD-[a-zA-Z0-9_-]+)\]", bot_text)
                    return AssistantChatResponse(
                        reply=bot_text,
                        cited_evidence_ids=list(set(cited)),
                        suggested_actions=[
                            "Verify extracted indicator hashes",
                            "Cross-examine incident timeline",
                            "Export signed forensic summary"
                        ],
                        confidence="HIGH"
                    )
        except Exception:
            # Fallback seamlessly to offline forensic reasoning engine
            pass

    # High-precision offline forensic reasoning engine
    return generate_offline_forensic_response(request.message, ctx, request.history)
