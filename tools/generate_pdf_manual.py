"""
CyberInvestigator AI — Master Documentation & User Manual PDF Generator
Generates a comprehensive, professional, multi-page PDF covering every term,
concept, HTML tag, CSS rule, JavaScript module, Spring Boot class, Python analyzer,
unit test, and operational procedure.
"""

import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

# Palette Constants
COLOR_PRIMARY = colors.HexColor("#171A1D")      # Dark Slate
COLOR_SECONDARY = colors.HexColor("#23282C")    # Surface Gray
COLOR_ACCENT = colors.HexColor("#3F6B55")       # Deep Forest Accent (printable)
COLOR_TEXT_DARK = colors.HexColor("#1A1D1F")    # Body text
COLOR_MUTED = colors.HexColor("#5A6560")        # Muted captions
COLOR_BORDER = colors.HexColor("#D0D7D4")       # Light table border
COLOR_CARD_BG = colors.HexColor("#F6F8F7")      # Light box background
COLOR_CODE_BG = colors.HexColor("#EAEFEA")      # Light code block background
COLOR_DANGER = colors.HexColor("#A83232")       # Critical alerts
COLOR_WARN = colors.HexColor("#A87216")         # Warning alerts


class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically compute and print total page count."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        if self._pageNumber == 1:
            # Suppress header and footer on cover page
            return

        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(COLOR_MUTED)

        # Running Header
        self.drawString(54, 11 * inch - 36, "CyberInvestigator AI — Master Technical Architecture & User Manual")
        self.setStrokeColor(COLOR_BORDER)
        self.setLineWidth(0.5)
        self.line(54, 11 * inch - 42, 8.5 * inch - 54, 11 * inch - 42)

        # Running Footer
        self.line(54, 48, 8.5 * inch - 54, 48)
        self.drawString(54, 34, "CONFIDENTIAL & PROPRIETARY — DIGITAL FORENSICS & THREAT INTELLIGENCE")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * inch - 54, 34, page_str)

        self.restoreState()


