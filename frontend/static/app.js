const API = '';
let charts = {};
let allDetections = [];
let selectedFile = null;

// ── Navigation ──────────────────────────────────────────────────────────────
document.querySelectorAll('.nav-item').forEach(item => {
  item.addEventListener('click', e => {
    e.preventDefault();
    const page = item.dataset.page;
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    item.classList.add('active');
    document.getElementById('page-' + page).classList.add('active');
    document.getElementById('breadcrumb').textContent = item.querySelector('span').textContent;
    if (page === 'dashboard') loadDashboard();
    if (page === 'detections') loadDetections();
    if (page === 'history') loadHistory();
  });
});

document.getElementById('menuToggle').addEventListener('click', () => {
  document.getElementById('sidebar').classList.toggle('open');
});

// ── Init ─────────────────────────────────────────────────────────────────────
window.addEventListener('DOMContentLoaded', () => {
  loadDashboard();
  loadSamples();
  setupUploadZone();
});

// ── Dashboard ────────────────────────────────────────────────────────────────
async function loadDashboard() {
  try {
    const [stats, detections] = await Promise.all([
      fetch(`${API}/api/stats`).then(r => r.json()),
      fetch(`${API}/api/detections`).then(r => r.json())
    ]);
    updateKPIs(stats);
    renderCharts(stats, detections);
    renderRecentDetections(detections.slice(0, 8));
  } catch (err) {
    showToast('Failed to load dashboard data', 'error');
  }
}

function updateKPIs(stats) {
  animateCount('kpi-total', stats.total);
  animateCount('kpi-high', stats.high);
  animateCount('kpi-medium', stats.medium);
  animateCount('kpi-low', stats.low);
}

function animateCount(id, target) {
  const el = document.getElementById(id);
  let current = 0;
  const step = Math.ceil(target / 30);
  const timer = setInterval(() => {
    current = Math.min(current + step, target);
    el.textContent = current;
    if (current >= target) clearInterval(timer);
  }, 30);
}

function renderCharts(stats, detections) {
  const isDark = true;
  Chart.defaults.color = '#64748b';
  Chart.defaults.borderColor = '#1e2d45';

  // Credential Types Chart
  const typeLabels = stats.by_type.map(t => t.credential_type);
  const typeCounts = stats.by_type.map(t => t.count);
  renderOrUpdate('chartTypes', 'bar', {
    labels: typeLabels.length ? typeLabels : ['No data'],
    datasets: [{
      label: 'Detections',
      data: typeCounts.length ? typeCounts : [0],
      backgroundColor: ['#3b82f6','#a855f7','#f97316','#ef4444','#22c55e','#eab308','#06b6d4','#ec4899','#84cc16','#f43f5e','#8b5cf6','#14b8a6','#fb923c','#64748b','#0ea5e9'],
      borderRadius: 6, borderSkipped: false
    }]
  }, { plugins: { legend: { display: false } }, scales: { x: { grid: { display: false } }, y: { grid: { color: '#1e2d45' }, beginAtZero: true, ticks: { stepSize: 1 } } } });

  // Risk Pie
  renderOrUpdate('chartRisk', 'doughnut', {
    labels: ['High Risk', 'Medium Risk', 'Low Risk'],
    datasets: [{ data: [stats.high, stats.medium, stats.low], backgroundColor: ['#ef4444','#f97316','#22c55e'], borderWidth: 0, hoverOffset: 8 }]
  }, { plugins: { legend: { position: 'bottom', labels: { padding: 16, usePointStyle: true } } }, cutout: '65%' });

  // Layer Performance
  const regexHits = detections.filter(d => d.regex_hit).length;
  const nerHits = detections.filter(d => d.ner_hit).length;
  const llmHits = detections.filter(d => d.llm_hit).length;
  renderOrUpdate('chartLayers', 'bar', {
    labels: ['Regex Layer', 'NER Layer', 'LLM Layer'],
    datasets: [{
      label: 'Detections',
      data: [regexHits, nerHits, llmHits],
      backgroundColor: ['rgba(59,130,246,0.8)', 'rgba(249,115,22,0.8)', 'rgba(168,85,247,0.8)'],
      borderRadius: 8, borderSkipped: false
    }]
  }, { plugins: { legend: { display: false } }, scales: { x: { grid: { display: false } }, y: { grid: { color: '#1e2d45' }, beginAtZero: true, ticks: { stepSize: 1 } } } });

  // Files Chart
  const fileLabels = stats.by_file.map(f => f.source_file);
  const fileCounts = stats.by_file.map(f => f.count);
  renderOrUpdate('chartFiles', 'bar', {
    labels: fileLabels.length ? fileLabels : ['No data'],
    datasets: [{
      label: 'Threats',
      data: fileCounts.length ? fileCounts : [0],
      backgroundColor: 'rgba(239,68,68,0.7)',
      borderRadius: 6, borderSkipped: false
    }]
  }, { plugins: { legend: { display: false } }, indexAxis: 'y', scales: { x: { grid: { color: '#1e2d45' }, beginAtZero: true, ticks: { stepSize: 1 } }, y: { grid: { display: false } } } });
}

