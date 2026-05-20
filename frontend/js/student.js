/**
 * Student interface — QA Chatbot + Assignment Upload.
 */
document.addEventListener('DOMContentLoaded', () => {
  if (!requireAuth('student')) return;

  const user = api.getUser();
  document.getElementById('user-initial').textContent = user.full_name.charAt(0).toUpperCase();
  document.getElementById('user-name').textContent = user.full_name;
  document.getElementById('user-role').textContent = 'Student';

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

  // ── Load contexts ───────────────────────────────────
  const ctxSelect = document.getElementById('context-select');
  api.get('/api/qa/contexts').then(contexts => {
    contexts.forEach(ctx => {
      const opt = document.createElement('option');
      opt.value = ctx.id;
      opt.textContent = ctx.title;
      ctxSelect.appendChild(opt);
    });
  }).catch(() => {});

  // ── Chat ────────────────────────────────────────────
  const chatMessages = document.getElementById('chat-messages');
  const chatInput = document.getElementById('chat-input');
  const chatSend = document.getElementById('chat-send');

  function addMessage(text, type, confidence = null) {
    const msg = document.createElement('div');
    msg.className = `message ${type}`;
    const avatar = type === 'bot' ? '🤖' : '👤';
    let confidenceHtml = '';
    if (confidence !== null) {
      const cls = confidence >= 0.7 ? 'confidence-high' : confidence >= 0.4 ? 'confidence-med' : 'confidence-low';
      confidenceHtml = `<div class="confidence-badge ${cls}">Confidence: ${(confidence * 100).toFixed(1)}%</div>`;
    }
    msg.innerHTML = `
      <div class="message-avatar">${avatar}</div>
      <div class="message-content">${text}${confidenceHtml}</div>
    `;
    chatMessages.appendChild(msg);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  function showTyping() {
    const el = document.createElement('div');
    el.className = 'message bot'; el.id = 'typing';
    el.innerHTML = `<div class="message-avatar">🤖</div><div class="message-content typing-indicator"><span></span><span></span><span></span></div>`;
    chatMessages.appendChild(el);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }
  function hideTyping() { document.getElementById('typing')?.remove(); }

  async function sendMessage() {
    const q = chatInput.value.trim();
    if (!q) return;
    addMessage(q, 'user');
    chatInput.value = '';
    chatSend.disabled = true;
    showTyping();

    try {
      const data = await api.post('/api/qa/ask', {
        question: q,
        context_id: ctxSelect.value,
      });
      hideTyping();
      addMessage(data.answer, 'bot', data.confidence);
    } catch (err) {
      hideTyping();
      addMessage('Sorry, something went wrong: ' + err.message, 'bot');
    }
    chatSend.disabled = false;
    chatInput.focus();
  }

  chatSend.addEventListener('click', sendMessage);
  chatInput.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); } });

  // ── Submissions ─────────────────────────────────────
  const submitForm = document.getElementById('submit-form');
  const submissionsList = document.getElementById('submissions-list');

  async function loadSubmissions() {
    try {
      const subs = await api.get('/api/plagiarism/submissions');
      if (subs.length === 0) {
        submissionsList.innerHTML = '<div class="empty-state"><div class="empty-icon">📝</div><p>No submissions yet</p></div>';
        return;
      }
      submissionsList.innerHTML = subs.map(s => `
        <div class="flagged-pair">
          <div class="pair-header">
            <strong>${s.title}</strong>
            <span class="badge ${s.is_checked ? (s.plagiarism_score > 50 ? 'badge-danger' : 'badge-success') : 'badge-neutral'}">
              ${s.is_checked ? `Checked — ${s.plagiarism_score}%` : 'Pending'}
            </span>
          </div>
          <p style="color:var(--text-muted);font-size:0.85rem;">${new Date(s.submitted_at).toLocaleString()}</p>
        </div>
      `).join('');
    } catch (err) { submissionsList.innerHTML = '<p style="color:var(--text-muted)">Failed to load</p>'; }
  }

  submitForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = submitForm.querySelector('button[type="submit"]');
    btn.disabled = true; btn.innerHTML = '<span class="spinner"></span> Submitting…';
    try {
      await api.post('/api/plagiarism/submissions', {
        title: document.getElementById('sub-title').value.trim(),
        content: document.getElementById('sub-content').value.trim(),
      });
      showToast('Assignment submitted!', 'success');
      submitForm.reset();
      loadSubmissions();
    } catch (err) { showToast(err.message, 'error'); }
    btn.disabled = false; btn.innerHTML = '📤 Submit Assignment';
  });

  // ── Logout ──────────────────────────────────────────
  document.getElementById('btn-logout').addEventListener('click', () => {
    api.clearAuth();
    window.location.href = 'index.html';
  });

  // Initial load
  loadSubmissions();
  addMessage('Hello! I\'m your Academic Assistant powered by BERT. Ask me anything about university regulations, scholarships, library services, exams, or internship programs.', 'bot');
});
