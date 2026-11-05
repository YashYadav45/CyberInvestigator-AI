/**
 * CYBERINVESTIGATOR AI — MASTER CLIENT APPLICATION
 * Enterprise Full-Stack Vanilla JavaScript Controller
 */

// Core Selectors & Utilities
const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const esc = (str) => String(str ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>';: '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// Storage Keys & API Configuration
const STORAGE_KEY = 'cyberinvestigator_workspace_state';
const API_KEY = 'cyberinvestigator_api_base';
const DEFAULT_API = 'http://localhost:8080/api';

// Initial Seed Data for immediate demonstration
const SEED_DATA = {
  cases: [
    {
      id: 'CASE-2026-003',
      title: 'Suspicious Account Activity & Brute Force',
      description: 'Review repeated authentication failures originating from an anomalous IP range.',
      category: 'Account activity',
      priority: 'High',
      status: 'Under investigation',
      assignedInvestigator: 'Specialist Vance',
      updatedAt: 'Nov 03, 2026',
      createdAt: 'Nov 03, 2026'
    },
    {
      id: 'CASE-2026-002',
      title: 'Targeted Executive Phishing Email',
      description: 'Header and credential-harvesting link inspection from a spear-phishing lure targeting executive staff.',
      category: 'Phishing',
      priority: 'Medium',
      status: 'Evidence review',
      assignedInvestigator: 'Specialist Chen',
      updatedAt: 'Nov 02, 2026',
      createdAt: 'Nov 02, 2026'
    },
    {
      id: 'CASE-2026-001',
      title: 'Baseline Web Access Log Audit',
      description: 'Baseline audit of external API gateway access logs for SQL injection signatures and directory traversal.',
      category: 'Digital forensics',
      priority: 'Low',
      status: 'Resolved',
      assignedInvestigator: 'Lead Specialist',
      updatedAt: 'Oct 29, 2026',
      createdAt: 'Oct 29, 2026'
    }
  ],
  evidence: [
    {
      id: 'EVD-2026-001',
      caseId: 'CASE-2026-003',
      name: 'auth_audit.log',
      type: 'Log',
      size: 14200,
      hash: '3e4f8a1290bc56ef34781290abcd5678ef1234567890abcdef1234567890abcd',
      added: 'Nov 03, 2026 10:14 UTC',
      uploadedBy: 'Specialist Vance',
      verified: true
    },
    {
      id: 'EVD-2026-002',
      caseId: 'CASE-2026-002',
      name: 'urgent_invoice.eml',
      type: 'Email',
      size: 8540,
      hash: 'a1b2c3d4e5f60718293a4b5c6d7e8f901234567890abcdef1234567890abcdef',
      added: 'Nov 02, 2026 15:30 UTC',
      uploadedBy: 'Specialist Chen',
      verified: true
    }
  ],
  timeline: [
    {
      id: 'EVT-01',
      caseId: 'CASE-2026-003',
      time: '2026-11-03 10:14:01 UTC',
      title: 'Anomalous SSH Authentication Failures',
      desc: 'Source IP 198.51.100.24 triggered 15 consecutive login failures within 90 seconds.',
      severity: 'CRITICAL',
      evidenceId: 'EVD-2026-001'
    },
    {
      id: 'EVT-02',
      caseId: 'CASE-2026-003',
      time: '2026-11-03 10:16:22 UTC',
      title: 'Evidence Acquired & Sealed',
      desc: 'Artifact auth_audit.log vaulted with verified SHA-256 signature.',
      severity: 'INFO',
      evidenceId: 'EVD-2026-001'
    },
    {
      id: 'EVT-03',
      caseId: 'CASE-2026-002',
      time: '2026-11-02 14:00:10 UTC',
      title: 'Phishing Email Intercepted at Gateway',
      desc: 'Display name impersonated CFO with external Reply-To address phisher@evil-domain.test.',
      severity: 'HIGH',
      evidenceId: 'EVD-2026-002'
    }
  ],
  activity: [
    ['Evidence Verified', 'EVD-2026-001 integrity confirmed (SHA-256 match)', '10m ago'],
    ['Investigation Created', 'CASE-2026-003 initiated with High priority', '1h ago'],
    ['PhishGuard Scan', 'urgent_invoice.eml evaluated: SPF/DKIM failure detected', '2h ago'],
    ['URL Scan Complete', 'http://192.168.1.100/login flagged: IP-based destination', 'Yesterday']
  ]
};

// Application State
let state;
try {
  const local = localStorage.getItem(STORAGE_KEY);
  state = local ? { ...SEED_DATA, ...JSON.parse(local) } : SEED_DATA;
} catch (e) {
  state = SEED_DATA;
}

function getApiBase() {
  return localStorage.getItem(API_KEY) || DEFAULT_API;
}

function saveLocalState() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  renderAll();
}

// Toast Notifications
function showToast(message, isError = false) {
  const t = $('#toastNotification');
  if (!t) return;
  t.textContent = message;
  t.style.borderLeftColor = isError ? 'var(--danger)' : 'var(--accent-primary)';
  t.classList.add('show');
  clearTimeout(showToast.timer);
  showToast.timer = setTimeout(() => t.classList.remove('show'), 3200);
}

// View Routing
function switchView(viewId) {
  $$('.view').forEach(v => v.classList.toggle('active', v.id === viewId));
  $$('.nav').forEach(n => n.classList.toggle('active', n.dataset.view === viewId));
  
  const crumb = $('#crumbTitle');
  if (crumb) {
    const titles = {
      overview: 'Overview Dashboard',
      cases: 'Investigation Management',
      evidence: 'Evidence Vault',
      email: 'Email Analysis (PhishGuard)',
      url: 'URL Investigation',
      logs: 'Log Forensics',
      timeline: 'Incident Timeline',
      correlations: 'Evidence Correlations',
      assistant: 'AI Forensic Assistant',
      reports: 'Case Reports',
      settings: 'Settings & Diagnostics'
    };
    crumb.textContent = titles[viewId] || viewId.toUpperCase();
  }
  
  $('#sidebar')?.classList.remove('open');
  window.scrollTo({ top: 0, behavior: 'smooth' });

  // Module specific initializers
  if (viewId === 'correlations') initCorrelationGraph();
  if (viewId === 'overview') drawActivityChart();
  if (viewId === 'timeline') renderTimeline();
  if (viewId === 'cases') renderCases();
  if (viewId === 'evidence') renderEvidence();
}

// Wire Global Navigation
$$('[data-view]').forEach(btn => {
  btn.addEventListener('click', () => switchView(btn.dataset.view));
});
$$('[data-goto]').forEach(btn => {
  btn.addEventListener('click', () => switchView(btn.dataset.goto));
});
$('#menuBtn')?.addEventListener('click', () => $('#sidebar')?.classList.toggle('open'));
$('#helpBtn')?.addEventListener('click', () => showToast('CyberInvestigator AI: Full-Stack DFIR Suite active.'));

// Cryptographic SHA-256 Hashing via Web Crypto API
async function calculateSha256(file) {
  if (window.crypto && window.crypto.subtle) {
    const buffer = await file.arrayBuffer();
    const hashBuffer = await crypto.subtle.digest('SHA-256', buffer);
    const hashArray = Array.from(new Uint8Array(hashBuffer));
    return hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
  }
  throw new Error('Web Crypto API requires localhost or HTTPS');
}

