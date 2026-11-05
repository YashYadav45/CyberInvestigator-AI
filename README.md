# CyberInvestigator AI — Digital Forensics & Threat Intelligence Platform

![Platform](https://img.shields.io/badge/Platform-CyberInvestigator%20AI-91A99A?style=for-the-badge)
![Java](https://img.shields.io/badge/Java-JDK%2027%20%7C%20Spring%20Boot%203.4-1C2023?style=for-the-badge&logo=openjdk)
![Python](https://img.shields.io/badge/Python-3.14.3%20%7C%20FastAPI-23282C?style=for-the-badge&logo=python)
![Frontend](https://img.shields.io/badge/Frontend-HTML5%20%7C%20CSS3%20%7C%20Vanilla%20JS-30373B?style=for-the-badge&logo=javascript)
![Database](https://img.shields.io/badge/Database-PostgreSQL%20%7C%20Flyway-171A1D?style=for-the-badge&logo=postgresql)
![Storage](https://img.shields.io/badge/Storage-Local%20%7C%20Cloudflare%20R2-6FA78A?style=for-the-badge&logo=cloudflare)

**CyberInvestigator AI** is an enterprise-grade, full-stack cybersecurity investigation and digital forensics platform. Engineered for incident responders, SOC analysts, and forensic examiners, it provides automated artifact parsing, cryptographic chain-of-custody tracking, multi-source correlation, and an evidence-grounded AI forensic assistant.

---

## 1. Architecture Overview

CyberInvestigator AI follows a decoupled, three-tier modular architecture designed for high throughput, strict cryptographic integrity, and scalable cloud deployment:

```mermaid
flowchart TD
    subgraph Client["Presentation Tier (Frontend)"]
        UI["Vanilla JS Forensic UI\n(HTML5, CSS3, ES6+)\nDark Semantic-Gray SaaS Theme"]
        Crypto["Client-Side Web Crypto\nSHA-256 Digest Engine"]
        CanvasChart["Interactive SVG Telemetry\n& HTML5 Canvas Graph"]
    end

    subgraph Gateway["Application Tier (Java 27 / Spring Boot 3.4)"]
        SpringSecurity["Spring Security Gateway\nCORS & Secure Headers"]
        Controllers["REST Controllers\n(Cases, Evidence, Timeline, Reports)"]
        JPA["Spring Data JPA & Flyway\nAudit Trail Logging"]
        StorageService["Pluggable Storage Service\n(Local Filesystem / Cloudflare R2)"]
        Proxy["Analysis Proxy Service\n(SimpleClientHttpRequestFactory)"]
    end

    subgraph Engine["Forensics & Analytics Tier (Python 3.14 / FastAPI)"]
        EmailParser["RFC 822 Email Forensics\n(SPF/DKIM/DMARC, Mismatch, URL Extractor)"]
        URLIntel["URL Threat Intelligence\n(Entropy, IP Literals, Punycode, TLDs)"]
        LogEngine["Multi-Format Log Normalizer\n(CSV, JSON, Syslog, Brute-Force, SQLi)"]
        CorrelationEngine["Graph Correlation Engine\n(Shared Indicators + Non-Causation Rule)"]
        AssistantEngine["Forensic AI Assistant\n(Evidence Grounding + Offline Fallback)"]
    end

    subgraph DataTier["Persistence Tier"]
        DB[("PostgreSQL 16 / Neon\n(Flyway Versioned Schema)")]
        H2[("In-Memory H2 Engine\n(Zero-Config Dev Fallback)")]
        R2[("Cloudflare R2 / S3\n(Private Evidence Bucket)")]
    end

    subgraph External["External Services"]
        OpenAI["OpenAI Responses API\n(DFIR Reasoning Model)"]
    end

    UI <-->|REST & JSON over HTTP| SpringSecurity
    Crypto -->|Pre-compute SHA-256| UI
    CanvasChart -->|Render Events & Graph| UI

    SpringSecurity --> Controllers
    Controllers --> JPA
    Controllers --> StorageService
    Controllers --> Proxy

    Proxy <-->|Internal Microservice Call| Engine
    EmailParser & URLIntel & LogEngine & CorrelationEngine & AssistantEngine --> Engine
    AssistantEngine -.->|Optional LLM Inference| OpenAI

    JPA --> DB
    JPA -.-> H2
    StorageService --> R2
```

---

## 2. Technology Stack & Runtime Versions

| Tier / Component | Technology | Version | Purpose |
| :--- | :--- | :--- | :--- |
| **Operating System** | Windows 11 / Linux / macOS | 64-bit | Primary development & host target |
| **Frontend** | HTML5, CSS3, Vanilla JS | ES2022+ | Zero-dependency, framework-free UI |
| **Application Backend** | Java / Spring Boot | JDK 27, Spring Boot 3.4.3 | Case management, REST API, security, storage |
| **Bytecode Target** | Java Compiler Release | `--release 21` | Spring Boot 3.4 / ASM ClassReader compatibility on JDK 27 |
| **Analysis Engine** | Python / FastAPI | 3.14.3, FastAPI 0.162+ | High-speed parsing, heuristics, statistical entropy |
| **Database** | PostgreSQL / Flyway | PostgreSQL 16+ / Flyway 10+ | Persistent relational store with migration history |
| **Dev Database** | H2 Database | 2.3+ | Embedded zero-setup database fallback |
| **Storage Engine** | AWS S3 SDK for Java (v2) | 2.29+ | Cloudflare R2 / S3 compliant object storage |
| **Build & Tooling** | Apache Maven | 3.9.9 | Maven wrapper and standalone build management |
| **Containers** | Docker & Docker Compose | Compose Spec 3.8+ | Multi-container reproducible deployment |

---

## 3. Core Investigation Modules

### A. Overview Dashboard
- **Telemetry Cards**: Real-time KPI counters tracking total cases, active investigations, critical findings, and verified evidence files.
- **SVG Activity Chart**: Custom SVG vector line graph rendering forensic event volume over the past 7 days.
- **Audit Stream**: Live, tamper-evident chronological feed of investigator actions and artifact ingestion.
- **Quick Action Triggers**: Instant modal launches for case creation, artifact upload, and deep scanning.

### B. Investigation Case Management
- Full lifecycle management: Creation, classification, metadata editing, status progression (`OPEN`, `IN_PROGRESS`, `PENDING_REVIEW`, `CLOSED`), and formal case closure.
- Granular priority management (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`).
- Lead investigator assignment, case tagging, and full-text keyword search and filtering.

### C. Cryptographic Evidence Vault
- **Drag-and-Drop Ingestion**: Multi-file drop zone accepting `.eml`, `.csv`, `.json`, `.log`, and raw forensic dumps.
- **Dual SHA-256 Hashing**: 
  1. *Client-side*: Browser computes cryptographic digest via Web Crypto API before file transit.
  2. *Server-side*: Java backend calculates hardware SHA-256 digest upon byte stream receipt.
- **Integrity Verification**: One-click instant re-verification verifying stored disk/R2 bytes against initial custodial hash.
- **Pluggable Storage**: Seamless toggle between local filesystem storage (`./evidence-vault/`) and Cloudflare R2.
- **Chain of Custody**: Cryptographic recording of uploading investigator, ingest timestamp, mime type, and file size.

### D. Email Forensic Analyzer
- **RFC 822 Header Decomposition**: Extracts raw envelope headers, Received hops, Message-ID, Subject, and date headers.
- **Authentication Protocol Parsing**: Validates SPF, DKIM, and DMARC alignment and verdicts.
- **Header Spoofing Detection**: Flags mismatches between visible `From:` display headers and `Reply-To:` return paths.
- **Embedded Threat Extraction**: Identifies and extracts all embedded hyperlinks, tracking beacons, and attachments.
- **Explainable Threat Scoring**: Calculates composite risk score (0–100) with detailed forensic explanations.

### E. URL Threat Intelligence
- **Safe Deconstruction**: Decouples URL protocol, hostname, port, query parameters, and fragments without network execution.
- **Shannon Entropy Calculation**: Computes mathematical character entropy to detect algorithmic domain generation (DGA).
- **IP Literal Detection**: Detects IPv4 and IPv6 addresses used directly in place of registered domain names.
- **Homoglyph & Punycode Scanning**: Flags internationalized domain names (IDN/Punycode) and visual brand spoofing attempts.
- **Embedded Authority Warnings**: Highlights user authentication strings embedded directly in URL authorities (`http://user:pass@domain`).

### F. Multi-Format Log Analyzer
- **Universal Log Ingestion**: Automatically detects and parses CSV, line-delimited JSON, and standard RFC 5424 / RFC 3164 Syslog streams.
- **Timestamp Normalization**: Normalizes varied timestamp patterns (ISO-8601, Epoch ms, Syslog format) into unified UTC timeline points.
- **Brute-Force & Burst Detection**: Analyzes sliding-window event density to flag repeated authentication failures within configurable thresholds.
- **Web Attack Signature Scanners**: Detects SQL injection keywords (`UNION SELECT`, `' OR 1=1`), directory traversal sequences (`../`, `..\\`), and command injection probes.

### G. Incident Timeline
- Unified chronological stream synthesizing events across all ingested evidence artifacts.
- Severity-coded event indicators (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `INFO`).
- Explicit evidence cross-references linking every event back to its source `[EVD-...]` custody record.
- Interactive severity filter to isolate high-impact indicators.

### H. Evidence Correlation Engine
- **Cross-Artifact Correlation**: Analyzes heterogeneous evidence items to detect common indicators:
  - Shared external IPv4/IPv6 addresses
  - Shared fully-qualified domain names (FQDN)
  - Identical cryptographic file hashes
- **Canvas Graph Visualization**: Interactive HTML5 Canvas network graph rendering investigation nodes and correlation edges.
- **Non-Causation Compliance**: Strict compliance with forensic standard:
  > *"Correlation indicates an observable relationship between indicators across distinct artifacts; it does not by itself prove common authorship, shared infrastructure, or attacker causality."*

### I. AI Forensic Assistant
- **Forensic Context Ingestion**: Grounded directly on the active investigation's findings, timeline, and evidence inventory.
- **Citing Standard**: Cites exact evidence tokens (e.g. `[EVD-2026-001]`) whenever referencing specific data points.
- **Hybrid Reasoning Engine**:
  - *Cloud Mode*: Connects to OpenAI API using custom DFIR system instructions.
  - *Offline Autonomous Mode*: Built-in deterministic rule engine that analyzes findings, explains attack vectors, and suggests forensic next steps even in air-gapped environments.

### J. Dossier & Forensic Reporting
- Comprehensive, auditable forensic dossier generation.
- Formatted sections: Executive Summary, Investigation Details, Chain of Custody & Evidence Inventory, Verified Findings, Incident Timeline, Multi-Artifact Correlations, and Hardening Recommendations.
- Print-ready clean CSS stylesheet for direct PDF export (`Ctrl+P` / Print to PDF).

---

## 4. UI/UX Design System

The platform features a custom, high-contrast, dark semantic-gray palette designed for long forensic sessions without eye fatigue:

| Token | Hex Code | Usage |
| :--- | :--- | :--- |
| `--bg-main` | `#111315` | Core application background |
| `--bg-sidebar` | `#171A1D` | Navigation sidebar & panel headers |
| `--bg-card` | `#1C2023` | Cards, modals, analysis surfaces |
| `--bg-surface` | `#23282C` | Secondary surfaces, code blocks, table headers |
| `--border` | `#30373B` | Subtle card borders, dividers, table grid lines |
| `--text-primary` | `#E8ECE9` | Primary headings, prominent body text |
| `--text-secondary` | `#A0AAA4` | Secondary descriptions, subheadings, labels |
| `--text-muted` | `#727D77` | Captions, timestamps, disabled items |
| `--accent-primary` | `#91A99A` | Primary forensic accent, active navigation, buttons |
| `--accent-hover` | `#A7BDAE` | Hover state for accent buttons |
| `--status-success` | `#6FA78A` | Clean hashes, verified integrity, passed auth |
| `--status-warning` | `#D6A65B` | Suspicious entropy, warnings, medium severity |
| `--status-danger` | `#C97878` | Brute force, spoofing, high entropy, critical alerts |
| `--status-info` | `#819EB7` | Informational badges, timeline markers, IP nodes |

---

## 5. Directory Structure

```
CyberProject/
├── analysis-engine/                 # Python 3.14 / FastAPI Forensics Service
│   ├── app/
│   │   ├── api/                     # Specialized forensic analyzers
│   │   │   ├── assistant.py         # AI assistant & offline DFIR reasoning
│   │   │   ├── correlation.py       # Cross-artifact correlation engine
│   │   │   ├── email_analysis.py    # RFC 822 parser & SPF/DKIM/DMARC validator
│   │   │   ├── log_analysis.py      # CSV/JSON/Syslog parser & signature scanner
│   │   │   ├── reports.py           # Markdown & HTML dossier compiler
│   │   │   └── url_analysis.py      # Entropy & homoglyph detector
│   │   ├── core/
│   │   │   └── config.py            # Analysis engine settings
│   │   └── schemas/                 # Pydantic data schemas
│   ├── tests/
│   │   └── test_analysis_engine.py  # Unit tests for all analyzers
│   ├── main.py                      # FastAPI entry point & CORS configuration
│   └── requirements.txt             # Python dependencies
│
├── backend/                         # Java 27 / Spring Boot 3.4 Core Service
│   ├── src/main/java/com/cyberinvestigator/
│   │   ├── config/                  # SecurityConfig, WebConfig
│   │   ├── controllers/             # REST controllers (Cases, Evidence, Timeline...)
│   │   ├── models/                  # JPA Entities (Investigation, Evidence, AuditLog...)
│   │   ├── repositories/            # Spring Data JPA Repositories
│   │   ├── services/                # InvestigationService, AnalysisProxyService, Storage...
│   │   └── CyberInvestigatorApplication.java
│   ├── src/main/resources/
│   │   ├── db/migration/            # Flyway V1 schema & V2 seed data migrations
│   │   ├── application.yml          # Default configuration (H2 dev fallback)
│   │   └── application-prod.yml     # Production configuration (PostgreSQL & R2)
│   └── pom.xml                      # Maven configuration (--release 21 compiler target)
│
├── frontend/                        # Zero-Dependency HTML5/CSS3/Vanilla JS UI
│   ├── index.html                   # Semantic multi-module single page interface
│   ├── styles.css                   # Dark semantic-gray theme & responsive styles
│   └── app.js                       # Client controller, Web Crypto hashing, Canvas graph
│
├── tools/                           # Development utilities
│   └── apache-maven-3.9.9/          # Bundled Maven distribution
│
├── docker-compose.yml               # Multi-service container orchestration
├── Dockerfile.analysis              # Container spec for Python Analysis Engine
├── Dockerfile.backend               # Multi-stage container spec for Java Backend
├── Dockerfile.frontend              # Nginx Alpine container spec for static frontend
├── nginx.conf                       # Reverse proxy and caching configuration
├── render.yaml                      # Render Blueprint cloud deployment definition
├── .env.example                     # Environment variables template
│
├── run-dev.bat / run-dev.sh         # Complete local full-stack launchers
├── run-backend.bat / run-backend.sh # Backend service launchers
├── run-analysis.bat / run-analysis.sh # Analysis engine service launchers
└── run-tests.bat / run-tests.sh     # Comprehensive test suite runners
```

---

## 6. Getting Started & Local Development

### Prerequisites
- **Java**: JDK 27 (or JDK 21+) installed.
- **Python**: Python 3.14.3 (or 3.10+) installed.
- **Browser**: Modern web browser (Chrome, Firefox, Edge, Safari) with Web Crypto support.

### One-Click Launch (Windows 11)
To start the entire platform with one double-click:
```cmd
run-dev.bat
```
This script automatically:
1. Starts the Python Analysis Engine on `http://localhost:8000`
2. Starts the Spring Boot Java Backend on `http://localhost:8080`
3. Waits for services to initialize and opens the Forensic Dashboard in your default browser.

### One-Click Launch (Linux / macOS)
```bash
chmod +x run-dev.sh run-analysis.sh run-backend.sh run-tests.sh
./run-dev.sh
```

---

### Manual Step-by-Step Launch

#### 1. Start Python Analysis Engine
```cmd
cd analysis-engine
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
*Health Check*: Open `http://localhost:8000/docs` to view the interactive OpenAPI documentation.

#### 2. Start Java Spring Boot Backend
In a new terminal window:
```cmd
cd backend
..\tools\apache-maven-3.9.9\bin\mvn clean package -DskipTests
java -jar target\cyberinvestigator-backend-1.0.0.jar
```
*Health Check*: Open `http://localhost:8080/api/health` — expected response: `{"status":"UP","database":"CONNECTED"}`.

#### 3. Open Frontend Interface
Open `frontend/index.html` directly in any web browser, or serve it using any HTTP server:
```cmd
cd frontend
python -m http.server 3000
```
Navigate to `http://localhost:3000`.

---

## 7. Running with Docker Compose

To run the entire containerized stack with PostgreSQL 16:

```bash
# 1. Clone or navigate to the repository
cd CyberProject

# 2. Copy the environment template
cp .env.example .env

# 3. Build and launch all containers
docker-compose up --build
```

### Deployed Services:
- **Frontend Web UI**: `http://localhost:80`
- **Backend API**: `http://localhost:8080` (Proxied via Nginx at `http://localhost/api/`)
- **Analysis Engine**: `http://localhost:8000` (Proxied via Nginx at `http://localhost/analysis/`)
- **PostgreSQL Database**: `localhost:5432`

To shut down the stack:
```bash
docker-compose down
```

---

## 8. Cloud Production Deployment

### Neon PostgreSQL Setup
1. Create a serverless PostgreSQL instance on [Neon.tech](https://neon.tech).
2. Obtain your pooled connection string:
   `postgresql://[user]:[password]@[endpoint].neon.tech/cyberinvestigator?sslmode=require`

### Cloudflare R2 Storage Setup
1. Create an R2 bucket named `cyberinvestigator-vault` in your Cloudflare dashboard.
2. Generate S3-compatible API credentials (Access Key ID & Secret Access Key).
3. Note your Cloudflare Account Endpoint:
   `https://[account-id].r2.cloudflarestorage.com`

### Render Blueprint Deployment
The repository includes a production-ready `render.yaml` specification:

1. Push this repository to GitHub.
2. In the [Render Dashboard](https://dashboard.render.com), click **New +** -> **Blueprint**.
3. Connect your repository. Render will automatically detect `render.yaml` and provision:
   - `cyberinvestigator-db`: Managed PostgreSQL database (or connect your Neon DB).
   - `cyberinvestigator-analysis`: Python 3.14 FastAPI service.
   - `cyberinvestigator-backend`: Spring Boot 3.4 Java backend.
   - `cyberinvestigator-frontend`: Nginx static site.
4. Fill in the required environment variables:
   - `OPENAI_API_KEY`: Your OpenAI API key for DFIR reasoning.
   - `STORAGE_PROVIDER`: `r2`
   - `R2_ACCESS_KEY`, `R2_SECRET_KEY`, `R2_ENDPOINT`, `R2_BUCKET_NAME`.

---

## 9. REST API Specification

### Case Management (`/api/investigations`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/investigations` | List all investigations with optional `?search=` and `?status=` filters |
| `POST` | `/api/investigations` | Create a new investigation case |
| `GET` | `/api/investigations/{id}` | Retrieve investigation details including associated evidence |
| `PUT` | `/api/investigations/{id}` | Update investigation status, priority, or details |
| `POST` | `/api/investigations/{id}/close` | Formally close investigation with summary and findings |
| `DELETE` | `/api/investigations/{id}` | Delete investigation and archive associated records |

### Evidence Vault (`/api/evidence`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/evidence` | List all evidence files with optional `?investigationId=` filter |
| `POST` | `/api/evidence/upload` | Multipart upload with client-computed SHA-256 for integrity verification |
| `GET` | `/api/evidence/{id}/download` | Authorized secure stream download of evidence artifact |
| `POST` | `/api/evidence/{id}/verify` | Re-hash current stored bytes against custody record to detect tampering |

### Forensics & Analysis (`/api/analysis`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/analysis/email` | Parse raw EML content; analyze SPF/DKIM/DMARC, Reply-To mismatches, and URLs |
| `POST` | `/api/analysis/url` | Inspect URL for Shannon entropy, IP literals, punycode, and embedded credentials |
| `POST` | `/api/analysis/logs` | Normalize CSV/JSON/Syslog and detect brute-force spikes & injection patterns |

### Correlation & AI Assistant
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/correlation` | Correlate multi-source artifacts; returns indicator graph and non-causation disclaimer |
| `POST` | `/api/assistant/chat` | Context-aware forensic chat assistant citing `[EVD-...]` IDs |
| `GET` | `/api/reports/{id}` | Compile complete printable dossier (Executive Summary, Evidence, Timeline) |
| `GET` | `/api/health` | Service health status and database connectivity check |

---

## 10. Verification & Automated Testing

### Running the Python Analysis Test Suite
```cmd
run-tests.bat
```
Or directly via pytest:
```bash
cd analysis-engine
pytest tests/ -v
```
**Test Coverage**:
- `test_rfc822_email_analysis`: Validates SPF/DKIM/DMARC extraction and spoofing detection.
- `test_url_entropy_and_ip_literal`: Verifies Shannon entropy calculations and IP host flags.
- `test_log_analysis_csv_and_brute_force`: Confirms CSV log parsing and failed login spike alerts.
- `test_correlation_engine_and_disclaimer`: Validates cross-artifact indicator detection and checks mandatory non-causation disclaimer presence.
- `test_assistant_evidence_grounding`: Asserts that AI responses reference evidence tokens.
- `test_report_generation`: Confirms Markdown and HTML forensic dossier compilation.

### Running Java Backend Tests
```bash
cd backend
mvn test
```

---

## 11. Forensic Integrity & Legal Disclaimers

### Cryptographic Chain of Custody
All evidence artifacts processed by CyberInvestigator AI are hashed at the browser boundary using the W3C Web Cryptography API (`crypto.subtle.digest("SHA-256", buffer)`) and independently hashed upon reception by the Java backend using `java.security.MessageDigest`. Any modification of stored artifacts triggers an immediate custody violation alert upon verification.

### Correlation Non-Causation Rule
> **FORENSIC NOTICE**: Correlation indicates an observable relationship between indicators (such as identical IP addresses, shared domain registrations, or common cryptographic file hashes) across distinct forensic artifacts. **Correlation does not by itself prove common authorship, shared threat actor infrastructure, or causal responsibility.** All investigative hypotheses derived from automated correlations must be corroborated through independent forensic telemetry.

---

## 12. License
CyberInvestigator AI is released under the **Apache License 2.0**. See `LICENSE` for details.