function renderOrUpdate(id, type, data, options) {
  const ctx = document.getElementById(id);
  if (!ctx) return;
  if (charts[id]) { charts[id].destroy(); }
  charts[id] = new Chart(ctx, { type, data, options: { responsive: true, maintainAspectRatio: false, ...options } });
}

function renderRecentDetections(detections) {
  const container = document.getElementById('recent-detections-list');
  document.getElementById('recent-count').textContent = `${detections.length} threats`;
  if (!detections.length) {
    container.innerHTML = `<div class="recent-empty"><i class="fas fa-shield-check"></i>No threats detected yet. Run a scan to get started.</div>`;
    return;
  }
  container.innerHTML = detections.map(d => `
    <div class="recent-item">
      <div class="recent-risk ${d.risk_level === 'HIGH' ? 'risk-high' : d.risk_level === 'MEDIUM' ? 'risk-medium' : 'risk-low'}"></div>
      <div class="recent-file"><i class="fas fa-file-code" style="color:var(--text3);margin-right:6px;font-size:11px"></i>${d.source_file}</div>
      <span class="recent-type">${d.credential_type}</span>
      <span class="recent-line">Line ${d.line_no}</span>
      <div class="recent-score ${d.risk_level === 'HIGH' ? 'score-high' : d.risk_level === 'MEDIUM' ? 'score-medium' : 'score-low'}">${d.risk_score}/100</div>
      <span class="risk-badge ${d.risk_level}">${d.risk_level}</span>
    </div>`).join('');
}

// ── Samples ───────────────────────────────────────────────────────────────────
async function loadSamples() {
  try {
    const samples = await fetch(`${API}/api/samples`).then(r => r.json());
    const icons = { 'config.py': 'fa-python', 'pipeline.log': 'fa-gears', 'cloudtrail_audit.json': 'fa-cloud', '.env.production': 'fa-lock' };
    const types = { 'config.py': 'Python Config', 'pipeline.log': 'CI/CD Log', 'cloudtrail_audit.json': 'Cloud Audit Log', '.env.production': 'Env File' };
    document.getElementById('sampleGrid').innerHTML = samples.map(s => `
      <button class="sample-btn" onclick="scanSample('${s}')">
        <div class="sample-btn-name"><i class="fas ${icons[s] || 'fa-file'} "></i>${s}</div>
        <div class="sample-btn-type">${types[s] || 'File'}</div>
      </button>`).join('');
  } catch (err) { console.error(err); }
}

async function scanSample(name) {
  showLoader();
  try {
    const result = await fetch(`${API}/api/scan/sample/${encodeURIComponent(name)}`, { method: 'POST' }).then(r => r.json());
    hideLoader();
    showScanResults(result);
    showToast(`Scanned ${name} — ${result.threats_found} threats found`, result.threats_found > 0 ? 'error' : 'success');
  } catch (err) {
    hideLoader();
    showToast('Scan failed: ' + err.message, 'error');
  }
}

// ── File Upload ───────────────────────────────────────────────────────────────
function setupUploadZone() {
  const zone = document.getElementById('uploadZone');
  const input = document.getElementById('fileInput');

  zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('drag-over'); });
  zone.addEventListener('dragleave', () => zone.classList.remove('drag-over'));
  zone.addEventListener('drop', e => {
    e.preventDefault();
    zone.classList.remove('drag-over');
    const file = e.dataTransfer.files[0];
    if (file) setFile(file);
  });
  zone.addEventListener('click', () => input.click());
  input.addEventListener('change', () => { if (input.files[0]) setFile(input.files[0]); });
}

function setFile(file) {
  selectedFile = file;
  const zone = document.getElementById('uploadZone');
  zone.classList.add('has-file');
  zone.innerHTML = `
    <div class="upload-icon"><i class="fas fa-file-check"></i></div>
    <div class="upload-text"><strong>${file.name}</strong></div>
    <div class="upload-hint">${(file.size / 1024).toFixed(1)} KB — Click to change</div>`;
  document.getElementById('scanBtn').disabled = false;
}