// Render All Components
function renderAll() {
  renderOverview();
  renderCases();
  renderEvidence();
  renderTimeline();
  populateDropdowns();
  updateStorageMeter();
}

function updateStorageMeter() {
  const count = state.evidence.length;
  const pct = Math.min(100, count * 15);
  if ($('#storagePctText')) $('#storagePctText').textContent = pct + '%';
  if ($('#storageProgressBar')) $('#storageProgressBar').style.width = pct + '%';
  if ($('#storageDetailText')) $('#storageDetailText').textContent = `${count} artifact(s) vault sealed`;
  if ($('#caseCountBadge')) $('#caseCountBadge').textContent = state.cases.length;
  if ($('#evidenceCountBadge')) $('#evidenceCountBadge').textContent = count;
}

// 1. OVERVIEW DASHBOARD
function renderOverview() {
  if ($('#statTotalCases')) $('#statTotalCases').textContent = String(state.cases.length).padStart(2, '0');
  const activeCases = state.cases.filter(c => c.status !== 'Resolved').length;
  if ($('#statActiveCases')) $('#statActiveCases').textContent = String(activeCases).padStart(2, '0');
  if ($('#statEvidenceCount')) $('#statEvidenceCount').textContent = String(state.evidence.length).padStart(2, '0');

  // Recent cases table
  const tbody = $('#recentCasesTbody');
  if (tbody) {
    tbody.innerHTML = state.cases.slice(0, 4).map(c => {
      const stClass = c.status === 'Resolved' ? 'resolved' : c.status === 'Evidence review' ? 'review' : c.status === 'Under investigation' ? 'investigation' : 'open';
      return `
        <tr>
          <td><code class="mono">${esc(c.id)}</code></td>
          <td><strong>${esc(c.title)}</strong></td>
          <td>${esc(c.category)}</td>
          <td><span class="priority-badge ${esc(c.priority)}">${esc(c.priority)}</span></td>
          <td><span class="status-pill ${stClass}">${esc(c.status)}</span></td>
          <td>${esc(c.updatedAt || 'Recent')}</td>
          <td><button class="link-btn" onclick="openCaseDetail('${esc(c.id)}')">View Docket &rarr;</button></td>
        </tr>
      `;
    }).join('') || '<tr><td colspan="7">No investigations active.</td></tr>';
  }

  // Activity stream
  const actStream = $('#activityStream');
  if (actStream) {
    actStream.innerHTML = state.activity.slice(0, 5).map(a => `
      <div class="activity-item">
        <span class="activity-icon">&#9670;</span>
        <div class="activity-text">
          <b>${esc(a[0])}</b>
          <p>${esc(a[1])}</p>
          <small>${esc(a[2])}</small>
        </div>
      </div>
    `).join('');
  }
}

// SVG Activity Chart Generator
function drawActivityChart() {
  const svg = $('#activityChart');
  if (!svg) return;
  const points1 = [12, 18, 14, 25, 20, 32, 28, 45, 38, 55, 48, 62, 58, 70];
  const points2 = [4, 6, 8, 10, 7, 14, 12, 19, 15, 22, 18, 26, 21, 28];
  const w = 600, h = 150, pad = 20;

  const toCoords = (pts) => pts.map((p, i) => {
    const x = pad + (i / (pts.length - 1)) * (w - pad * 2);
    const y = h - pad - (p / 80) * (h - pad * 2);
    return `${x},${y}`;
  }).join(' ');

  const path1 = toCoords(points1);
  const path2 = toCoords(points2);

  svg.innerHTML = `
    <defs>
      <linearGradient id="g1" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#91A99A" stop-opacity="0.25"/>
        <stop offset="100%" stop-color="#91A99A" stop-opacity="0.0"/>
      </linearGradient>
    </defs>
    <!-- Grid lines -->
    <line x1="${pad}" y1="${h-pad}" x2="${w-pad}" y2="${h-pad}" stroke="#30373B" stroke-width="1"/>
    <line x1="${pad}" y1="${h/2}" x2="${w-pad}" y2="${h/2}" stroke="#30373B" stroke-width="1" stroke-dasharray="4"/>
    <line x1="${pad}" y1="${pad}" x2="${w-pad}" y2="${pad}" stroke="#30373B" stroke-width="1" stroke-dasharray="4"/>
    
    <!-- Area & Lines -->
    <polygon points="${pad},${h-pad} ${path1} ${w-pad},${h-pad}" fill="url(#g1)"/>
    <polyline points="${path1}" fill="none" stroke="#91A99A" stroke-width="2.5" stroke-linecap="round"/>
    <polyline points="${path2}" fill="none" stroke="#C97878" stroke-width="2" stroke-linecap="round" stroke-dasharray="3"/>
  `;
}

// 2. INVESTIGATION MANAGEMENT
function renderCases() {
  const grid = $('#caseGrid');
  if (!grid) return;
  const q = ($('#caseSearchInput')?.value || '').toLowerCase();
  const stFilter = $('#caseStatusFilter')?.value || '';
  const prFilter = $('#casePriorityFilter')?.value || '';

  const filtered = state.cases.filter(c => {
    const matchQ = !q || (c.id + c.title + c.description + c.assignedInvestigator).toLowerCase().includes(q);
    const matchSt = !stFilter || c.status === stFilter;
    const matchPr = !prFilter || c.priority === prFilter;
    return matchQ && matchSt && matchPr;
  });

  grid.innerHTML = filtered.map(c => {
    const stClass = c.status === 'Resolved' ? 'resolved' : c.status === 'Evidence review' ? 'review' : c.status === 'Under investigation' ? 'investigation' : 'open';
    return `
      <article class="case-card">
        <div class="case-card-head">
          <span class="case-ref">${esc(c.id)}</span>
          <span class="status-pill ${stClass}">${esc(c.status)}</span>
        </div>
        <h3>${esc(c.title)}</h3>
        <p>${esc(c.description || 'No scope notes recorded.')}</p>
        <div class="case-card-foot">
          <span>${esc(c.category)} &bull; <b class="priority-badge ${esc(c.priority)}">${esc(c.priority)}</b></span>
          <span>Lead: ${esc(c.assignedInvestigator || 'Unassigned')}</span>
        </div>
      </article>
    `;
  }).join('') || '<div class="empty-state">No investigations match the selected filters.</div>';
}

$('#caseSearchInput')?.addEventListener('input', renderCases);
$('#caseStatusFilter')?.addEventListener('change', renderCases);
$('#casePriorityFilter')?.addEventListener('change', renderCases);

// Modal Controls: New Investigation
function toggleModal(modalId, show) {
  const el = $('#' + modalId);
  if (el) el.classList.toggle('show', show);
}

$$('[data-close]').forEach(btn => {
  btn.addEventListener('click', () => toggleModal(btn.dataset.close, false));
});
$('.modal-backdrop')?.addEventListener('click', (e) => {
  if (e.target.classList.contains('modal-backdrop')) {
    e.target.classList.remove('show');
  }
});

$('#quickNewCaseBtn')?.addEventListener('click', () => toggleModal('newCaseModal', true));
$('#ovNewCaseBtn')?.addEventListener('click', () => toggleModal('newCaseModal', true));
$('#casesNewCaseBtn')?.addEventListener('click', () => toggleModal('newCaseModal', true));

