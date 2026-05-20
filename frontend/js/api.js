/**
 * API client — wraps fetch with auth headers and base URL.
 */
const API_BASE = 'http://localhost:8000';

const api = {
  _token: localStorage.getItem('token'),
  _user: JSON.parse(localStorage.getItem('user') || 'null'),

  setAuth(token, user) {
    this._token = token;
    this._user = user;
    localStorage.setItem('token', token);
    localStorage.setItem('user', JSON.stringify(user));
  },

  clearAuth() {
    this._token = null;
    this._user = null;
    localStorage.removeItem('token');
    localStorage.removeItem('user');
  },

  getUser() { return this._user; },
  isLoggedIn() { return !!this._token; },

  async request(method, path, body = null) {
    const headers = { 'Content-Type': 'application/json' };
    if (this._token) headers['Authorization'] = `Bearer ${this._token}`;

    const opts = { method, headers };
    if (body) opts.body = JSON.stringify(body);

    const res = await fetch(`${API_BASE}${path}`, opts);
    const data = await res.json();

    if (!res.ok) {
      const msg = data.detail || data.message || 'Request failed';
      throw new Error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    }
    return data;
  },

  get(path)        { return this.request('GET', path); },
  post(path, body) { return this.request('POST', path, body); },
};

/* ── Toast helper ───────────────────────────────────── */
function showToast(message, type = 'info') {
  let container = document.querySelector('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }
  const icons = { success: '✓', error: '✕', info: 'ℹ' };
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `<span>${icons[type] || 'ℹ'}</span><span>${message}</span>`;
  container.appendChild(toast);
  setTimeout(() => { toast.style.opacity = '0'; setTimeout(() => toast.remove(), 300); }, 4000);
}

/* ── Auth guard ─────────────────────────────────────── */
function requireAuth(requiredRole) {
  if (!api.isLoggedIn()) { window.location.href = 'index.html'; return false; }
  const user = api.getUser();
  if (requiredRole && user.role !== requiredRole) {
    window.location.href = user.role === 'student' ? 'student.html' : 'teacher.html';
    return false;
  }
  return true;
}