async function scanUploadedFile() {
  if (!selectedFile) return;
  showLoader();
  const formData = new FormData();
  formData.append('file', selectedFile);
  try {
    const result = await fetch(`${API}/api/scan`, { method: 'POST', body: formData }).then(r => r.json());
    hideLoader();
    showScanResults(result);
    showToast(`Scanned ${selectedFile.name} — ${result.threats_found} threats found`, result.threats_found > 0 ? 'error' : 'success');
  } catch (err) {
    hideLoader();
    showToast('Scan failed: ' + err.message, 'error');
  }
}

// ── Scan Results ──────────────────────────────────────────────────────────────
function showScanResults(result) {
  const card = document.getElementById('scanResultCard');
  card.style.display = 'block';
  card.scrollIntoView({ behavior: 'smooth', block: 'start' });

  document.getElementById('scan-result-badge').textContent = `${result.threats_found} threats in ${result.filename}`;

  document.getElementById('scanSummary').innerHTML = `
    <div class="summary-item"><div class="summary-value" style="color:var(--accent)">${result.total_lines}</div><div class="summary-label">Lines Scanned</div></div>
    <div class="summary-item"><div class="summary-value" style="color:var(--text)">${result.threats_found}</div><div class="summary-label">Threats Found</div></div>
    <div class="summary-item"><div class="summary-value" style="color:var(--red)">${result.high}</div><div class="summary-label">High Risk</div></div>
    <div class="summary-item"><div class="summary-value" style="color:var(--orange)">${result.medium}</div><div class="summary-label">Medium Risk</div></div>
    <div class="summary-item"><div class="summary-value" style="color:var(--green)">${result.low}</div><div class="summary-label">Low Risk</div></div>`;

  if (!result.detections.length) {
    document.getElementById('scanResultsTable').innerHTML = `<div class="recent-empty"><i class="fas fa-shield-check"></i>No credentials detected in this file.</div>`;
    return;
  }
  document.getElementById('scanResultsTable').innerHTML = buildDetectionTable(result.detections);
}

function buildDetectionTable(detections) {
  return `<div class="table-wrapper"><table>
    <thead><tr>
      <th>Line</th><th>Credential Type</th><th>Detection Layers</th>
      <th>Risk Score</th><th>Risk Level</th><th>Masked Content</th>
    </tr></thead>
    <tbody>${detections.map(d => `
      <tr>
        <td class="mono">#${d.line_no}</td>
        <td><span class="recent-type">${d.credential_type}</span></td>
        <td>
          <span class="layer-dot ${d.regex_hit ? 'dot-on' : 'dot-off'}" title="Regex"></span>
          <span class="layer-dot ${d.ner_hit ? 'dot-on' : 'dot-off'}" title="NER"></span>
          <span class="layer-dot ${d.llm_hit ? 'dot-on' : 'dot-off'}" title="LLM"></span>
          <span style="font-size:11px;color:var(--text3);margin-left:4px">${[d.regex_hit?'Regex':'',d.ner_hit?'NER':'',d.llm_hit?'LLM':''].filter(Boolean).join(', ')}</span>
        </td>
        <td>
          <div class="score-bar-wrap">
            <div class="score-bar"><div class="score-bar-fill fill-${d.risk_level.toLowerCase()}" style="width:${d.risk_score}%"></div></div>
            <span class="score-num ${d.risk_level === 'HIGH' ? 'score-high' : d.risk_level === 'MEDIUM' ? 'score-medium' : 'score-low'}">${d.risk_score}</span>
          </div>
        </td>
        <td><span class="risk-badge ${d.risk_level}">${d.risk_level}</span></td>
        <td class="mono" style="max-width:280px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${escHtml(d.masked_text)}">${escHtml(d.masked_text)}</td>
      </tr>`).join('')}
    </tbody></table></div>`;
}

// ── Detections Page ───────────────────────────────────────────────────────────
async function loadDetections() {
  const risk = document.getElementById('filterRisk').value;
  let url = `${API}/api/detections`;
  try {
    allDetections = await fetch(url).then(r => r.json());
    filterDetectionsTable();
  } catch (err) { showToast('Failed to load detections', 'error'); }
}