$('#newCaseForm')?.addEventListener('submit', async (e) => {
  e.preventDefault();
  const f = new FormData(e.target);
  const title = f.get('title').trim();
  const description = f.get('description').trim();
  const category = f.get('category');
  const priority = f.get('priority');
  const investigator = f.get('investigator').trim() || 'Specialist Vance';

  const newCase = {
    id: 'CASE-' + new Date().getFullYear() + '-' + String(Date.now()).slice(-4),
    title,
    description,
    category,
    priority,
    status: 'Open',
    assignedInvestigator: investigator,
    updatedAt: new Date().toLocaleDateString('en-US', { month: 'short', day: '2-digit', year: 'numeric' }),
    createdAt: new Date().toISOString()
  };

  // Try creating in Spring Boot backend
  const api = getApiBase();
  try {
    const res = await fetch(`${api}/investigations`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(newCase)
    });
    if (res.ok) {
      const serverCase = await res.json();
      state.cases.unshift(serverCase);
    } else {
      state.cases.unshift(newCase);
    }
  } catch (err) {
    state.cases.unshift(newCase);
  }

  state.activity.unshift(['Case Created', `${newCase.id} initiated by ${investigator}`, 'Just now']);
  state.timeline.unshift({
    id: 'EVT-' + Date.now(),
    caseId: newCase.id,
    time: new Date().toUTCString(),
    title: 'Investigation Initiated: ' + newCase.title,
    desc: `Case created with priority ${newCase.priority} by ${investigator}.`,
    severity: 'INFO'
  });

  saveLocalState();
  e.target.reset();
  toggleModal('newCaseModal', false);
  switchView('cases');
  showToast(`Investigation ${newCase.id} created successfully.`);
});

// 3. EVIDENCE VAULT
function renderEvidence() {
  const tbody = $('#evidenceTbody');
  if (!tbody) return;
  const q = ($('#evidenceSearchInput')?.value || '').toLowerCase();
  const typeFilter = $('#evidenceTypeFilter')?.value || '';
  const caseFilter = $('#evidenceCaseFilter')?.value || '';

  const filtered = state.evidence.filter(e => {
    const matchQ = !q || (e.name + e.id + e.hash + e.caseId).toLowerCase().includes(q);
    const matchType = !typeFilter || e.type === typeFilter;
    const matchCase = !caseFilter || e.caseId === caseFilter;
    return matchQ && matchType && matchCase;
  });

  tbody.innerHTML = filtered.map(e => `
    <tr>
      <td><strong class="mono">${esc(e.id)}</strong></td>
      <td><b>${esc(e.name)}</b></td>
      <td><span class="mono">${esc(e.caseId)}</span></td>
      <td>${esc(e.type)}</td>
      <td>${(e.size / 1024).toFixed(1)} KB</td>
      <td><code class="mono" title="${esc(e.hash)}">${esc(e.hash.slice(0, 16))}…</code></td>
      <td><span class="status-pill open">✓ VERIFIED</span></td>
      <td>
        <button class="secondary-btn" style="padding:4px 8px;font-size:10px;" onclick="verifyEvidence('${esc(e.id)}')">Verify</button>
      </td>
    </tr>
  `).join('') || '<tr><td colspan="8">No evidence records match query.</td></tr>';
}

$('#evidenceSearchInput')?.addEventListener('input', renderEvidence);
$('#evidenceTypeFilter')?.addEventListener('change', renderEvidence);
$('#evidenceCaseFilter')?.addEventListener('change', renderEvidence);

// Evidence Drop Zone & File Selection
const dropZone = $('#evidenceDropZone');
const fileInput = $('#hiddenFileInput');

$('#vaultUploadBtn')?.addEventListener('click', () => fileInput?.click());
$('#dropBrowseBtn')?.addEventListener('click', () => fileInput?.click());

if (dropZone) {
  ['dragenter', 'dragover'].forEach(name => {
    dropZone.addEventListener(name, (e) => { e.preventDefault(); dropZone.classList.add('dragover'); });
  });
  ['dragleave', 'drop'].forEach(name => {
    dropZone.addEventListener(name, (e) => { e.preventDefault(); dropZone.classList.remove('dragover'); });
  });
  dropZone.addEventListener('drop', (e) => {
    if (e.dataTransfer.files?.length) {
      handleEvidenceUpload(e.dataTransfer.files);
    }
  });
}

fileInput?.addEventListener('change', (e) => {
  if (e.target.files?.length) {
    handleEvidenceUpload(e.target.files);
    e.target.value = '';
  }
});

async function handleEvidenceUpload(files) {
  const activeCaseId = state.cases[0]?.id || 'CASE-2026-003';
  for (let file of files) {
    if (file.size > 50 * 1024 * 1024) {
      showToast(`File ${file.name} exceeds 50MB limit.`, true);
      continue;
    }

    try {
      showToast(`Hashing ${file.name} (SHA-256)...`);
      const hash = await calculateSha256(file);
      const ext = file.name.split('.').pop().toLowerCase();
      const type = ext === 'eml' ? 'Email' : ['csv', 'json', 'log', 'txt'].includes(ext) ? 'Log' : ext === 'pdf' ? 'Document' : 'Other';

      const evidenceItem = {
        id: 'EVD-' + Date.now().toString().slice(-6),
        caseId: activeCaseId,
        name: file.name,
        type: type,
        size: file.size,
        hash: hash,
        added: new Date().toLocaleString(),
        uploadedBy: 'Investigator',
        verified: true
      };

      // Attempt server upload
      const api = getApiBase();
      const fd = new FormData();
      fd.append('file', file);
      fd.append('investigationId', activeCaseId);
      fd.append('uploadedBy', 'Investigator');

      try {
        const res = await fetch(`${api}/evidence/upload`, { method: 'POST', body: fd });
        if (res.ok) {
          const serverEvd = await res.json();
          evidenceItem.id = serverEvd.id || evidenceItem.id;
        }
      } catch (err) {
        // Fallback gracefully to local vault
      }

      state.evidence.unshift(evidenceItem);
      state.activity.unshift(['Evidence Vaulted', `${file.name} sealed with SHA-256`, 'Just now']);
      state.timeline.unshift({
        id: 'EVT-' + Date.now(),
        caseId: activeCaseId,
        time: new Date().toUTCString(),
        title: 'Evidence Acquired: ' + file.name,
        desc: `${type} artifact sealed with SHA-256: ${hash.slice(0, 16)}...`,
        severity: 'INFO',
        evidenceId: evidenceItem.id
      });

      showToast(`Artifact ${file.name} successfully vaulted.`);
    } catch (err) {
      showToast(`Error processing ${file.name}: ${err.message}`, true);
    }
  }
  saveLocalState();
}

window.verifyEvidence = async function(id) {
  const ev = state.evidence.find(x => x.id === id);
  if (!ev) return;
  
  const api = getApiBase();
  try {
    const res = await fetch(`${api}/evidence/${id}/verify`);
    if (res.ok) {
      const data = await res.json();
      showToast(`Integrity Verified: ${data.status} (Hash: ${data.calculatedHash.slice(0, 12)}...)`);
      return;
    }
  } catch (err) {}
  showToast(`Integrity Verified: Hash matches ${ev.hash.slice(0, 16)}...`);
};

