/**
 * Student interface — QA Chatbot + Assignment Upload + Summarize + NER.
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

  // ── QA Model Selector ───────────────────────────────
  const modelBtns = document.querySelectorAll('.model-btn');
  const activeLang = localStorage.getItem('lang') || 'vi';
  let currentModel = activeLang === 'vi' ? 'vietnamese' : 'english';
  // Auto-activate the correct model button on load
  modelBtns.forEach(btn => {
    btn.classList.remove('active');
    if (btn.dataset.model === currentModel) btn.classList.add('active');
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      modelBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      currentModel = btn.dataset.model;
    });
  });

  // ── Load contexts ───────────────────────────────────
  const ctxSelect = document.getElementById('context-select');
  function loadContexts() {
    api.get('/api/qa/contexts').then(contexts => {
      // Keep "auto" option, remove others
      ctxSelect.innerHTML = '<option value="auto">🔍 Auto-Select (SBERT Semantic Search)</option>';
      contexts.forEach(ctx => {
        if (ctx.id === 'auto') return; // Skip auto, already added
        const opt = document.createElement('option');
        opt.value = ctx.id;
        opt.textContent = ctx.title + (ctx.is_sample ? '' : ' (Uploaded)');
        ctxSelect.appendChild(opt);
      });
    }).catch(() => {});
  }
  loadContexts();

  // ── Chat ────────────────────────────────────────────
  const chatMessages = document.getElementById('chat-messages');
  const chatInput = document.getElementById('chat-input');
  const chatSend = document.getElementById('chat-send');

  function addMessage(text, type, confidenceInfo = null) {
    const msg = document.createElement('div');
    msg.className = `message ${type}`;
    const avatar = type === 'bot' ? '🤖' : '👤';
    let extraHtml = '';
    
    if (confidenceInfo) {
      const { confidence, label, autoSelected, contextUsed } = confidenceInfo;
      const confClass = confidence >= 0.85 ? 'conf-very-high' : 
                        confidence >= 0.65 ? 'conf-high' : 
                        confidence >= 0.40 ? 'conf-medium' : 
                        confidence >= 0.20 ? 'conf-low' : 'conf-none';
      
      extraHtml += `<div style="margin-top:8px">
                      <span class="confidence-label ${confClass}">${label} (${(confidence * 100).toFixed(1)}%)</span>
                    </div>`;
                    
      if (autoSelected) {
        extraHtml += `<div><span class="auto-selected-badge" title="Automatically selected based on semantic similarity">✨ Auto-found in: ${contextUsed}</span></div>`;
      } else if (contextUsed && contextUsed !== 'none') {
         extraHtml += `<div style="font-size: 0.75rem; color: var(--text-muted); margin-top: 4px;">Context: ${contextUsed}</div>`;
      }
    }
    
    msg.innerHTML = `
      <div class="message-avatar">${avatar}</div>
      <div class="message-content">${text}${extraHtml}</div>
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
        model_key: currentModel
      });
      hideTyping();
      addMessage(data.answer, 'bot', {
        confidence: data.confidence,
        label: data.confidence_label,
        autoSelected: data.auto_selected,
        contextUsed: data.context_used
      });
    } catch (err) {
      hideTyping();
      addMessage('Sorry, something went wrong: ' + err.message, 'bot');
    }
    chatSend.disabled = false;
    chatInput.focus();
  }

  chatSend.addEventListener('click', sendMessage);
  chatInput.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); } });

  // ── Export Chat ─────────────────────────────────────
  const btnExportChat = document.getElementById('btn-export-chat');
  if (btnExportChat) {
    btnExportChat.addEventListener('click', () => {
      const messages = chatMessages.querySelectorAll('.message');
      if (messages.length === 0) {
        showToast('No messages to export!', 'info');
        return;
      }
      
      let exportText = "=== SMART ACADEMIC ASSISTANT CHAT LOG ===\n";
      exportText += `Exported at: ${new Date().toLocaleString()}\n\n`;
      
      messages.forEach(msg => {
        const isBot = msg.classList.contains('bot');
        const sender = isBot ? "AI Assistant" : "User";
        
        const contentEl = msg.querySelector('.message-content');
        if (contentEl) {
          const clone = contentEl.cloneNode(true);
          const badge = clone.querySelector('.confidence-label, .auto-selected-badge');
          if (badge) badge.remove();
          
          const text = clone.innerText.trim();
          exportText += `[${sender}]: ${text}\n\n`;
        }
      });
      
      const blob = new Blob([exportText], { type: 'text/plain;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `academic_assistant_chat_${new Date().toISOString().slice(0,10)}.txt`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      
      showToast('Chat history exported successfully!', 'success');
    });
  }

  // ── Summarize ───────────────────────────────────────
  const sumForm = document.getElementById('summarize-form');
  const sumBtn = document.getElementById('sum-btn');
  const sumResult = document.getElementById('summary-result');

  sumForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    sumBtn.disabled = true;
    sumBtn.innerHTML = '<span class="spinner"></span> Generating...';
    sumResult.innerHTML = '<div class="loading-overlay"><span class="spinner"></span><p>DistilBART is summarizing your text...</p></div>';
    
    try {
      const data = await api.post('/api/summarize/', {
        text: document.getElementById('sum-text').value.trim(),
        max_length: parseInt(document.getElementById('sum-maxlen').value),
        min_length: 40
      });
      
      const compPct = (data.compression_ratio * 100).toFixed(0);
      
      sumResult.innerHTML = `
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
      sumResult.innerHTML = `<div class="empty-state"><div class="empty-icon">⚠️</div><p>${err.message}</p></div>`;
      showToast(err.message, 'error');
    }
    
    sumBtn.disabled = false;
    sumBtn.innerHTML = '📝 Generate Summary';
  });

  // ── NER ─────────────────────────────────────────────
  const nerForm = document.getElementById('ner-form');
  const nerBtn = document.getElementById('ner-btn');
  const nerResult = document.getElementById('ner-result');

  nerForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    nerBtn.disabled = true;
    nerBtn.innerHTML = '<span class="spinner"></span> Extracting...';
    nerResult.innerHTML = '<div class="loading-overlay"><span class="spinner"></span><p>BERT-NER is analyzing entities...</p></div>';
    
    try {
      const data = await api.post('/api/ner/extract', {
        text: document.getElementById('ner-text').value.trim()
      });
      renderNERResults(data, nerResult);
    } catch (err) {
      nerResult.innerHTML = `<div class="empty-state"><div class="empty-icon">⚠️</div><p>${err.message}</p></div>`;
      showToast(err.message, 'error');
    }
    
    nerBtn.disabled = false;
    nerBtn.innerHTML = '🏷️ Extract Entities';
  });

  // ── Submissions ─────────────────────────────────────
  const submitForm = document.getElementById('submit-form');
  const submissionsList = document.getElementById('submissions-list');
  const crossCheckRes = document.getElementById('cross-check-result');

  async function loadSubmissions() {
    try {
      const subs = await api.get('/api/plagiarism/submissions');
      if (subs.length === 0) {
        submissionsList.innerHTML = '<div class="empty-state"><div class="empty-icon">📝</div><p>No submissions yet</p></div>';
        return;
      }
      submissionsList.innerHTML = subs.map(s => `
        <div class="flagged-pair">
          <div class="pair-header" style="flex-wrap: wrap; gap: 8px">
            <strong>${s.title}</strong>
            <div style="display:flex; gap:8px">
              ${s.auto_plagiarism_score !== null ? 
                `<span class="badge ${s.auto_plagiarism_score > 50 ? 'badge-danger' : (s.auto_plagiarism_score > 25 ? 'badge-warning' : 'badge-success')}" title="Auto Cross-Check Score">Auto: ${s.auto_plagiarism_score}%</span>` 
                : ''}
              <span class="badge ${s.is_checked ? (s.plagiarism_score > 50 ? 'badge-danger' : 'badge-success') : 'badge-neutral'}" title="Teacher Check Score">
                ${s.is_checked ? `Teacher: ${s.plagiarism_score}%` : 'Pending Teacher Review'}
              </span>
            </div>
          </div>
          <p style="color:var(--text-muted);font-size:0.85rem;">${new Date(s.submitted_at).toLocaleString()}</p>
        </div>
      `).join('');
    } catch (err) { submissionsList.innerHTML = '<p style="color:var(--text-muted)">Failed to load</p>'; }
  }

  function renderCrossCheck(results) {
    if (!results || results.length === 0) {
      crossCheckRes.innerHTML = `
        <div class="cross-check-results">
          <div class="info-panel" style="background: rgba(16,185,129,0.1); border-color: rgba(16,185,129,0.3); color: var(--accent-green)">
            <span>✅</span> <span>Great job! No significant similarity found with previous submissions.</span>
          </div>
        </div>`;
      return;
    }
    
    const hasFlags = results.some(r => r.is_flagged);
    let html = `
      <div class="cross-check-results">
        <h3 style="margin-bottom: 16px;">🔍 Auto Cross-Check Results</h3>
        ${hasFlags ? 
          `<div class="info-panel" style="background: rgba(239,68,68,0.1); border-color: rgba(239,68,68,0.3); color: var(--accent-red)">
            <span>⚠️</span> <span>Warning: High similarity detected with existing submissions.</span>
           </div>` : 
          `<div class="info-panel" style="background: rgba(245,158,11,0.1); border-color: rgba(245,158,11,0.3); color: var(--accent-yellow)">
            <span>ℹ️</span> <span>Some similarity detected, but below the plagiarism threshold.</span>
           </div>`
        }
        <div>
    `;
    
    results.forEach(r => {
      const simPct = (r.similarity_score * 100).toFixed(1);
      html += `
        <div class="cross-check-item ${r.is_flagged ? 'flagged' : ''}">
          <div>
            <div style="font-weight: 600; font-size: 0.95rem">${r.title}</div>
            <div style="font-size: 0.8rem; color: var(--text-muted)">by ${r.student_name}</div>
          </div>
          <div class="cross-score ${r.is_flagged ? 'flagged' : 'safe'}">${simPct}%</div>
        </div>
      `;
    });
    
    html += `</div></div>`;
    crossCheckRes.innerHTML = html;
  }

  submitForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = document.getElementById('submit-btn');
    btn.disabled = true; 
    btn.innerHTML = '<span class="spinner"></span> Running Cross-Check...';
    crossCheckRes.innerHTML = '';
    
    try {
      const data = await api.post('/api/plagiarism/submissions', {
        title: document.getElementById('sub-title').value.trim(),
        content: document.getElementById('sub-content').value.trim(),
      });
      showToast('Assignment submitted successfully!', 'success');
      submitForm.reset();
      loadSubmissions();
      renderCrossCheck(data.cross_check_results);
    } catch (err) { 
      showToast(err.message, 'error'); 
    }
    btn.disabled = false; 
    btn.innerHTML = '📤 Submit Assignment';
  });

  // ── Logout ──────────────────────────────────────────
  document.getElementById('btn-logout').addEventListener('click', () => {
    api.clearAuth();
    window.location.href = 'index.html';
  });

  // Initial load
  loadSubmissions();
  const greetings = {
    en: "Hello! I'm your Academic Assistant powered by BERT. Ask me anything about university regulations, scholarships, library services, exams, or internship programs.",
    vi: "Xin chào! Tôi là Trợ lý Học vụ được hỗ trợ bởi AI BERT. Hãy hỏi tôi bất kỳ điều gì về quy chế học tập, học bổng, dịch vụ thư viện, thi cử hoặc chương trình thực tập."
  };
  const currentLang = localStorage.getItem('lang') || 'vi';
  addMessage(greetings[currentLang] || greetings.vi, 'bot');

  // Handle language switch events to reload greeting
  window.addEventListener('languagechange', (e) => {
    const lang = e.detail.lang;
    addMessage(greetings[lang] || greetings.en, 'bot');
  });
});