function filterDetectionsTable() {
  const risk = document.getElementById('filterRisk').value;
  const search = document.getElementById('filterSearch').value.toLowerCase();
  let filtered = allDetections;
  if (risk) filtered = filtered.filter(d => d.risk_level === risk);
  if (search) filtered = filtered.filter(d =>
    d.source_file.toLowerCase().includes(search) ||
    d.credential_type.toLowerCase().includes(search) ||
    d.masked_text.toLowerCase().includes(search)
  );
  document.getElementById('detection-count-label').textContent = `${filtered.length} detections`;
  if (!filtered.length) {
    document.getElementById('detectionsTableWrapper').innerHTML = `<div class="recent-empty"><i class="fas fa-filter"></i>No detections match your filters.</div>`;
    return;
  }
  document.getElementById('detectionsTableWrapper').innerHTML = `<table>
    <thead><tr><th>#</th><th>File</th><th>Line</th><th>Type</th><th>Layers</th><th>Score</th><th>Level</th><th>Timestamp</th><th>Masked Content</th></tr></thead>
    <tbody>${filtered.map((d, i) => `
      <tr>
        <td style="color:var(--text3)">${i + 1}</td>
        <td class="mono">${d.source_file}</td>
        <td class="mono">#${d.line_no}</td>
        <td><span class="recent-type">${d.credential_type}</span></td>
        <td>
          <span class="layer-dot ${d.regex_hit ? 'dot-on' : 'dot-off'}"></span>
          <span class="layer-dot ${d.ner_hit ? 'dot-on' : 'dot-off'}"></span>
          <span class="layer-dot ${d.llm_hit ? 'dot-on' : 'dot-off'}"></span>
        </td>
        <td><span class="${d.risk_level === 'HIGH' ? 'score-high' : d.risk_level === 'MEDIUM' ? 'score-medium' : 'score-low'}" style="font-weight:700">${d.risk_score}</span></td>
        <td><span class="risk-badge ${d.risk_level}">${d.risk_level}</span></td>
        <td style="color:var(--text3);font-size:12px">${d.timestamp}</td>
        <td class="mono" style="max-width:240px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${escHtml(d.masked_text)}</td>
      </tr>`).join('')}
    </tbody></table>`;
}

// ── History Page ──────────────────────────────────────────────────────────────
async function loadHistory() {
  try {
    const history = await fetch(`${API}/api/history`).then(r => r.json());
    if (!history.length) {
      document.getElementById('historyTableWrapper').innerHTML = `<div class="recent-empty"><i class="fas fa-clock"></i>No scan history yet.</div>`;
      return;
    }
    document.getElementById('historyTableWrapper').innerHTML = `<table>
      <thead><tr><th>#</th><th>Filename</th><th>File Type</th><th>Lines</th><th>Threats</th><th>High</th><th>Medium</th><th>Low</th><th>Scan Time</th></tr></thead>
      <tbody>${history.map((h, i) => `
        <tr>
          <td style="color:var(--text3)">${i + 1}</td>
          <td class="mono">${h.filename}</td>
          <td><span class="recent-type">${h.file_type}</span></td>
          <td>${h.total_lines}</td>
          <td style="font-weight:700;color:${h.threats_found > 0 ? 'var(--red)' : 'var(--green)'}">${h.threats_found}</td>
          <td style="color:var(--red)">${h.high_risk}</td>
          <td style="color:var(--orange)">${h.medium_risk}</td>
          <td style="color:var(--green)">${h.low_risk}</td>
          <td style="color:var(--text3);font-size:12px">${h.scan_time}</td>
        </tr>`).join('')}
      </tbody></table>`;
  } catch (err) { showToast('Failed to load history', 'error'); }
}

// ── Utilities ─────────────────────────────────────────────────────────────────
async function refreshAll() {
  await loadDashboard();
  showToast('Dashboard refreshed', 'info');
}

async function clearAll() {
  if (!confirm('Clear all detections and scan history?')) return;
  await fetch(`${API}/api/clear`, { method: 'DELETE' });
  await loadDashboard();
  showToast('All data cleared', 'info');
}

function showLoader() {
  document.getElementById('scanLoader').style.display = 'flex';
  const steps = ['ls1', 'ls2', 'ls3', 'ls4'];
  let i = 0;
  steps.forEach(s => document.getElementById(s).className = 'loader-step');
  const interval = setInterval(() => {
    if (i > 0) document.getElementById(steps[i - 1]).className = 'loader-step done';
    if (i < steps.length) { document.getElementById(steps[i]).className = 'loader-step active'; i++; }
    else clearInterval(interval);
  }, 400);
}

function hideLoader() {
  document.getElementById('scanLoader').style.display = 'none';
}

function showToast(msg, type = 'info') {
  const icons = { success: 'fa-circle-check', error: 'fa-circle-xmark', info: 'fa-circle-info' };
  const colors = { success: 'var(--green)', error: 'var(--red)', info: 'var(--accent)' };
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `<i class="fas ${icons[type]}" style="color:${colors[type]}"></i>${msg}`;
  document.getElementById('toastContainer').appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}

function escHtml(str) {
  if (!str) return '';
  return str.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