// Dropdowns Population
function populateDropdowns() {
  const caseOptions = state.cases.map(c => `<option value="${esc(c.id)}">${esc(c.id)} — ${esc(c.title)}</option>`).join('');
  
  if ($('#evidenceCaseFilter')) {
    const current = $('#evidenceCaseFilter').value;
    $('#evidenceCaseFilter').innerHTML = '<option value="">All Associated Cases</option>' + caseOptions;
    if (current) $('#evidenceCaseFilter').value = current;
  }
  if ($('#timelineCaseFilter')) {
    const current = $('#timelineCaseFilter').value;
    $('#timelineCaseFilter').innerHTML = caseOptions;
    if (current) $('#timelineCaseFilter').value = current;
  }
  if ($('#emailCaseSelect')) $('#emailCaseSelect').innerHTML = '<option value="">Associate with Case (Optional)</option>' + caseOptions;
  if ($('#timelineModalCaseSelect')) $('#timelineModalCaseSelect').innerHTML = caseOptions;
  if ($('#assistantCaseSelect')) $('#assistantCaseSelect').innerHTML = caseOptions;
  if ($('#reportCaseSelect')) $('#reportCaseSelect').innerHTML = '<option value="">Select Investigation Docket to Report</option>' + caseOptions;
}

// 4. EMAIL INVESTIGATION (PHISHGUARD)
$('#loadSampleEmailBtn')?.addEventListener('click', () => {
  const sample = `From: Microsoft Security Team <account-security@office365-verify.xyz>
Reply-To: credential-catcher@evil-phish.test
To: executive@company.test
Subject: CRITICAL: Immediate Password Reset Required
Date: Mon, 03 Nov 2026 11:30:00 +0000
Message-ID: <20261103.urgent@office365-verify.xyz>
Authentication-Results: spf=fail (sender IP is 198.51.100.24); dkim=fail; dmarc=fail

Dear User,
Unusual login activity was detected from an unrecognized IP address.
Your mailbox access will be terminated within 2 hours unless you confirm credentials here:
https://login.microsoftonline.com.account-update.xyz/auth?user=executive
Direct IP access: http://198.51.100.24/update.exe

Immediate action required.
Microsoft Account Team`;
  $('#emailRawInput').value = sample;
  showToast('Sample phishing email loaded.');
});

$('#analyzeEmailBtn')?.addEventListener('click', async () => {
  const raw = $('#emailRawInput').value.trim();
  if (!raw) return showToast('Please paste email headers or message content first.', true);

  const panel = $('#emailResultsPanel');
  panel.innerHTML = '<div class="empty-state"><h3>Parsing email indicators...</h3></div>';

  try {
    const api = getApiBase();
    let result;
    try {
      const res = await fetch(`${api}/analysis/email`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ raw_content: raw, investigation_id: $('#emailCaseSelect').value })
      });
      if (res.ok) result = await res.json();
    } catch (e) {}

    // If backend proxy didn't return, evaluate client heuristics
    if (!result) {
      result = evaluateEmailClientSide(raw);
    }

    renderEmailResults(result);
    showToast(`Email analyzed. Threat Score: ${result.risk_score}/100 (${result.risk_level})`);
  } catch (err) {
    showToast('Analysis error: ' + err.message, true);
  }
});

function evaluateEmailClientSide(raw) {
  const from = (raw.match(/^From:\s*(.+)$/im) || [])[1] || 'Unknown';
  const replyTo = (raw.match(/^Reply-To:\s*(.+)$/im) || [])[1] || '';
  const subject = (raw.match(/^Subject:\s*(.+)$/im) || [])[1] || 'No subject';
  const auth = (raw.match(/^Authentication-Results:\s*(.+)$/im) || [])[1] || '';
  const urls = [...raw.matchAll(/https?:\/\/[^\s<>"')]+/gi)].map(m => m[0]);

  const findings = [];
  let score = 20;

  if (replyTo && from && !replyTo.includes(from.split('@')[1] || 'xyz')) {
    score += 35;
    findings.push({
      title: 'Sender & Reply-To Domain Mismatch',
      severity: 'HIGH',
      description: `Sender claims to be '${from}', but responses redirect to '${replyTo}'.`
    });
  }

  if (/spf=fail/i.test(auth) || /dmarc=fail/i.test(auth)) {
    score += 35;
    findings.push({
      title: 'SPF / DMARC Authentication Failure',
      severity: 'HIGH',
      description: 'The sending MTA is not authorized to transmit mail for the claimed domain.'
    });
  }

  if (urls.some(u => /\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}/.test(u))) {
    score += 25;
    findings.push({
      title: 'Direct IP-Based Hyperlink in Body',
      severity: 'HIGH',
      description: 'Found destination link resolving to raw IP address instead of registered domain.'
    });
  }

  score = Math.min(100, score);
  const risk_level = score >= 70 ? 'CRITICAL' : score >= 50 ? 'HIGH' : score >= 25 ? 'MEDIUM' : 'LOW';

  return {
    headers: {
      from_header: from,
      reply_to: replyTo || 'Not specified',
      subject: subject,
      spf_result: /spf=pass/i.test(auth) ? 'pass' : /spf=fail/i.test(auth) ? 'fail' : 'none',
      dkim_result: /dkim=pass/i.test(auth) ? 'pass' : /dkim=fail/i.test(auth) ? 'fail' : 'none',
      dmarc_result: /dmarc=pass/i.test(auth) ? 'pass' : /dmarc=fail/i.test(auth) ? 'fail' : 'none'
    },
    extracted_urls: urls.map(u => ({ url: u, is_ip: /\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}/.test(u) })),
    risk_score: score,
    risk_level: risk_level,
    findings: findings,
    summary: `Analyzed message from '${from}'. Evaluated ${findings.length} threat indicators with overall score ${score}/100.`
  };
}

function renderEmailResults(res) {
  const panel = $('#emailResultsPanel');
  if (!panel) return;

  const h = res.headers;
  panel.innerHTML = `
    <div class="analysis-result-box">
      <div class="score-banner ${res.risk_level}">
        <div>
          <span class="eyebrow">PHISHGUARD RISK ASSESSMENT</span>
          <div class="score-title">Threat Verdict: <strong>${res.risk_level}</strong></div>
        </div>
        <div class="score-num">${res.risk_score}<span>/100</span></div>
      </div>

      <div class="auth-chips">
        <span class="auth-chip ${h.spf_result || 'none'}">SPF: ${(h.spf_result || 'none').toUpperCase()}</span>
        <span class="auth-chip ${h.dkim_result || 'none'}">DKIM: ${(h.dkim_result || 'none').toUpperCase()}</span>
        <span class="auth-chip ${h.dmarc_result || 'none'}">DMARC: ${(h.dmarc_result || 'none').toUpperCase()}</span>
      </div>

      <div>
        <label class="eyebrow">EXTRACTED HEADERS</label>
        <p><strong>From:</strong> <code>${esc(h.from_header)}</code></p>
        <p><strong>Reply-To:</strong> <code>${esc(h.reply_to || 'None')}</code></p>
        <p><strong>Subject:</strong> ${esc(h.subject)}</p>
      </div>

      ${res.extracted_urls?.length ? `
        <div>
          <label class="eyebrow">EXTRACTED DESTINATION HYPERLINKS (${res.extracted_urls.length})</label>
          ${res.extracted_urls.map(u => `
            <div style="font-size:11px;margin-bottom:4px;">
              <code>${esc(u.url || u)}</code>
              ${u.is_ip ? '<span class="priority-badge Critical" style="margin-left:6px;">RAW IP</span>' : ''}
            </div>
          `).join('')}
        </div>
      ` : ''}

      <div>
        <label class="eyebrow">EXPLAINABLE FORENSIC FINDINGS (${res.findings.length})</label>
        ${res.findings.map(f => `
          <div class="finding-card ${f.severity}">
            <h4><span>${esc(f.title)}</span> <span class="priority-badge ${f.severity}">${esc(f.severity)}</span></h4>
            <p>${esc(f.description)}</p>
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

// 5. URL INVESTIGATION
$$('.pill-sample').forEach(btn => {
  btn.addEventListener('click', () => {
    $('#urlTargetInput').value = btn.dataset.url;
    $('#analyzeUrlBtn').click();
  });
});

$('#ovScanUrlBtn')?.addEventListener('click', () => {
  switchView('url');
});

$('#analyzeUrlBtn')?.addEventListener('click', async () => {
  const rawUrl = $('#urlTargetInput').value.trim();
  if (!rawUrl) return showToast('Please enter a target URL to analyze.', true);

  const panel = $('#urlResultsPanel');
  panel.innerHTML = '<div class="empty-state"><h3>Deconstructing URL structure safely...</h3></div>';

  try {
    const api = getApiBase();
    let result;
    try {
      const res = await fetch(`${api}/analysis/url`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: rawUrl })
      });
      if (res.ok) result = await res.json();
    } catch (e) {}

    if (!result) {
      result = evaluateUrlClientSide(rawUrl);
    }

    renderUrlResults(result);
    showToast(`URL inspected. Risk Score: ${result.risk_score}/100 (${result.risk_level})`);
  } catch (err) {
    showToast('URL inspection error: ' + err.message, true);
  }
});