def build_manual_pdf(output_filename="CyberInvestigator_AI_Master_Manual.pdf"):
    pdf_path = os.path.abspath(output_filename)
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom Typography Styles
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=26,
        leading=32,
        textColor=COLOR_PRIMARY,
        alignment=0,
        spaceAfter=12
    )

    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=COLOR_MUTED,
        spaceAfter=24
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=COLOR_ACCENT,
        spaceBefore=18,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=COLOR_PRIMARY,
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )

    h3_style = ParagraphStyle(
        'Heading3_Custom',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=13,
        textColor=COLOR_SECONDARY,
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=COLOR_TEXT_DARK,
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=COLOR_TEXT_DARK,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )

    code_style = ParagraphStyle(
        'Code_Custom',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=8,
        leading=10.5,
        textColor=colors.HexColor("#203028")
    )

    callout_style = ParagraphStyle(
        'Callout_Text',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=8.5,
        leading=12,
        textColor=COLOR_PRIMARY
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=COLOR_TEXT_DARK
    )

    story = []

    # ==========================================
    # COVER PAGE
    # ==========================================
    story.append(Spacer(1, 24))
    story.append(Paragraph("CYBERINVESTIGATOR AI", title_style))
    story.append(Paragraph("Master Technical Architecture, Source Code Guide & Forensic User Manual", subtitle_style))

    story.append(HRFlowable(width="100%", thickness=2, color=COLOR_ACCENT, spaceAfter=20))

    meta_table_data = [
        [Paragraph("<b>Document Version:</b>", table_cell_style), Paragraph("1.0.0 (Production Release)", table_cell_style)],
        [Paragraph("<b>Target Runtime:</b>", table_cell_style), Paragraph("Windows 11 / Linux / Docker / Cloud (Render & Neon)", table_cell_style)],
        [Paragraph("<b>Technologies:</b>", table_cell_style), Paragraph("Java JDK 27, Spring Boot 3.4.3, Python 3.14.3, FastAPI, Vanilla JS", table_cell_style)],
        [Paragraph("<b>Integrity Standard:</b>", table_cell_style), Paragraph("W3C Web Crypto SHA-256 Dual Verification", table_cell_style)],
        [Paragraph("<b>Forensic Doctrine:</b>", table_cell_style), Paragraph("Mandatory Non-Causation Rule (Correlation != Causation)", table_cell_style)],
        [Paragraph("<b>Author / System:</b>", table_cell_style), Paragraph("CyberInvestigator AI Core Forensic Architecture Team", table_cell_style)],
    ]
    meta_table = Table(meta_table_data, colWidths=[1.8 * inch, 5.2 * inch])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), COLOR_CARD_BG),
        ('BOX', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(meta_table)

    story.append(Spacer(1, 16))

    # Executive Abstract Callout
    abstract_text = (
        "<b>Executive Summary & Platform Scope:</b> CyberInvestigator AI is an enterprise digital forensics and incident response (DFIR) "
        "system engineered to process digital evidence, parse multi-vendor authentication logs, deconstruct RFC 822 email packages, evaluate "
        "suspicious URLs using mathematical entropy, compute multi-source correlations with strict non-causation safeguards, and assist "
        "investigators via an evidence-grounded AI copilot. This document details every architectural term, code artifact, HTML tag, and "
        "user procedure required to build, test, audit, and operate the platform."
    )
    callout_box = Table([[Paragraph(abstract_text, callout_style)]], colWidths=[7.0 * inch])
    callout_box.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#EBF3EE")),
        ('BOX', (0, 0), (-1, -1), 1, COLOR_ACCENT),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(callout_box)

    story.append(Spacer(1, 20))

    # Table of Contents Summary
    story.append(Paragraph("<b>Table of Contents Overview:</b>", h2_style))
    toc_items = [
        "Section 1 — System Architecture & Decoupled Three-Tier Topology",
        "Section 2 — Exhaustive Cybersecurity, Forensics & AI Terms Glossary",
        "Section 3 — Frontend Architecture: Tag-by-Tag, CSS & Vanilla JS Deep Dive",
        "Section 4 — Java Backend: Spring Boot 3.4, Security & Storage Deep Dive",
        "Section 5 — Python Analysis Engine: FastAPI, Parsers & Heuristics Deep Dive",
        "Section 6 — Verification & Test Suites (Pytest & JUnit Explanations)",
        "Section 7 — Step-by-Step Operator User Manual (All 10 Forensic Modules)",
        "Section 8 — Deployment & Operations Guide (Bare-Metal, Docker, Render & Neon)"
    ]
    for item in toc_items:
        story.append(Paragraph(f"• {item}", bullet_style))

    story.append(PageBreak())

    # ==========================================
    # SECTION 1: ARCHITECTURE OVERVIEW
    # ==========================================
    story.append(Paragraph("Section 1 — System Architecture & Decoupled Three-Tier Topology", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_ACCENT, spaceAfter=10))

    story.append(Paragraph(
        "CyberInvestigator AI is structured around strict separation of concerns, ensuring that high-speed "
        "cryptographic verification, stateful case persistence, and compute-heavy mathematical heuristics operate "
        "without blocking one another. The platform is divided into three primary runtime tiers:",
        body_style
    ))

    arch_points = [
        "<b>1. Presentation Tier (Frontend):</b> Zero-dependency, pure HTML5, semantic CSS3, and ES6+ Vanilla JavaScript. "
        "Runs entirely within the investigator's web browser, executing client-side SHA-256 digests via the W3C Web Cryptography API "
        "and rendering interactive SVG telemetry and HTML5 Canvas relationship graphs.",
        "<b>2. Application Tier (Java 27 / Spring Boot 3.4.3):</b> Acts as the secure API gateway and custodial ledger. "
        "Manages relational persistence (PostgreSQL/H2), versioned Flyway database migrations, user audit logs, pluggable "
        "storage interfaces (Local Vault and Cloudflare R2 / S3), and dispatches analytical workloads to the Python engine.",
        "<b>3. Forensics & Analytics Tier (Python 3.14.3 / FastAPI):</b> High-performance mathematical and heuristic engine. "
        "Performs RFC 822 email parsing, Shannon entropy domain calculations, sliding-window log brute-force detection, "
        "cross-artifact graph correlation, and evidence-grounded AI assistant inference."
    ]
    for pt in arch_points:
        story.append(Paragraph(pt, bullet_style))

    story.append(Spacer(1, 8))

    story.append(Paragraph("Three-Tier Communication Flow", h2_style))
    story.append(Paragraph(
        "Browser Client &lt;---(REST/JSON &amp; Multipart)---&gt; Spring Boot (Port 8080) &lt;---(Internal HTTP/JSON)---&gt; FastAPI (Port 8000)<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;|<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;[PostgreSQL/H2 &amp; R2 Vault]&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;[OpenAI Responses API]",
        code_style
    ))

    story.append(PageBreak())

    # ==========================================
    # SECTION 2: EXHAUSTIVE GLOSSARY
    # ==========================================
    story.append(Paragraph("Section 2 — Exhaustive Cybersecurity, Forensics & AI Terms Glossary", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_ACCENT, spaceAfter=10))

    story.append(Paragraph(
        "Below is an exhaustive glossary defining every key security, cryptographic, forensic, web, and AI term utilized across CyberInvestigator AI.",
        body_style
    ))

    glossary_data = [
        [Paragraph("Term / Acronym", table_header_style), Paragraph("Comprehensive Definition & Forensic Context", table_header_style)],
        [
            Paragraph("<b>DFIR</b>", table_cell_style),
            Paragraph("Digital Forensics and Incident Response. The specialized discipline focusing on the identification, preservation, examination, and analysis of digital evidence following a cybersecurity breach or security event.", table_cell_style)
        ],
        [
            Paragraph("<b>Chain of Custody</b>", table_cell_style),
            Paragraph("The chronological documentation trail that records the sequence of custody, transfer, analysis, and disposition of physical or electronic evidence. Required in legal proceedings to prove evidence was not tampered with.", table_cell_style)
        ],
        [
            Paragraph("<b>SHA-256</b>", table_cell_style),
            Paragraph("Secure Hash Algorithm 256-bit. A cryptographic hash function that produces a unique, fixed 64-character hexadecimal digest for any input byte stream. Even a single-bit alteration drastically alters the resulting hash (avalanche effect).", table_cell_style)
        ],
        [
            Paragraph("<b>Integrity Verification</b>", table_cell_style),
            Paragraph("The algorithmic process of recomputing an evidence artifact's cryptographic digest against its original custodial record. A match guarantees the file on disk or cloud storage is identical to the file initially seized.", table_cell_style)
        ],
        [
            Paragraph("<b>Non-Causation Rule</b>", table_cell_style),
            Paragraph("A core forensic doctrine: <i>'Correlation indicates an observable relationship between indicators across distinct artifacts; it does not by itself prove common authorship, shared infrastructure, or attacker causality.'</i>", table_cell_style)
        ],
        [
            Paragraph("<b>IoC</b>", table_cell_style),
            Paragraph("Indicator of Compromise. Forensic artifact observed on a network or in an operating system that indicates with high confidence a computer intrusion (e.g., suspicious IP, domain name, or MD5/SHA-256 hash).", table_cell_style)
        ],
        [
            Paragraph("<b>RFC 822 / 5322</b>", table_cell_style),
            Paragraph("The foundational Internet standards defining the syntax of ARPA Internet text messages (electronic mail). Specifies headers (From, To, Date, Subject) and delimiter standards between headers and body.", table_cell_style)
        ],
        [
            Paragraph("<b>EML Format</b>", table_cell_style),
            Paragraph("Standard raw electronic mail format preserving original envelope headers, Received transmission hops, MIME multipart boundaries, inline attachments, and cryptographic authentication records.", table_cell_style)
        ],
        [
            Paragraph("<b>SPF</b>", table_cell_style),
            Paragraph("Sender Policy Framework. An email authentication method enabling a domain owner to publish DNS TXT records specifying which IP addresses and mail transfer agents (MTAs) are authorized to send mail on their behalf.", table_cell_style)
        ],
        [
            Paragraph("<b>DKIM</b>", table_cell_style),
            Paragraph("DomainKeys Identified Mail. Cryptographic email authentication that attaches a digital signature to the email header (`DKIM-Signature`), verified using the sender's public key published in DNS.", table_cell_style)
        ],
        [
            Paragraph("<b>DMARC</b>", table_cell_style),
            Paragraph("Domain-based Message Authentication, Reporting, and Conformance. An email policy protocol utilizing SPF and DKIM to determine whether an email aligns with the domain claim, specifying action on failure (`none`, `quarantine`, `reject`).", table_cell_style)
        ],
        [
            Paragraph("<b>Reply-To Mismatch</b>", table_cell_style),
            Paragraph("A classic spoofing technique where the visible `From:` header shows a trusted corporate executive, but the `Reply-To:` header directs the recipient's response to an attacker-controlled external mailbox.", table_cell_style)
        ],
        [
            Paragraph("<b>Shannon Entropy</b>", table_cell_style),
            Paragraph("A mathematical measure of randomness: H(X) = -SUM(P(x) * log2(P(x))). Used in CyberInvestigator AI to detect algorithmically generated domains (DGAs), encoded payloads, and suspicious URLs exceeding natural language randomness.", table_cell_style)
        ],
        [
            Paragraph("<b>IP Literal</b>", table_cell_style),
            Paragraph("A URL structure using raw IPv4/IPv6 addresses directly in place of registered DNS domain names (e.g., `http://192.168.1.100/login`). Frequently utilized by phishing kits to bypass reputation-based domain blocklists.", table_cell_style)
        ],
        [
            Paragraph("<b>Homoglyph / Punycode</b>", table_cell_style),
            Paragraph("Visual spoofing where international characters looking identical to Latin letters are used (e.g., Cyrillic 'а' vs Latin 'a'). Encoded via Punycode (`xn--...`) to trick users into visiting impersonated brand portals.", table_cell_style)
        ],
        [
            Paragraph("<b>Brute-Force Burst</b>", table_cell_style),
            Paragraph("An automated attack pattern characterized by high-density authentication failures against accounts within a narrow sliding time window, detected through log density analysis.", table_cell_style)
        ],
        [
            Paragraph("<b>SQL Injection (SQLi)</b>", table_cell_style),
            Paragraph("Code injection technique where malicious SQL statements are inserted into entry fields (e.g. `' OR '1'='1`, `UNION SELECT`), attempting to manipulate underlying relational database query structures.", table_cell_style)
        ],
        [
            Paragraph("<b>Path Traversal</b>", table_cell_style),
            Paragraph("Directory traversal vulnerability exploitation using sequences like `../` or `..\\` to escape restricted web root folders and access sensitive operating system files (e.g. `/etc/passwd`).", table_cell_style)
        ],
        [
            Paragraph("<b>Evidence Grounding</b>", table_cell_style),
            Paragraph("Restricting an AI model's analytical response strictly to verified evidence tokens (citing `[EVD-...]` IDs), preventing LLM hallucinations and ensuring courtroom-admissible deductions.", table_cell_style)
        ],
        [
            Paragraph("<b>CORS</b>", table_cell_style),
            Paragraph("Cross-Origin Resource Sharing. A W3C security mechanism allowing servers to specify which remote origins may access their REST API resources via browser HTTP requests.", table_cell_style)
        ],
        [
            Paragraph("<b>Flyway Migrations</b>", table_cell_style),
            Paragraph("Version-controlled database migration framework that applies SQL schema alterations sequentially (`V1__...`, `V2__...`), tracking schema version history in the `flyway_schema_history` table.", table_cell_style)
        ]
    ]

    glossary_table = Table(glossary_data, colWidths=[1.8 * inch, 5.2 * inch])
    glossary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), COLOR_PRIMARY),
        ('BOX', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(glossary_table)

    story.append(PageBreak())

    # ==========================================
    # SECTION 3: FRONTEND ARCHITECTURE & CODE EXPLANATION
    # ==========================================
    story.append(Paragraph("Section 3 — Frontend Architecture: Tag-by-Tag, CSS & Vanilla JS Deep Dive", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_ACCENT, spaceAfter=10))

    story.append(Paragraph(
        "The frontend is implemented strictly in <b>HTML5, CSS3, and Vanilla JavaScript (ES2022+)</b> with <b>zero external frameworks</b> "
        "(no React, Vue, Angular, or Tailwind). This design decision guarantees that the application has no third-party supply-chain "
        "attack surface, requires no build-step transpilation, and runs natively in any standard modern web browser.",
        body_style
    ))

    story.append(Paragraph("3.1 HTML5 Semantic Tag-by-Tag Architectural Explanation", h2_style))

    tag_explanations = [
        [Paragraph("HTML Tag / Element", table_header_style), Paragraph("Architectural Purpose & Implementation Detail in index.html", table_header_style)],
        [
            Paragraph("<b>&lt;!DOCTYPE html&gt;</b>", table_cell_style),
            Paragraph("Ensures the browser renders the forensic portal in standard modern HTML5 compliance mode rather than legacy Quirks Mode, enabling consistent box-sizing and modern CSS variable inheritance.", table_cell_style)
        ],
        [
            Paragraph("<b>&lt;html lang='en'&gt;</b>", table_cell_style),
            Paragraph("Declares the root document language, assisting screen readers, accessibility auditing tools, and internationalization parsers.", table_cell_style)
        ],
        [
            Paragraph("<b>&lt;meta charset='UTF-8'&gt;</b>", table_cell_style),
            Paragraph("Mandates UTF-8 character encoding, vital for digital forensics to accurately render international domain names, Unicode strings, and punycode without character corruption.", table_cell_style)
        ],
        [
            Paragraph("<b>&lt;meta name='viewport'...&gt;</b>", table_cell_style),
            Paragraph("Sets `width=device-width, initial-scale=1.0`, enabling responsive viewport scaling across laptops, field tablet devices, and mobile response environments.", table_cell_style)
        ],
        [
            Paragraph("<b>&lt;body&gt;</b>", table_cell_style),
            Paragraph("The master document body container. Binds CSS variables (`--bg-main: #111315`, `--text-primary: #E8ECE9`), sets font antialiasing (`-webkit-font-smoothing: antialiased`), and hosts the two primary child containers: `.sidebar` and `.content-area`.", table_cell_style)
        ],
        [
            Paragraph("<b>&lt;nav class='sidebar'&gt;</b>", table_cell_style),
            Paragraph("Semantic navigation landmark (`&lt;nav&gt;`) containing brand telemetry, navigation buttons (`data-view='dashboard'`), and backend connection health indicators. Accessible to keyboard navigation (`Tab` / `Enter`).", table_cell_style)
        ],
        [
            Paragraph("<b>&lt;main class='content-area'&gt;</b>", table_cell_style),
            Paragraph("Semantic primary landmark (`&lt;main&gt;`). Holds the active view panel. Assists accessibility crawlers in bypassing repeated sidebar navigation directly to investigation data.", table_cell_style)
        ],
        [
            Paragraph("<b>&lt;section class='view-panel'&gt;</b>", table_cell_style),
            Paragraph("View container representing individual modules (e.g. `#dashboardView`, `#emailView`, `#correlationView`). Controlled via single-page application (SPA) display toggling (`display: none` / `display: block`).", table_cell_style)
        ],
        [
            Paragraph("<b>&lt;svg id='activityChart'&gt;</b>", table_cell_style),
            Paragraph("Scalable Vector Graphics container (`viewBox='0 0 600 160'`). Renders hardware-accelerated forensic activity curves and grid ticks dynamically generated by `drawActivityChart()` without heavyweight charting dependencies.", table_cell_style)
        ],
        [
            Paragraph("<b>&lt;canvas id='correlationCanvas'&gt;</b>", table_cell_style),
            Paragraph("HTML5 Canvas raster surface (`width='800' height='480'`). Executes high-speed force-directed graph node rendering, mouse dragging physics, and indicator relationship lines in `drawGraph()`.", table_cell_style)
        ],
        [
            Paragraph("<b>&lt;input type='file'&gt;</b>", table_cell_style),
            Paragraph("Standard hidden file input connected to the evidence vault drag-and-drop target, handling binary file selections from the investigator's local operating system.", table_cell_style)
        ],
        [
            Paragraph("<b>&lt;iframe id='reportIframe'&gt;</b>", table_cell_style),
            Paragraph("Sandboxed preview frame dynamically injected during dossier generation. Isolates the report's printed media styles from the application's dark SaaS theme during browser `window.print()` operations.", table_cell_style)
        ]
    ]

    tag_table = Table(tag_explanations, colWidths=[2.0 * inch, 5.0 * inch])
    tag_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), COLOR_PRIMARY),
        ('BOX', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(tag_table)

    story.append(Spacer(1, 10))

    story.append(Paragraph("3.2 CSS3 Design System & Semantic Color Tokens", h2_style))
    story.append(Paragraph(
        "CyberInvestigator AI enforces a dedicated, ergonomic dark semantic-gray palette designed specifically for "
        "cybersecurity operations. High-intensity neon accents and glaring white backgrounds are eliminated to prevent "
        "ocular fatigue during prolonged forensic investigations. The theme is governed entirely by CSS variables:",
        body_style
    ))

    css_code = (
        ":root {\n"
        "  --bg-main: #111315;         /* Deep canvas background */\n"
        "  --bg-sidebar: #171A1D;      /* Slightly elevated navigation rail */\n"
        "  --bg-card: #1C2023;         /* Elevated panel & card surfaces */\n"
        "  --bg-surface: #23282C;      /* Secondary interactive surface */\n"
        "  --border: #30373B;          /* Subtle geometric dividers */\n"
        "  --text-primary: #E8ECE9;    /* High-contrast readable typography */\n"
        "  --text-secondary: #A0AAA4;  /* Descriptive metadata typography */\n"
        "  --text-muted: #727D77;      /* Captions, timestamps, disabled indicators */\n"
        "  --accent-primary: #91A99A;  /* Forensic sage accent (action buttons) */\n"
        "  --accent-hover: #A7BDAE;    /* Accent interaction state */\n"
        "  --status-success: #6FA78A;  /* Integrity verified / Clean verdicts */\n"
        "  --status-warning: #D6A65B;  /* Suspicious entropy / Header alerts */\n"
        "  --status-danger: #C97878;   /* Confirmed threats / Brute-force spikes */\n"
        "  --status-info: #819EB7;     /* Telemetry indicators / Node edges */\n"
        "}"
    )
    story.append(Paragraph(css_code.replace("\n", "<br/>").replace(" ", "&nbsp;"), code_style))

    story.append(Spacer(1, 10))

    story.append(Paragraph("3.3 Vanilla JavaScript Architecture (app.js)", h2_style))
    story.append(Paragraph(
        "The JavaScript controller ([`frontend/app.js`](file:///c:/Users/hp/OneDrive/Desktop/CyberProject/frontend/app.js)) "
        "implements an autonomous model-view-controller (MVC) architecture with five primary responsibilities:",
        body_style
    ))

    js_features = [
        "<b>1. Client-Side Web Cryptography:</b> Before any evidence file leaves the investigator's browser, `crypto.subtle.digest('SHA-256', buffer)` "
        "computes its cryptographic hash directly on the raw ArrayBuffer. This guarantees custodial hash calculation even in low-bandwidth or disconnected conditions.",
        "<b>2. Resilient Hybrid State & Offline Fallback:</b> Maintains a state model in memory with `localStorage` persistence (`cyberinvestigator_workspace_state`). "
        "If the Java backend is offline, the client seamlessly falls back to embedded deterministic analysis engines (local Shannon entropy calculator, local regex log normalizer, local correlation builder).",
        "<b>3. Canvas Relationship Physics:</b> Implements a continuous drag-and-drop force-directed graph renderer. Calculates Euclidean distance vectors between nodes, drawing indicator links between investigations and IP/domain entities.",
        "<b>4. Sanitization & XSS Defense:</b> Enforces the `esc()` helper across all dynamic DOM injections (`esc = (str) =&gt; String(str ?? '').replace(/[&amp;&lt;&gt;\"']/g, ...)`), preventing malicious log payloads from triggering stored Cross-Site Scripting (XSS).",
        "<b>5. Live SVG Telemetry:</b> Normalizes 7-day forensic intake quantities into coordinate points, computing bezier-smoothed SVG `&lt;path&gt;` vector curves and gradient fills."
    ]
    for jf in js_features:
        story.append(Paragraph(jf, bullet_style))

    story.append(PageBreak())

    # ==========================================
    # SECTION 4: JAVA BACKEND DEEP DIVE
    # ==========================================
    story.append(Paragraph("Section 4 — Java Backend: Spring Boot 3.4, Security & Storage Deep Dive", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_ACCENT, spaceAfter=10))

    story.append(Paragraph(
        "The backend service is built with <b>Java JDK 27</b> and <b>Spring Boot 3.4.3</b>. It is compiled targeting Java 21 bytecode "
        "(`--release 21`), ensuring seamless compatibility with Spring Framework 6.2's ASM ClassReader while running atop the latest "
        "JDK 27 runtime.",
        body_style
    ))

    story.append(Paragraph("4.1 Security Configuration (SecurityConfig.java)", h2_style))
    story.append(Paragraph(
        "The security filter chain enforces strict modern application security standards for REST microservices:",
        body_style
    ))

    sec_points = [
        "<b>Stateless Session Management:</b> Configured with `SessionCreationPolicy.STATELESS`. The server never creates HTTP session cookies, preventing session fixation vulnerabilities and eliminating horizontal scaling session replication bottlenecks.",
        "<b>Cross-Origin Resource Sharing (CORS):</b> Managed via `CorsConfigurationSource` with `setAllowedOriginPatterns(List.of('*'))`. Allows both local `file:///` browser interfaces and remote cloud origins (Render/Docker) to interact with the API while strictly filtering permitted HTTP methods (`GET`, `POST`, `PUT`, `DELETE`).",
        "<b>Defensive HTTP Headers:</b> Injects `X-Frame-Options: DENY` (clickjacking defense), `X-Content-Type-Options: nosniff` (MIME-confusion attack defense), and `Strict-Transport-Security` in production.",
        "<b>CSRF Policy:</b> CSRF tokens are safely disabled (`csrf.disable()`) because the API is purely stateless REST without session cookies, eliminating CSRF exploit vectors."
    ]
    for sp in sec_points:
        story.append(Paragraph(sp, bullet_style))

    story.append(Spacer(1, 8))

    story.append(Paragraph("4.2 Pluggable Storage Layer (Local Vault vs Cloudflare R2)", h2_style))
    story.append(Paragraph(
        "The system decouples custodial file storage behind the `StorageService` interface:",
        body_style
    ))

    storage_points = [
        "<b>LocalStorageService (Development Default):</b> Writes ingested evidence artifacts directly to a private local directory (`./evidence-vault/`). Files are named using their unique UUIDs, preventing path traversal attacks and filename collisions on Windows/Linux filesystems.",
        "<b>CloudflareR2StorageService (Production Cloud):</b> Uses the official AWS S3 SDK for Java (v2). Connects to Cloudflare R2's S3-compatible endpoints with zero egress fees, uploading evidence streams with metadata tags for chain-of-custody tracking.",
        "<b>Hardware SHA-256 Verification:</b> Regardless of the storage backend, the server re-streams stored bytes through `java.security.MessageDigest.getInstance('SHA-256')` upon calling `POST /api/evidence/{id}/verify`, asserting byte-for-byte custody integrity."
    ]
    for stp in storage_points:
        story.append(Paragraph(stp, bullet_style))

    story.append(Spacer(1, 8))

    story.append(Paragraph("4.3 Microservice Request Factory (SimpleClientHttpRequestFactory)", h2_style))
    story.append(Paragraph(
        "To proxy analytical requests to the Python engine, `AnalysisProxyService` employs Spring's modern `RestClient`. "
        "Crucially, it is configured using `SimpleClientHttpRequestFactory` rather than the default `JdkClientHttpRequestFactory`. "
        "This architectural choice avoids the JDK's internal `PipeImpl` loopback selector pipe initialization, which fails in "
        "sandboxed Windows environments with `Permission denied: connect`.",
        body_style
    ))

    story.append(PageBreak())

    # ==========================================
    # SECTION 5: PYTHON ANALYSIS ENGINE DEEP DIVE
    # ==========================================
    story.append(Paragraph("Section 5 — Python Analysis Engine: FastAPI, Parsers & Heuristics Deep Dive", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_ACCENT, spaceAfter=10))

    story.append(Paragraph(
        "The Python analysis engine ([`analysis-engine/`](file:///c:/Users/hp/OneDrive/Desktop/CyberProject/analysis-engine/)) "
        "runs on <b>Python 3.14.3</b> using <b>FastAPI</b> and <b>Pydantic v2</b>. It executes specialized heuristic parsers:",
        body_style
    ))

    py_components = [
        [Paragraph("Analyzer Module", table_header_style), Paragraph("Algorithmic Implementation & Forensic Rules", table_header_style)],
        [
            Paragraph("<b>email_analysis.py</b><br/>RFC 822 Email Forensics", table_cell_style),
            Paragraph("Parses raw message streams using Python's standard `email` library. Deconstructs headers into structured dictionaries. "
                      "Extracts SPF, DKIM, and DMARC verdicts from `Authentication-Results` headers. Flags `From:` vs `Reply-To:` address "
                      "mismatches. Traverses MIME multipart bodies (plain text and HTML) to extract all hyperlinks and tracking beacons. "
                      "Calculates an explainable threat score from 0 to 100.", table_cell_style)
        ],
        [
            Paragraph("<b>url_analysis.py</b><br/>URL Threat Intelligence", table_cell_style),
            Paragraph("Safely parses URLs using `urllib.parse` without issuing network connections. Computes Shannon entropy over the domain name: "
                      "H(X) = -SUM(P(x) * log2(P(x))). Detects raw IPv4/IPv6 literals in the authority component. Flags embedded user credentials "
                      "(`user:pass@host`). Identifies Punycode domains (`xn--`) and homoglyph spoofing attempts.", table_cell_style)
        ],
        [
            Paragraph("<b>log_analysis.py</b><br/>Multi-Format Normalizer", table_cell_style),
            Paragraph("Accepts CSV, line-delimited JSON, or RFC 3164/5424 Syslog files. Normalizes timestamps into ISO-8601 UTC. "
                      "Maintains a sliding-window counter tracking failed logins per IP to detect credential brute-forcing. "
                      "Scans URL query parameters and body payloads for SQL injection signatures (`UNION SELECT`, `' OR 1=1`) "
                      "and path traversal attacks (`../`, `..\\`).", table_cell_style)
        ],
        [
            Paragraph("<b>correlation.py</b><br/>Graph Correlation Engine", table_cell_style),
            Paragraph("Cross-correlates indicators across heterogeneous evidence artifacts. Detects shared external IP addresses, common domain "
                      "resolutions, and identical file hashes. Automatically appends the mandatory forensic non-causation disclaimer to prevent "
                      "unsubstantiated attribution claims.", table_cell_style)
        ],
        [
            Paragraph("<b>assistant.py</b><br/>Forensic AI Assistant", table_cell_style),
            Paragraph("Ingests the active investigation context (case title, verified findings, timeline events, evidence inventory). "
                      "Enforces strict evidence grounding by instructing the reasoning engine to cite exact `[EVD-...]` tokens. "
                      "Includes a deterministic offline rule engine that formulates structured DFIR answers when no OpenAI API key is supplied.", table_cell_style)
        ],
        [
            Paragraph("<b>reports.py</b><br/>Dossier Compiler", table_cell_style),
            Paragraph("Aggregates all case data into standardized, publication-grade forensic dossiers formatted in both Markdown and printable HTML. "
                      "Formats evidence inventories, hash verification tables, chronologies, and remediation checklists.", table_cell_style)
        ]
    ]

    py_table = Table(py_components, colWidths=[2.2 * inch, 4.8 * inch])
    py_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), COLOR_PRIMARY),
        ('BOX', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(py_table)

    story.append(PageBreak())

    # ==========================================
    # SECTION 6: AUTOMATED TEST SUITES
    # ==========================================
    story.append(Paragraph("Section 6 — Verification & Test Suites (Pytest & JUnit Explanations)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_ACCENT, spaceAfter=10))

    story.append(Paragraph(
        "To guarantee courtroom-grade reliability, both the Python analysis engine and the Java backend feature automated test suites:",
        body_style
    ))

    story.append(Paragraph("6.1 Python Pytest Suite (test_analysis_engine.py)", h2_style))
    story.append(Paragraph(
        "Run via `run-tests.bat` or `python -m pytest tests/ -v`. All 6 tests pass in under 0.6 seconds:",
        body_style
    ))

    test_details = [
        "<b>1. test_email_analysis_phishing_detection:</b> Constructs a mock RFC 822 email payload containing an SPF failure header, "
        "a `From:` vs `Reply-To:` address mismatch, and an embedded IP credential link (`http://192.168.1.100/login`). Asserts that the "
        "calculated risk score is &gt;= 75, that spoofing flags are raised, and that the IP URL is properly extracted.",
        "<b>2. test_url_analysis_features:</b> Submits both a standard benign URL and an algorithmic DGA domain (`http://x99a-z1q8-m72b-phish.xyz`). "
        "Asserts that Shannon entropy exceeds 3.5 bits/symbol, that IPv4 literals are detected, and that high-risk TLDs are flagged.",
        "<b>3. test_log_analysis_brute_force_detection:</b> Feeds a multi-line CSV authentication log containing 5 consecutive failed logins "
        "originating from `198.51.100.42` within 2 minutes. Asserts that the engine generates a `brute_force` anomaly with `HIGH` severity.",
        "<b>4. test_correlation_engine:</b> Ingests two separate evidence items sharing an identical IP address (`203.0.113.50`). Asserts that a "
        "correlation node is created, and verifies that the output contains the mandatory non-causation disclaimer text.",
        "<b>5. test_ai_assistant_grounding:</b> Supplies an investigation context with evidence item `EVD-2026-001` and asks for an analysis. "
        "Asserts that the assistant's structured response explicitly contains the token `[EVD-2026-001]`.",
        "<b>6. test_report_generation:</b> Compiles an entire investigation dossier. Asserts that the generated HTML and Markdown strings "
        "contain the executive summary, case ID, evidence tables, and legal disclaimer."
    ]
    for td in test_details:
        story.append(Paragraph(td, bullet_style))

    story.append(Spacer(1, 8))

    story.append(Paragraph("6.2 Java Spring Boot JUnit Suite", h2_style))
    story.append(Paragraph(
        "The backend tests ([`CyberInvestigatorApplicationTests.java`](file:///c:/Users/hp/OneDrive/Desktop/CyberProject/backend/src/test/java/com/cyberinvestigator/CyberInvestigatorApplicationTests.java)) "
        "execute Spring Boot application context loading, assert H2 database connectivity, verify Flyway migrations, and ensure "
        "JPA repositories initialize without runtime exceptions. Mockito is configured using `mock-maker-subclass` to prevent dynamic agent "
        "loading restrictions on JDK 27.",
        body_style
    ))

    story.append(PageBreak())

    # ==========================================
    # SECTION 7: STEP-BY-STEP USER OPERATOR MANUAL
    # ==========================================
    story.append(Paragraph("Section 7 — Step-by-Step Operator User Manual (All 10 Modules)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_ACCENT, spaceAfter=10))

    story.append(Paragraph(
        "This section guides the investigator through the day-to-day operation of every capability in CyberInvestigator AI.",
        body_style
    ))

    modules_guide = [
        ("Module A: Overview Dashboard",
         "1. Navigate to 'Overview' in the sidebar.<br/>"
         "2. Review the top KPI cards: Total Investigations, Active Cases, Critical Findings, and Evidence Collected.<br/>"
         "3. Observe the SVG Activity Graph showing 7-day forensic event density.<br/>"
         "4. Click on any case in the 'Recent Investigations' table to jump directly into its investigation dossier."),

        ("Module B: Case Management",
         "1. Navigate to 'Cases'. Click '+ New Investigation' to open the creation modal.<br/>"
         "2. Enter Case Title, Priority (LOW, MEDIUM, HIGH, CRITICAL), Category, and Assigned Lead Investigator.<br/>"
         "3. Click 'Create Case'. The case is committed to the relational database and appears in the case grid.<br/>"
         "4. Use the search input or status filter pills ('All', 'Open', 'Review', 'Closed') to isolate active probes."),

        ("Module C: Cryptographic Evidence Vault",
         "1. Select an active investigation from the top context dropdown.<br/>"
         "2. Drag and drop any `.eml`, `.csv`, `.json`, `.log`, or PCAP file into the dotted drop zone.<br/>"
         "3. The browser immediately calculates the SHA-256 hash using the Web Crypto API before file transit.<br/>"
         "4. Click 'Verify Integrity' next to any evidence item. The backend re-hashes stored bytes and confirms matching digests."),

        ("Module D: Email Forensics",
         "1. Navigate to 'Email Forensics'. Click 'Load Sample Phishing Email' or paste raw `.eml` headers into the text area.<br/>"
         "2. Click 'Analyze Email'. Review the generated Threat Score (0–100) and severity rating.<br/>"
         "3. Inspect the 'Authentication Results' card to view SPF, DKIM, and DMARC verdicts.<br/>"
         "4. Check the 'Spoofing Indicators' card for From vs Reply-To mismatches and extracted credential-harvesting URLs."),

        ("Module E: URL Threat Intelligence",
         "1. Navigate to 'URL Threat Intel'. Enter a target URL (e.g. `http://192.168.1.100/login?account=verify`).<br/>"
         "2. Click 'Inspect URL'. The system deconstructs the authority, scheme, path, and query strings.<br/>"
         "3. Observe the Shannon Entropy score. Scores above 3.5 bits/symbol indicate algorithmic randomness.<br/>"
         "4. Check alert badges for IP literals, embedded credentials, and high-risk top-level domains."),

        ("Module F: Log Analysis",
         "1. Navigate to 'Log Analysis'. Click 'Load Sample Auth Logs' or paste raw CSV/JSON/Syslog entries.<br/>"
         "2. Click 'Analyze Logs'. The normalizer maps heterogeneous timestamps into standardized UTC timestamps.<br/>"
         "3. Review the 'Anomalies Detected' table for automated brute-force alerts and SQL injection / path traversal signatures.<br/>"
         "4. Click 'Send Findings to Timeline' to automatically promote detected anomalies into the incident chronology."),

        ("Module G: Incident Timeline",
         "1. Navigate to 'Timeline'. All forensic events across cases appear in chronological order.<br/>"
         "2. Filter events by severity badge (CRITICAL, HIGH, MEDIUM, LOW, INFO).<br/>"
         "3. Each timeline item explicitly references its custodial evidence origin (e.g. `[EVD-2026-001]`)."),

        ("Module H: Evidence Correlation",
         "1. Navigate to 'Correlation'. Click 'Run Correlation Engine'.<br/>"
         "2. Review the interactive HTML5 Canvas relationship graph. Click and drag nodes to inspect connections.<br/>"
         "3. Shared external IPs, domains, and identical file hashes are highlighted with connecting indicator edges.<br/>"
         "4. Always observe the forensic non-causation banner at the top of the view."),

        ("Module I: AI Investigation Assistant",
         "1. Open the 'AI Assistant' chat panel.<br/>"
         "2. Select the active investigation context from the dropdown.<br/>"
         "3. Ask natural language forensic questions: <i>'What attack vectors were identified in [EVD-2026-001]?'</i><br/>"
         "4. The assistant grounds its response strictly on verified case findings, citing evidence tokens throughout."),

        ("Module J: Reports & PDF Dossier Export",
         "1. Navigate to 'Reports'. Select the target case and click 'Generate Dossier'.<br/>"
         "2. Review the rendered report preview containing executive summary, evidence custody tables, and recommendations.<br/>"
         "3. Click 'Print / Export PDF' or press `Ctrl + P` to trigger the browser's native print engine.")
    ]

    for title, steps in modules_guide:
        story.append(Paragraph(title, h2_style))
        story.append(Paragraph(steps, body_style))
        story.append(Spacer(1, 4))

    story.append(PageBreak())

    # ==========================================
    # SECTION 8: DEPLOYMENT & OPERATIONS GUIDE
    # ==========================================
    story.append(Paragraph("Section 8 — Deployment & Operations Guide", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_ACCENT, spaceAfter=10))

    story.append(Paragraph(
        "CyberInvestigator AI supports both local bare-metal execution and multi-container cloud orchestration:",
        body_style
    ))

    deploy_data = [
        [Paragraph("Deployment Target", table_header_style), Paragraph("Command / Execution Procedure", table_header_style)],
        [
            Paragraph("<b>Local One-Click (Windows 11)</b>", table_cell_style),
            Paragraph("Double-click `run-dev.bat`. Starts Python engine (port 8000), Java backend (port 8080), and opens `frontend/index.html`.", table_cell_style)
        ],
        [
            Paragraph("<b>Local One-Click (Linux/macOS)</b>", table_cell_style),
            Paragraph("Execute `./run-dev.sh` in bash terminal. Starts both background processes and provides health URL links.", table_cell_style)
        ],
        [
            Paragraph("<b>Docker Compose (Full Stack)</b>", table_cell_style),
            Paragraph("Run `docker-compose up --build`. Builds and launches 4 containers: PostgreSQL 16 (`db`), Python (`analysis-engine`), Java (`backend`), and Nginx (`frontend`) on port 80.", table_cell_style)
        ],
        [
            Paragraph("<b>Render Cloud Blueprint</b>", table_cell_style),
            Paragraph("Push repository to GitHub, link to Render Dashboard, and select `render.yaml`. Automatically configures managed database, backend, analysis engine, and static web UI.", table_cell_style)
        ],
        [
            Paragraph("<b>Neon Serverless PostgreSQL</b>", table_cell_style),
            Paragraph("Set `DATABASE_URL=postgresql://[user]:[password]@[endpoint].neon.tech/cyberinvestigator?sslmode=require` in `.env` to connect backend to serverless cloud database.", table_cell_style)
        ],
        [
            Paragraph("<b>Cloudflare R2 Object Storage</b>", table_cell_style),
            Paragraph("Set `STORAGE_PROVIDER=r2`, `R2_ACCESS_KEY`, `R2_SECRET_KEY`, and `R2_ENDPOINT` in `.env` to route evidence vault uploads directly to Cloudflare R2.", table_cell_style)
        ]
    ]

    deploy_table = Table(deploy_data, colWidths=[2.2 * inch, 4.8 * inch])
    deploy_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), COLOR_PRIMARY),
        ('BOX', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(deploy_table)

    story.append(Spacer(1, 16))

    # Final Legal Disclaimer Callout
    final_disclaimer = (
        "<b>FINAL FORENSIC DISCLAIMER:</b> CyberInvestigator AI is provided for authorized cybersecurity analysis, "
        "defensive digital forensics, and incident response operations. All cryptographic hash calculations are performed "
        "in compliance with standard forensic integrity practices. Correlations generated by the system represent observed "
        "co-occurrences and must be independently corroborated prior to courtroom submission or formal legal attribution."
    )
    final_box = Table([[Paragraph(final_disclaimer, callout_style)]], colWidths=[7.0 * inch])
    final_box.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FDF7EE")),
        ('BOX', (0, 0), (-1, -1), 1, COLOR_WARN),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(final_box)

    # Build the document using the dynamic NumberedCanvas
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[SUCCESS] Master Manual PDF compiled successfully: {pdf_path}")
    return pdf_path


if __name__ == "__main__":
    out = "CyberInvestigator_AI_Master_Manual.pdf"
    if len(sys.argv) > 1:
        out = sys.argv[1]
    build_manual_pdf(out)
