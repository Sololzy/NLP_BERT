/**
 * Teacher interface — Dashboard + Plagiarism Checker + Submissions.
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
    } catch (err) { console.error('Dashboard error:', err); }
  }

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

  // ── Submissions Management ──────────────────────────
  async function loadSubmissions() {
    const tbody = document.getElementById('submissions-tbody');
    try {
      const subs = await api.get('/api/plagiarism/submissions');
      if (subs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:var(--text-muted);padding:40px">No submissions yet</td></tr>';
        return;
      }
      tbody.innerHTML = subs.map(s => {
        let statusBadge;
        if (!s.is_checked) statusBadge = '<span class="badge badge-neutral">Pending</span>';
        else if (s.plagiarism_score > 50) statusBadge = `<span class="badge badge-danger">${s.plagiarism_score}%</span>`;
        else if (s.plagiarism_score > 25) statusBadge = `<span class="badge badge-warning">${s.plagiarism_score}%</span>`;
        else statusBadge = `<span class="badge badge-success">${s.plagiarism_score}%</span>`;

        return `<tr>
          <td><strong>${s.title}</strong></td>
          <td>${s.student_name}</td>
          <td>${new Date(s.submitted_at).toLocaleDateString()}</td>
          <td>${statusBadge}</td>
          <td><button class="btn btn-sm btn-secondary" onclick="viewSubmission(${s.id}, '${s.title.replace(/'/g, "\\'")}')">View</button></td>
        </tr>`;
      }).join('');
    } catch (err) { tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:var(--text-muted)">Failed to load</td></tr>'; }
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

  // ── Logout ──────────────────────────────────────────
  document.getElementById('btn-logout').addEventListener('click', () => {
    api.clearAuth(); window.location.href = 'index.html';
  });

  // Initial loads
  loadDashboard();
  loadSubmissions();
});