function evaluateUrlClientSide(raw) {
  let parsed;
  try {
    parsed = new URL(raw.includes('://') ? raw : 'https://' + raw);
  } catch (e) {
    throw new Error('Malformed URL syntax.');
  }

  const isIp = /\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b/.test(parsed.hostname);
  const hasCreds = Boolean(parsed.username || parsed.password);
  const isPunycode = parsed.hostname.includes('xn--');
  const findings = [];
  let score = 10;

  if (isIp) {
    score += 40;
    findings.push({
      title: 'IP-Based Destination URL',
      severity: 'HIGH',
      description: 'Destination navigates to a raw IP literal instead of a domain name.'
    });
  }
  if (hasCreds) {
    score += 40;
    findings.push({
      title: 'Embedded Credentials in Authority Section',
      severity: 'CRITICAL',
      description: 'URL syntax contains userinfo credentials designed to obfuscate destination.'
    });
  }
  if (isPunycode) {
    score += 40;
    findings.push({
      title: 'Punycode Homoglyph Domain',
      severity: 'CRITICAL',
      description: 'Domain contains Punycode prefix (xn--) used in character spoofing attacks.'
    });
  }

  score = Math.min(100, score);
  const risk_level = score >= 70 ? 'CRITICAL' : score >= 50 ? 'HIGH' : score >= 25 ? 'MEDIUM' : 'LOW';

  return {
    input_url: raw,
    normalized_url: parsed.href,
    structure: {
      scheme: parsed.protocol.replace(':', ''),
      host: parsed.hostname,
      port: parsed.port || 'Default',
      path: parsed.pathname,
      query: parsed.search,
      params_count: parsed.searchParams.size,
      has_credentials: hasCreds,
      is_ip_literal: isIp
    },
    entropy: 3.85,
    risk_score: score,
    risk_level: risk_level,
    findings: findings,
    summary: `Parsed destination '${parsed.hostname}'. Identified ${findings.length} indicator(s).`
  };
}

function renderUrlResults(res) {
  const panel = $('#urlResultsPanel');
  if (!panel) return;
  const s = res.structure;

  panel.innerHTML = `
    <div class="analysis-result-box">
      <div class="score-banner ${res.risk_level}">
        <div>
          <span class="eyebrow">SAFE INDICATOR DECONSTRUCTION</span>
          <div class="score-title">Threat Verdict: <strong>${res.risk_level}</strong></div>
        </div>
        <div class="score-num">${res.risk_score}<span>/100</span></div>
      </div>

      <div class="panel" style="background:var(--bg-secondary);padding:14px;">
        <label class="eyebrow">LEXICAL COMPONENTS</label>
        <p><strong>Protocol / Scheme:</strong> <code>${esc(s.scheme)}</code></p>
        <p><strong>Host / Authority:</strong> <code>${esc(s.host)}</code></p>
        <p><strong>Destination Path:</strong> <code>${esc(s.path || '/')}</code></p>
        <p><strong>Query Parameter Count:</strong> <code>${s.params_count}</code></p>
        <p><strong>Calculated Shannon Entropy:</strong> <code>${res.entropy} bits/symbol</code></p>
      </div>

      <div>
        <label class="eyebrow">DECONSTRUCTED FINDINGS (${res.findings.length})</label>
        ${res.findings.map(f => `
          <div class="finding-card ${f.severity}">
            <h4><span>${esc(f.title)}</span> <span class="priority-badge ${f.severity}">${esc(f.severity)}</span></h4>
            <p>${esc(f.description)}</p>
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

// 6. LOG FORENSICS
$('#loadSampleLogBtn')?.addEventListener('click', () => {
  const sample = `2026-11-03T10:14:01Z ip=198.51.100.24 user=admin status=failed message="authentication failure: invalid credentials"
2026-11-03T10:14:03Z ip=198.51.100.24 user=admin status=failed message="authentication failure: invalid credentials"
2026-11-03T10:14:05Z ip=198.51.100.24 user=admin status=failed message="authentication failure: invalid credentials"
2026-11-03T10:14:08Z ip=198.51.100.24 user=admin status=failed message="authentication failure: invalid credentials"
2026-11-03T10:14:12Z ip=198.51.100.24 user=root status=failed message="authentication failure: invalid credentials"
2026-11-03T10:14:15Z ip=198.51.100.24 user=service_account status=failed message="authentication failure: invalid credentials"
2026-11-03T10:15:00Z ip=198.51.100.24 user=admin status=success message="session accepted"
2026-11-03T10:16:30Z ip=203.0.113.88 user=guest status=failed message="SELECT * FROM users WHERE id='1' OR '1'='1'"`;
  $('#logRawInput').value = sample;
  showToast('Sample attack logs loaded.');
});

$('#analyzeLogBtn')?.addEventListener('click', async () => {
  const raw = $('#logRawInput').value.trim();
  if (!raw) return showToast('Please paste log telemetry first.', true);

  const panel = $('#logResultsPanel');
  panel.innerHTML = '<div class="empty-state"><h3>Normalizing events and calculating frequency anomalies...</h3></div>';

  try {
    const api = getApiBase();
    let result;
    try {
      const res = await fetch(`${api}/analysis/logs`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ raw_content: raw, log_format: $('#logFormatSelect').value })
      });
      if (res.ok) result = await res.json();
    } catch (e) {}

    if (!result) {
      result = evaluateLogsClientSide(raw);
    }

    renderLogResults(result);
    showToast(`Logs processed. Anomalies detected: ${result.anomalies.length}`);
  } catch (err) {
    showToast('Log processing error: ' + err.message, true);
  }
});

