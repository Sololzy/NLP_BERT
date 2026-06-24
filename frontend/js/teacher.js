/**
 * Teacher interface — Dashboard + Plagiarism Checker + Submissions + Documents + Summarize/NER.
 */
document.addEventListener('DOMContentLoaded', () => {
  if (!requireAuth('teacher')) return;

  const user = api.getUser();
  document.getElementById('user-initial').textContent = user.full_name.charAt(0).toUpperCase();
  document.getElementById('user-name').textContent = user.full_name;
  document.getElementById('user-role').textContent = 'Teacher';

  // ── Nav tabs ────────────────────────────────────────
  const navItems = document.querySelectorAll('.nav-item[data-page]');
  const pages = document.querySelectorAll('.page-tab');
  navItems.forEach(item => {
    item.addEventListener('click', () => {
      navItems.forEach(n => n.classList.remove('active'));
      item.classList.add('active');
      pages.forEach(p => p.classList.remove('active'));
      document.getElementById('page-' + item.dataset.page).classList.add('active');
    });
  });

  // ── Sub-tabs (Summarize/NER) ─────────────────────────
  const subBtns = document.querySelectorAll('.tab-switcher button[data-subtab]');
  subBtns.forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      subBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const tabId = btn.dataset.subtab;
      document.getElementById('subtab-sum').style.display = tabId === 'sum' ? 'block' : 'none';
      document.getElementById('subtab-ner').style.display = tabId === 'ner' ? 'block' : 'none';
    });
  });

  // ── Dashboard Stats ─────────────────────────────────
  async function loadDashboard() {
    try {
      const stats = await api.get('/api/dashboard/stats');
      document.getElementById('stat-questions').textContent = stats.total_questions;
      document.getElementById('stat-submissions').textContent = stats.total_submissions;
      document.getElementById('stat-plagiarism').textContent = stats.avg_plagiarism_score + '%';
      document.getElementById('stat-students').textContent = stats.total_students;

      const topQ = await api.get('/api/dashboard/top-questions');
      const topList = document.getElementById('top-questions');
      if (topQ.length === 0) {
        topList.innerHTML = '<div class="empty-state"><div class="empty-icon">📊</div><p>No questions yet</p></div>';
      } else {
        topList.innerHTML = topQ.map((q, i) => `
          <div class="flagged-pair" style="animation-delay:${i * 0.05}s">
            <div class="pair-header">
              <span style="color:var(--text-primary);font-weight:500;font-size:0.9rem;">${q.question}</span>
              <span class="badge badge-info">${q.count}× asked</span>
            </div>
            <div style="margin-top:6px">
              <span class="confidence-badge ${q.avg_confidence >= 0.7 ? 'confidence-high' : 'confidence-med'}">
                Avg confidence: ${(q.avg_confidence * 100).toFixed(1)}%
              </span>
            </div>
          </div>
        `).join('');
      }

      const activity = await api.get('/api/dashboard/recent-activity');
      const actList = document.getElementById('recent-activity');
      if (activity.length === 0) {
        actList.innerHTML = '<div class="empty-state"><div class="empty-icon">📋</div><p>No recent activity</p></div>';
      } else {
        actList.innerHTML = activity.map(a => `
          <div style="display:flex;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid var(--border-glass)">
            <span style="font-size:1.2rem">${a.type === 'question' ? '❓' : '📄'}</span>
            <div style="flex:1">
              <div style="font-size:0.85rem;font-weight:500">${a.user}</div>
              <div style="font-size:0.8rem;color:var(--text-muted)">${a.content}</div>
            </div>
            <span style="font-size:0.75rem;color:var(--text-muted)">${new Date(a.timestamp).toLocaleString()}</span>
          </div>
        `).join('');
      }

      // Plagiarism distribution chart logic
      try {
        const subsForChart = await api.get('/api/plagiarism/submissions');
        let safe = 0, warn = 0, danger = 0;
        subsForChart.forEach(s => {
          const score = s.is_checked ? s.plagiarism_score : (s.auto_plagiarism_score || 0);
          if (score > 50) danger++;
          else if (score > 25) warn++;
          else safe++;
        });
        const total = subsForChart.length || 1;
        
        document.getElementById('chart-safe-count').textContent = safe;
        document.getElementById('chart-warn-count').textContent = warn;
        document.getElementById('chart-danger-count').textContent = danger;
        
        document.getElementById('chart-safe-bar').style.width = ((safe / total) * 100) + '%';
        document.getElementById('chart-warn-bar').style.width = ((warn / total) * 100) + '%';
        document.getElementById('chart-danger-bar').style.width = ((danger / total) * 100) + '%';
      } catch (chartErr) {
        console.error('Plagiarism chart loading error:', chartErr);
      }
    } catch (err) { console.error('Dashboard error:', err); }
  }

  // ── Document Management ─────────────────────────────
  const fileInput = document.getElementById('file-input');
  const uploadZone = document.getElementById('upload-zone');
  const uploadBtn = document.getElementById('upload-btn');
  const fileSelected = document.getElementById('file-selected');
  const fileName = document.getElementById('file-name');
  const fileSize = document.getElementById('file-size');
  const fileIcon = document.getElementById('file-icon');
  const docTitleInput = document.getElementById('doc-title');
  let selectedFile = null;

  // Drag & drop handlers
  ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
    uploadZone.addEventListener(eventName, preventDefaults, false);
  });
  function preventDefaults(e) { e.preventDefault(); e.stopPropagation(); }

  ['dragenter', 'dragover'].forEach(eventName => {
    uploadZone.addEventListener(eventName, () => uploadZone.classList.add('drag-over'), false);
  });
  ['dragleave', 'drop'].forEach(eventName => {
    uploadZone.addEventListener(eventName, () => uploadZone.classList.remove('drag-over'), false);
  });

  uploadZone.addEventListener('drop', (e) => {
    const dt = e.dataTransfer;
    if (dt.files && dt.files.length) {
      handleFileSelection(dt.files[0]);
    }
  });

  fileInput.addEventListener('change', (e) => {
    if (e.target.files && e.target.files.length) {
      handleFileSelection(e.target.files[0]);
    }
  });

  function handleFileSelection(file) {
    const ext = file.name.split('.').pop().toLowerCase();
    if (!['txt', 'pdf', 'md', 'text'].includes(ext)) {
      showToast(`Unsupported file type: .${ext}. Only TXT and PDF are supported.`, 'error');
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      showToast('File is too large (max 10MB)', 'error');
      return;
    }
    
    selectedFile = file;
    fileIcon.textContent = ext === 'pdf' ? '📕' : '📝';
    fileName.textContent = file.name;
    fileSize.textContent = (file.size / 1024 / 1024).toFixed(2) + ' MB';
    fileSelected.style.display = 'block';
    
    // Auto-fill title if empty
    if (!docTitleInput.value) {
      let title = file.name.replace(/\.[^/.]+$/, ""); // remove extension
      title = title.replace(/[-_]/g, " "); // replace dashes and underscores
      // Title case
      docTitleInput.value = title.replace(/\w\S*/g, function(txt) { return txt.charAt(0).toUpperCase() + txt.substr(1).toLowerCase(); });
    }
    
    uploadBtn.disabled = false;
  }

  uploadBtn.addEventListener('click', async () => {
    if (!selectedFile) return;
    
    uploadBtn.disabled = true;
    uploadBtn.innerHTML = '<span class="spinner"></span> Uploading...';
    
    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('title', docTitleInput.value.trim());
    
    try {
      const res = await fetch(API_BASE + '/api/documents/upload', {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${api._token}` },
        body: formData
      });
      
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Upload failed');
      
      showToast(data.message, 'success');
      
      // Reset upload form
      selectedFile = null;
      fileInput.value = '';
      docTitleInput.value = '';
      fileSelected.style.display = 'none';
      uploadBtn.innerHTML = '📤 Upload Document';
      
      loadDocuments();
    } catch (err) {
      showToast(err.message, 'error');
      uploadBtn.disabled = false;
      uploadBtn.innerHTML = '📤 Upload Document';
    }
  });

  async function loadDocuments() {
    const list = document.getElementById('documents-list');
    list.innerHTML = '<div class="loading-overlay"><span class="spinner"></span></div>';
    
    try {
      const docs = await api.get('/api/documents/');
      if (docs.length === 0) {
        list.innerHTML = '<div class="empty-state"><p>No documents uploaded yet</p></div>';
        return;
      }
      
      list.innerHTML = docs.map(doc => `
        <div class="doc-card">
          <div class="doc-icon">${doc.filename.toLowerCase().endsWith('.pdf') ? '📕' : '📝'}</div>
          <div class="doc-info">
            <div class="doc-title">${doc.title} ${doc.is_sample ? '<span class="doc-sample-badge">Sample</span>' : ''}</div>
            <div class="doc-meta">${doc.word_count.toLocaleString()} words • ${new Date(doc.created_at).toLocaleDateString()}</div>
          </div>
          ${!doc.is_sample ? `<button class="btn btn-sm btn-danger" onclick="deleteDocument('${doc.id}')" title="Delete Document">🗑️</button>` : ''}
        </div>
      `).join('');
    } catch (err) {
      list.innerHTML = '<p style="color:var(--accent-red)">Failed to load documents</p>';
    }
  }

  window.deleteDocument = async (docId) => {
    if (!confirm('Are you sure you want to delete this context document?')) return;
    try {
      await api.request('DELETE', `/api/documents/${docId}`);
      showToast('Document deleted successfully', 'success');
      loadDocuments();
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  document.getElementById('refresh-docs-btn').addEventListener('click', loadDocuments);

  // ── Submissions Management ──────────────────────────
  async function loadSubmissions() {
    const tbody = document.getElementById('submissions-tbody');
    try {
      const subs = await api.get('/api/plagiarism/submissions');
      if (subs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;color:var(--text-muted);padding:40px">No submissions yet</td></tr>';
        return;
      }
      tbody.innerHTML = subs.map(s => {
        let tStatusBadge;
        if (!s.is_checked) tStatusBadge = '<span class="badge badge-neutral">Pending</span>';
        else if (s.plagiarism_score > 50) tStatusBadge = `<span class="badge badge-danger">${s.plagiarism_score}%</span>`;
        else if (s.plagiarism_score > 25) tStatusBadge = `<span class="badge badge-warning">${s.plagiarism_score}%</span>`;
        else tStatusBadge = `<span class="badge badge-success">${s.plagiarism_score}%</span>`;

        let autoStatusBadge = '<span class="badge badge-neutral">-</span>';
        if (s.auto_plagiarism_score !== null) {
           if (s.auto_plagiarism_score > 50) autoStatusBadge = `<span class="badge badge-danger">${s.auto_plagiarism_score}%</span>`;
           else if (s.auto_plagiarism_score > 25) autoStatusBadge = `<span class="badge badge-warning">${s.auto_plagiarism_score}%</span>`;
           else autoStatusBadge = `<span class="badge badge-success">${s.auto_plagiarism_score}%</span>`;
        }

        return `<tr>
          <td><strong>${s.title}</strong></td>
          <td>${s.student_name}</td>
          <td>${new Date(s.submitted_at).toLocaleDateString()}</td>
          <td>${autoStatusBadge}</td>
          <td>${tStatusBadge}</td>
          <td><button class="btn btn-sm btn-secondary" onclick="viewSubmission(${s.id}, '${s.title.replace(/'/g, "\\'")}')">Check</button></td>
        </tr>`;
      }).join('');
    } catch (err) { tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;color:var(--text-muted)">Failed to load</td></tr>'; }
  }

  window.viewSubmission = async (id, title) => {
    try {
      const subs = await api.get('/api/plagiarism/submissions');
      const sub = subs.find(s => s.id === id);
      if (sub) {
        document.getElementById('plag-target').value = sub.content;
        navItems[1].click(); // Switch to plagiarism tab
        showToast(`Loaded "${title}" — paste reference text in Source panel`, 'info');
      }
    } catch (err) { showToast(err.message, 'error'); }
  };

  // ── Plagiarism Checker ──────────────────────────────
  const plagForm = document.getElementById('plag-form');
  const plagResults = document.getElementById('plag-results');

  plagForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = plagForm.querySelector('button[type="submit"]');
    btn.disabled = true; btn.innerHTML = '<span class="spinner"></span> Analyzing with BERT…';
    plagResults.innerHTML = '<div class="loading-overlay"><span class="spinner"></span><p>BERT is analyzing semantic similarity…</p></div>';

    try {
      const data = await api.post('/api/plagiarism/check', {
        text_source: document.getElementById('plag-source').value.trim(),
        text_target: document.getElementById('plag-target').value.trim(),
        threshold: parseFloat(document.getElementById('plag-threshold').value) || 0.75,
      });
      renderPlagiarismResults(data);
    } catch (err) {
      plagResults.innerHTML = `<div class="empty-state"><div class="empty-icon">⚠️</div><p>${err.message}</p></div>`;
      showToast(err.message, 'error');
    }
    btn.disabled = false; btn.innerHTML = '🔍 Check Plagiarism';
  });

  function renderPlagiarismResults(data) {
    const pct = data.plagiarism_percentage;
    const levelClass = pct >= 50 ? 'high' : pct >= 25 ? 'med' : 'low';
    const levelLabel = pct >= 50 ? 'High Plagiarism Risk' : pct >= 25 ? 'Moderate Similarity' : 'Low Similarity';
    const levelColor = pct >= 50 ? 'var(--accent-red)' : pct >= 25 ? 'var(--accent-yellow)' : 'var(--accent-green)';

    let flaggedHtml = '';
    if (data.flagged_pairs.length > 0) {
      flaggedHtml = data.flagged_pairs.map((pair, i) => {
        const simPct = (pair.similarity * 100).toFixed(1);
        const simClass = pair.similarity >= 0.9 ? 'sim-high' : pair.similarity >= 0.8 ? 'sim-med' : 'sim-low';
        return `
          <div class="flagged-pair" style="animation: slideUp 0.3s ease-out ${i * 0.05}s both">
            <div class="pair-header">
              <span style="font-size:0.85rem;color:var(--text-muted)">Match #${i + 1}</span>
              <span class="sim-badge ${simClass}">${simPct}% similar</span>
            </div>
            <div class="pair-texts">
              <div class="pair-text source"><strong style="font-size:0.75rem;color:var(--accent-green)">SOURCE</strong><br>${pair.sentence_source}</div>
              <div class="pair-text target"><strong style="font-size:0.75rem;color:var(--accent-red)">TARGET</strong><br>${pair.sentence_target}</div>
            </div>
          </div>
        `;
      }).join('');
    } else {
      flaggedHtml = '<div class="empty-state"><div class="empty-icon">✅</div><p>No plagiarism detected above threshold</p></div>';
    }

    plagResults.innerHTML = `
      <div class="plag-results">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px">
          <div>
            <h3 style="margin-bottom:4px">Analysis Results</h3>
            <p style="color:var(--text-muted);font-size:0.85rem">${data.total_sentences_target} sentences analyzed against ${data.total_sentences_source} source sentences</p>
          </div>
          <div style="text-align:right">
            <div style="font-size:2rem;font-weight:800;color:${levelColor}">${pct}%</div>
            <div style="font-size:0.8rem;color:var(--text-muted)">${levelLabel}</div>
          </div>
        </div>
        <div class="plag-score-bar"><div class="plag-score-fill ${levelClass}" style="width:${pct}%"></div></div>
        <div style="display:flex;gap:20px;margin-bottom:24px;flex-wrap:wrap">
          <div style="font-size:0.85rem"><span style="color:var(--text-muted)">Overall Similarity:</span> <strong>${(data.overall_similarity * 100).toFixed(1)}%</strong></div>
          <div style="font-size:0.85rem"><span style="color:var(--text-muted)">Flagged Pairs:</span> <strong>${data.flagged_pairs.length}</strong></div>
          <div style="font-size:0.85rem"><span style="color:var(--text-muted)">Threshold:</span> <strong>${(data.threshold_used * 100)}%</strong></div>
        </div>
        <h3 style="margin-bottom:16px">📋 Flagged Sentences</h3>
        ${flaggedHtml}
      </div>
    `;
  }

  // ── Summarize ───────────────────────────────────────
  const tsumForm = document.getElementById('teacher-summarize-form');
  const tsumBtn = document.getElementById('tsum-btn');
  const tsumResult = document.getElementById('teacher-summary-result');

  tsumForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    tsumBtn.disabled = true;
    tsumBtn.innerHTML = '<span class="spinner"></span> Generating...';
    tsumResult.innerHTML = '<div class="loading-overlay"><span class="spinner"></span><p>Summarizing...</p></div>';
    
    try {
      const data = await api.post('/api/summarize/', {
        text: document.getElementById('tsum-text').value.trim(),
        max_length: parseInt(document.getElementById('tsum-maxlen').value),
        min_length: 40
      });
      
      const compPct = (data.compression_ratio * 100).toFixed(0);
      
      tsumResult.innerHTML = `
        <div class="summary-result">
          <h3 style="margin-bottom:12px; display:flex; justify-content:space-between">
            <span>Generated Summary</span>
            <span style="font-size:0.8rem; color:var(--text-muted); font-weight:normal">Model: ${data.model_used}</span>
          </h3>
          <div class="summary-text">${data.summary}</div>
          
          <div class="summary-stats">
            <div class="summary-stat">
              <div class="stat-num">${data.word_count_original}</div>
              <div class="stat-lab">Original Words</div>
            </div>
            <div class="summary-stat">
              <div class="stat-num" style="color: var(--accent-blue)">${data.word_count_summary}</div>
              <div class="stat-lab">Summary Words</div>
            </div>
            <div class="summary-stat" style="flex: 2">
              <div style="display:flex; justify-content:space-between; align-items:baseline">
                <span class="stat-num">${compPct}%</span>
                <span class="stat-lab">Compression</span>
              </div>
              <div class="compression-bar">
                <div class="compression-fill" style="width: ${Math.min(compPct, 100)}%"></div>
              </div>
            </div>
          </div>
        </div>
      `;
    } catch (err) {
      tsumResult.innerHTML = `<div class="empty-state"><div class="empty-icon">⚠️</div><p>${err.message}</p></div>`;
      showToast(err.message, 'error');
    }
    
    tsumBtn.disabled = false;
    tsumBtn.innerHTML = '📝 Generate Summary';
  });

  // ── NER ─────────────────────────────────────────────
  const tnerForm = document.getElementById('teacher-ner-form');
  const tnerBtn = document.getElementById('tner-btn');
  const tnerResult = document.getElementById('teacher-ner-result');

  tnerForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    tnerBtn.disabled = true;
    tnerBtn.innerHTML = '<span class="spinner"></span> Extracting...';
    tnerResult.innerHTML = '<div class="loading-overlay"><span class="spinner"></span><p>Extracting entities...</p></div>';
    
    try {
      const data = await api.post('/api/ner/extract', {
        text: document.getElementById('tner-text').value.trim()
      });
      renderNERResults(data, tnerResult);
    } catch (err) {
      tnerResult.innerHTML = `<div class="empty-state"><div class="empty-icon">⚠️</div><p>${err.message}</p></div>`;
      showToast(err.message, 'error');
    }
    
    tnerBtn.disabled = false;
    tnerBtn.innerHTML = '🏷️ Extract Entities';
  });

  // ── Logout ──────────────────────────────────────────
  document.getElementById('btn-logout').addEventListener('click', () => {
    api.clearAuth(); window.location.href = 'index.html';
  });

  // Initial loads
  loadDashboard();
  loadSubmissions();
  loadDocuments();
});