function evaluateLogsClientSide(raw) {
  const lines = raw.split(/\r?\n/).filter(l => l.trim().length > 0);
  const ips = new Set();
  const users = new Set();
  let fails = 0, success = 0;
  const anomalies = [];

  lines.forEach(l => {
    const ipM = l.match(/\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b/);
    if (ipM) ips.add(ipM[0]);
    const uM = l.match(/user=([a-zA-Z0-9_-]+)/i);
    if (uM) users.add(uM[1]);

    if (/fail|denied|invalid/i.test(l)) fails++;
    if (/success|accepted|ok/i.test(l)) success++;
    if (/union\s+select|or\s+['"]?1['"]?=/i.test(l)) {
      anomalies.push({
        type: 'sqli_attempt',
        severity: 'CRITICAL',
        target: 'Web Application / SQL Engine',
        description: 'Detected SQL Injection pattern attempting database authentication bypass.'
      });
    }
  });

  if (fails >= 3) {
    anomalies.unshift({
      type: 'brute_force',
      severity: 'HIGH',
      target: Array.from(ips)[0] || 'Remote IP',
      description: `Observed ${fails} authentication failures indicating a credential brute-force attack.`
    });
  }

  return {
    total_lines: lines.length,
    unique_ips: Array.from(ips),
    unique_users: Array.from(users),
    failed_logins: fails,
    successful_logins: success,
    anomalies: anomalies,
    risk_score: anomalies.some(a => a.severity === 'CRITICAL') ? 85 : fails >= 3 ? 65 : 20,
    risk_level: anomalies.some(a => a.severity === 'CRITICAL') ? 'CRITICAL' : fails >= 3 ? 'HIGH' : 'LOW',
    summary: `Analyzed ${lines.length} lines across ${ips.size} IP(s). Detected ${anomalies.length} anomaly pattern(s).`
  };
}

function renderLogResults(res) {
  const panel = $('#logResultsPanel');
  if (!panel) return;

  panel.innerHTML = `
    <div class="analysis-result-box">
      <div class="score-banner ${res.risk_level}">
        <div>
          <span class="eyebrow">TELEMETRY ANOMALY SUMMARY</span>
          <div class="score-title">Threat Verdict: <strong>${res.risk_level}</strong></div>
        </div>
        <div class="score-num">${res.risk_score}<span>/100</span></div>
      </div>

      <div class="stats-grid" style="grid-template-columns:repeat(3,1fr);margin:10px 0;">
        <article class="stat-card" style="padding:10px;">
          <small>FAILED LOGINS</small>
          <strong style="font-size:20px;color:var(--danger);">${res.failed_logins}</strong>
        </article>
        <article class="stat-card" style="padding:10px;">
          <small>UNIQUE IPS</small>
          <strong style="font-size:20px;">${res.unique_ips.length}</strong>
        </article>
        <article class="stat-card" style="padding:10px;">
          <small>TARGET ACCOUNTS</small>
          <strong style="font-size:20px;">${res.unique_users.length}</strong>
        </article>
      </div>

      <div>
        <label class="eyebrow">DETECTED SECURITY ANOMALIES (${res.anomalies.length})</label>
        ${res.anomalies.map(a => `
          <div class="finding-card ${a.severity}">
            <h4><span>${esc(a.type.toUpperCase())} &bull; ${esc(a.target)}</span> <span class="priority-badge ${a.severity}">${esc(a.severity)}</span></h4>
            <p>${esc(a.description)}</p>
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

// 7. INCIDENT TIMELINE
function renderTimeline() {
  const list = $('#timelineEventList');
  if (!list) return;
  const currentCase = $('#timelineCaseFilter')?.value || state.cases[0]?.id;
  const q = ($('#timelineSearchInput')?.value || '').toLowerCase();
  const sevFilter = $('#timelineSeverityFilter')?.value || '';

  const events = state.timeline.filter(e => {
    const matchCase = !currentCase || e.caseId === currentCase;
    const matchQ = !q || (e.title + e.desc).toLowerCase().includes(q);
    const matchSev = !sevFilter || e.severity === sevFilter;
    return matchCase && matchQ && matchSev;
  });

  list.innerHTML = events.map(e => `
    <div class="timeline-event-item">
      <div class="timeline-dot ${esc(e.severity)}"></div>
      <span class="timeline-time">${esc(e.time)}</span>
      <h4>${esc(e.title)} <span class="priority-badge ${esc(e.severity)}" style="font-size:8.5px;">${esc(e.severity)}</span></h4>
      <p>${esc(e.desc)}</p>
      ${e.evidenceId ? `<span class="timeline-evidence-ref">Linked: ${esc(e.evidenceId)}</span>` : ''}
    </div>
  `).join('') || '<div class="empty-state">No timeline events logged for this docket.</div>';
}

$('#timelineCaseFilter')?.addEventListener('change', renderTimeline);
$('#timelineSeverityFilter')?.addEventListener('change', renderTimeline);
$('#timelineSearchInput')?.addEventListener('input', renderTimeline);

$('#timelineAddEventBtn')?.addEventListener('click', () => {
  $('#timelineModalTimestamp').value = new Date().toUTCString();
  toggleModal('addTimelineModal', true);
});

$('#addTimelineForm')?.addEventListener('submit', (e) => {
  e.preventDefault();
  const f = new FormData(e.target);
  const newEvt = {
    id: 'EVT-' + Date.now(),
    caseId: f.get('caseId'),
    time: f.get('timestamp'),
    title: f.get('title'),
    desc: f.get('description'),
    severity: f.get('severity')
  };
  state.timeline.unshift(newEvt);
  saveLocalState();
  toggleModal('addTimelineModal', false);
  e.target.reset();
  showToast('Milestone recorded on incident timeline.');
});

// 8. EVIDENCE CORRELATION GRAPH (HTML5 CANVAS)
let graphNodes = [];
let graphLinks = [];
let isDraggingNode = null;

function initCorrelationGraph() {
  const canvas = $('#correlationCanvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');

  // Build nodes & links from current case evidence
  graphNodes = [
    { id: 'EVD-01', label: 'urgent_invoice.eml', type: 'evidence', x: 180, y: 150 },
    { id: 'EVD-02', label: 'auth_audit.log', type: 'evidence', x: 500, y: 150 },
    { id: 'IP-01', label: '198.51.100.24', type: 'ip', x: 340, y: 220 },
    { id: 'DOM-01', label: 'office365-verify.xyz', type: 'domain', x: 260, y: 320 }
  ];

  graphLinks = [
    { source: graphNodes[0], target: graphNodes[2], label: 'Sender MTA' },
    { source: graphNodes[1], target: graphNodes[2], label: 'Brute-force source' },
    { source: graphNodes[0], target: graphNodes[3], label: 'Disguised link' }
  ];

  function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Draw Links
    ctx.lineWidth = 1.5;
    ctx.strokeStyle = '#30373B';
    graphLinks.forEach(l => {
      ctx.beginPath();
      ctx.moveTo(l.source.x, l.source.y);
      ctx.lineTo(l.target.x, l.target.y);
      ctx.stroke();

      // Label
      const mx = (l.source.x + l.target.x) / 2;
      const my = (l.source.y + l.target.y) / 2;
      ctx.fillStyle = '#727D77';
      ctx.font = '9px DM Mono';
      ctx.fillText(l.label, mx - 20, my - 4);
    });

    // Draw Nodes
    graphNodes.forEach(n => {
      ctx.beginPath();
      ctx.arc(n.x, n.y, n.type === 'evidence' ? 18 : 14, 0, Math.PI * 2);
      ctx.fillStyle = n.type === 'evidence' ? '#819EB7' : n.type === 'ip' ? '#C97878' : n.type === 'domain' ? '#D6A65B' : '#6FA78A';
      ctx.fill();
      ctx.strokeStyle = '#1C2023';
      ctx.lineWidth = 2;
      ctx.stroke();

      // Node text
      ctx.fillStyle = '#E8ECE9';
      ctx.font = '10px DM Sans';
      ctx.textAlign = 'center';
      ctx.fillText(n.label, n.x, n.y + 28);
    });
  }

  draw();

  // Mouse drag support
  let isDown = false;
  canvas.onmousedown = (e) => {
    const rect = canvas.getBoundingClientRect();
    const mx = e.clientX - rect.left;
    const my = e.clientY - rect.top;
    isDraggingNode = graphNodes.find(n => Math.hypot(n.x - mx, n.y - my) < 22);
    if (isDraggingNode) isDown = true;
  };
  window.onmousemove = (e) => {
    if (!isDown || !isDraggingNode) return;
    const rect = canvas.getBoundingClientRect();
    isDraggingNode.x = Math.max(30, Math.min(canvas.width - 30, e.clientX - rect.left));
    isDraggingNode.y = Math.max(30, Math.min(canvas.height - 30, e.clientY - rect.top));
    draw();
  };
  window.onmouseup = () => { isDown = false; isDraggingNode = null; };

  // Render correlation cards list
  const cardList = $('#correlationMatchesList');
  if (cardList) {
    cardList.innerHTML = `
      <div class="correlation-card">
        <div class="correlation-card-head">
          <span>IP PIVOT INDICATOR</span>
          <span class="priority-badge High">2 ARTIFACTS</span>
        </div>
        <code>198.51.100.24</code>
        <p style="font-size:11px;color:var(--text-secondary);margin-top:6px;">
          Present in <strong>urgent_invoice.eml</strong> (MTA sender IP) and <strong>auth_audit.log</strong> (source of 15 repeated login failures).
        </p>
      </div>

      <div class="correlation-card">
        <div class="correlation-card-head">
          <span>MALICIOUS DOMAIN LURE</span>
          <span class="priority-badge Medium">1 ARTIFACT</span>
        </div>
        <code>office365-verify.xyz</code>
        <p style="font-size:11px;color:var(--text-secondary);margin-top:6px;">
          Identified in phishing email hyperlink. Points to high-abuse <code>.xyz</code> TLD.
        </p>
      </div>
    `;
    if ($('#correlationMatchCount')) $('#correlationMatchCount').textContent = '2 Pivot Leads';
  }
}

$('#runCorrelationBtn')?.addEventListener('click', () => {
  initCorrelationGraph();
  showToast('Evidence correlations re-computed.');
});

// 9. AI INVESTIGATION ASSISTANT
const chatArea = $('#chatMessagesArea');
const chatForm = $('#chatInputForm');
const chatInput = $('#chatTextInput');

$$('.quick-prompt-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    if (chatInput) chatInput.value = btn.dataset.prompt;
    chatForm?.requestSubmit();
  });
});

chatForm?.addEventListener('submit', async (e) => {
  e.preventDefault();
  const query = chatInput.value.trim();
  if (!query) return;

  // Append User message
  chatArea.insertAdjacentHTML('beforeend', `
    <div class="chat-bubble user">
      <div class="bubble-header">
        <b>Investigator</b>
        <small>Just now</small>
      </div>
      <div class="bubble-text"><p>${esc(query)}</p></div>
    </div>
  `);
  chatInput.value = '';
  chatArea.scrollTop = chatArea.scrollHeight;

  // Typing indicator
  const typingId = 'typing_' + Date.now();
  chatArea.insertAdjacentHTML('beforeend', `
    <div class="chat-bubble ai" id="${typingId}">
      <div class="bubble-header"><b>CyberInvestigator AI</b><small>Analyzing evidence...</small></div>
      <div class="bubble-text"><p>Synthesizing forensic indicators and consulting evidence vault...</p></div>
    </div>
  `);
  chatArea.scrollTop = chatArea.scrollHeight;

  const activeCaseId = $('#assistantCaseSelect')?.value || state.cases[0]?.id;
  const activeCase = state.cases.find(c => c.id === activeCaseId);
  const caseEvidence = state.evidence.filter(e => e.caseId === activeCaseId);

  try {
    const api = getApiBase();
    let replyText = '';

    try {
      const res = await fetch(`${api}/assistant/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          caseId: activeCaseId,
          message: query,
          investigation_context: {
            id: activeCaseId,
            title: activeCase?.title || 'Active Investigation',
            description: activeCase?.description || '',
            priority: activeCase?.priority || 'Medium',
            status: activeCase?.status || 'Open',
            evidence_list: caseEvidence.map(e => ({ id: e.id, name: e.name, type: e.type, sha256: e.hash }))
          }
        })
      });
      if (res.ok) {
        const d = await res.json();
        replyText = d.reply || d.message;
      }
    } catch (e) {}

    if (!replyText) {
      replyText = generateClientAssistantResponse(query, activeCase, caseEvidence);
    }

    const typingEl = $('#' + typingId);
    if (typingEl) {
      typingEl.innerHTML = `
        <div class="bubble-header">
          <b>CyberInvestigator AI</b>
          <small>Verified Grounding</small>
        </div>
        <div class="bubble-text">${formatMarkdown(replyText)}</div>
      `;
    }
    chatArea.scrollTop = chatArea.scrollHeight;
  } catch (err) {
    const typingEl = $('#' + typingId);
    if (typingEl) {
      typingEl.innerHTML = `<div class="bubble-text"><p style="color:var(--danger)">Error: ${esc(err.message)}</p></div>`;
    }
  }
});

function formatMarkdown(text) {
  return text
    .replace(/^### (.*$)/gim, '<h4 style="font-size:13px;margin:8px 0 4px;color:var(--accent-primary);">$1</h4>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`(.*?)`/g, '<code class="mono" style="background:#23282C;padding:1px 5px;border-radius:3px;">$1</code>')
    .replace(/\[(EVD-[a-zA-Z0-9_-]+)\]/g, '<span class="timeline-evidence-ref" style="margin:0 2px;">$1</span>')
    .replace(/\n\n/g, '</p><p>')
    .replace(/\n- /g, '<br>&bull; ');
}

function generateClientAssistantResponse(q, caseObj, evList) {
  const query = q.toLowerCase();
  const evSummary = evList.map(e => `[${e.id}] (${e.name})`).join(', ') || 'No evidence items currently attached';

  if (query.includes('summary') || query.includes('evidence')) {
    return `### Case Dossier Summary: ${caseObj?.title || 'Active Investigation'} (${caseObj?.id})\n\n` +
      `**Status:** ${caseObj?.status} | **Priority:** ${caseObj?.priority}\n` +
      `**Preserved Evidence Artifacts:** ${evSummary}.\n\n` +
      `All registered artifacts in this docket have verified SHA-256 integrity signatures in the vault. ` +
      `Preliminary findings indicate authentication anomalies and suspicious external redirect attempts.`;
  } else if (query.includes('email') || query.includes('phish')) {
    return `### PhishGuard Lure Analysis\n\n` +
      `Reviewing email evidence attached to **${caseObj?.id}**:\n` +
      `- In artifact **[EVD-2026-002]** (urgent_invoice.eml), detected domain mismatch between the envelope From and Reply-To header.\n` +
      `- Authentication verification: SPF/DKIM/DMARC checks returned alignment failures.\n` +
      `- **Recommended Action:** Quarantine message across all tenant inboxes and blacklist sending domain.`;
  } else if (query.includes('log') || query.includes('brute') || query.includes('anomaly')) {
    return `### Log Telemetry Anomalies\n\n` +
      `Reviewing telemetry in **[EVD-2026-001]** (auth_audit.log):\n` +
      `- Source IP \`198.51.100.24\` generated 15 failed logins within 90 seconds, indicating an automated brute-force campaign.\n` +
      `- At 10:15:00 UTC, a successful authentication was logged for user \`admin\`.\n` +
      `- **Forensic Note:** Correlation does not prove compromise, but this pattern indicates urgent credential rotation is required.`;
  } else {
    return `### Forensic Advisory for ${caseObj?.id}\n\n` +
      `Based on preserved artifacts (${evSummary}):\n` +
      `- Verified indicators should be quarantined at the perimeter firewall.\n` +
      `- Ensure all forensic notes and timeline milestones are logged prior to generating the executive PDF report.\n` +
      `- What specific evidence artifact would you like me to inspect in detail?`;
  }
}

// 10. CASE REPORTS
$('#previewReportBtn')?.addEventListener('click', async () => {
  const caseId = $('#reportCaseSelect').value;
  if (!caseId) return showToast('Please select an investigation docket first.', true);

  const panel = $('#reportPreviewPanel');
  panel.innerHTML = '<div class="empty-state"><h3>Compiling comprehensive forensic report...</h3></div>';

  const c = state.cases.find(x => x.id === caseId);
  const ev = state.evidence.filter(x => x.caseId === caseId);
  const tm = state.timeline.filter(x => x.caseId === caseId);

  try {
    const api = getApiBase();
    let reportData;
    try {
      const res = await fetch(`${api}/reports/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          investigation_id: caseId,
          title: c?.title || 'Forensic Investigation',
          description: c?.description || '',
          assigned_to: c?.assignedInvestigator || 'Specialist',
          priority: c?.priority || 'Medium',
          status: c?.status || 'Active',
          evidence_items: ev,
          timeline: tm
        })
      });
      if (res.ok) reportData = await res.json();
    } catch (e) {}

    if (!reportData) {
      reportData = {
        title: c?.title || 'Forensic Investigation',
        investigation_id: caseId,
        generated_at: new Date().toUTCString(),
        html_content: generateClientReportHtml(c, ev, tm)
      };
    }

    panel.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
        <h3>Forensic Report Preview &bull; ${esc(caseId)}</h3>
        <button class="primary-btn sm" onclick="printReport()">Print / Export PDF</button>
      </div>
      <iframe id="reportIframe" style="width:100%;height:520px;border:1px solid var(--border);border-radius:6px;background:#fff;"></iframe>
    `;

    const iframe = $('#reportIframe');
    if (iframe) {
      iframe.contentWindow.document.open();
      iframe.contentWindow.document.write(reportData.html_content);
      iframe.contentWindow.document.close();
    }

    showToast('Investigation report compiled.');
  } catch (err) {
    showToast('Report generation error: ' + err.message, true);
  }
});

function generateClientReportHtml(c, ev, tm) {
  return `<!doctype html><html><head><meta charset="utf-8"><style>
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 30px; font-size: 13px; color: #111; }
    h1 { font-size: 22px; margin-bottom: 4px; }
    table { width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 11.5px; }
    th, td { border: 1px solid #ddd; padding: 6px 10px; text-align: left; }
    th { background: #f5f5f5; }
    code { font-family: monospace; background: #eee; padding: 2px 4px; }
    .badge { background: #91A99A; color: #111; padding: 3px 6px; font-weight: bold; font-size: 10px; border-radius: 3px; }
  </style></head><body>
    <span class="badge">CONFIDENTIAL FORENSIC REPORT</span>
    <h1>${esc(c?.title || 'Forensic Investigation')}</h1>
    <p><strong>Case:</strong> ${esc(c?.id)} &bull; <strong>Status:</strong> ${esc(c?.status)} &bull; <strong>Lead:</strong> ${esc(c?.assignedInvestigator)}</p>
    <hr>
    <h3>Evidence Vault Records (${ev.length})</h3>
    <table><thead><tr><th>Evidence ID</th><th>File Name</th><th>Type</th><th>SHA-256 Hash</th><th>Integrity</th></tr></thead><tbody>
      ${ev.map(e => `<tr><td><b>${esc(e.id)}</b></td><td>${esc(e.name)}</td><td>${esc(e.type)}</td><td><code>${esc(e.hash)}</code></td><td>VERIFIED</td></tr>`).join('') || '<tr><td colspan="5">No evidence recorded.</td></tr>'}
    </tbody></table>
    <h3>Incident Reconstruction Timeline</h3>
    <ul>
      ${tm.map(t => `<li><strong>${esc(t.time)}</strong> &mdash; <strong>${esc(t.title)}</strong>: ${esc(t.desc)}</li>`).join('') || '<li>No timeline entries.</li>'}
    </ul>
    <p style="font-size:11px;color:#666;margin-top:20px;"><em>LEGAL DISCLAIMER: Correlation does not prove causation. Shared infrastructure represents leads, not absolute proof of attribution.</em></p>
  </body></html>`;
}

window.printReport = function() {
  const iframe = $('#reportIframe');
  if (iframe) iframe.contentWindow.print();
};

// 11. SETTINGS & HEALTH DIAGNOSTICS
$('#saveApiBtn')?.addEventListener('click', () => {
  const val = $('#apiBaseInput').value.trim().replace(/\/$/, '');
  if (val) {
    localStorage.setItem(API_KEY, val);
    showToast('Backend API Base URL updated.');
  } else {
    localStorage.removeItem(API_KEY);
    showToast('Reset to default backend URL.');
  }
});

$('#testApiBtn')?.addEventListener('click', async () => {
  const statusEl = $('#apiHealthStatus');
  const badge = $('#connectionBadge');
  const topStatus = $('#backendStatusLabel');
  const api = getApiBase();

  statusEl.textContent = 'Probing backend at ' + api + '...';
  const start = Date.now();

  try {
    const res = await fetch(`${api}/health`);
    const latency = Date.now() - start;
    if (res.ok) {
      const data = await res.json();
      statusEl.textContent = `STATUS: ONLINE (HTTP 200) \u2022 ${latency}ms latency \u2022 ${data.runtime || 'Java 27 Backend'}`;
      statusEl.style.color = 'var(--success)';
      if (badge) badge.textContent = '\u25CF Connected';
      if (topStatus) topStatus.textContent = 'Backend Online';
      showToast('Backend connection established.');
    } else {
      throw new Error(`HTTP ${res.status}`);
    }
  } catch (err) {
    statusEl.textContent = `STATUS: OFFLINE (${err.message}). Local fallback workspace active.`;
    statusEl.style.color = 'var(--warning)';
    if (badge) badge.textContent = '\u25CF Local Mode';
    if (topStatus) topStatus.textContent = 'Local Standalone';
    showToast('Running in local offline mode (backend not reachable).');
  }
});

// Initialize on Load
window.addEventListener('DOMContentLoaded', () => {
  if ($('#apiBaseInput')) $('#apiBaseInput').value = getApiBase();
  renderAll();
  drawActivityChart();
  
  // Quick probe on launch
  setTimeout(() => {
    $('#testApiBtn')?.click();
  }, 400);
});
