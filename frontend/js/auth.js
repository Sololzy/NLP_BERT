/**
 * Login / Register page logic.
 */
document.addEventListener('DOMContentLoaded', () => {
  // If already logged in, redirect
  if (api.isLoggedIn()) {
    const user = api.getUser();
    window.location.href = user.role === 'student' ? 'student.html' : 'teacher.html';
    return;
  }

  // ── Tab switching ────────────────────────────────────
  const tabBtns = document.querySelectorAll('.tab-switcher button');
  const loginForm = document.getElementById('login-form');
  const registerForm = document.getElementById('register-form');

  tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      tabBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const tab = btn.dataset.tab;
      loginForm.style.display = tab === 'login' ? 'flex' : 'none';
      registerForm.style.display = tab === 'register' ? 'flex' : 'none';
    });
  });

  // ── Role selector ───────────────────────────────────
  let selectedRole = 'student';
  document.querySelectorAll('.role-option').forEach(opt => {
    opt.addEventListener('click', () => {
      document.querySelectorAll('.role-option').forEach(o => o.classList.remove('selected'));
      opt.classList.add('selected');
      selectedRole = opt.dataset.role;
    });
  });

  // ── Login ───────────────────────────────────────────
  loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = loginForm.querySelector('button[type="submit"]');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Signing in…';

    try {
      const data = await api.post('/api/auth/login', {
        username: document.getElementById('login-username').value.trim(),
        password: document.getElementById('login-password').value,
      });
      api.setAuth(data.access_token, data.user);
      showToast('Welcome back, ' + data.user.full_name + '!', 'success');
      setTimeout(() => {
        window.location.href = data.user.role === 'student' ? 'student.html' : 'teacher.html';
      }, 600);
    } catch (err) {
      showToast(err.message, 'error');
      btn.disabled = false;
      btn.innerHTML = 'Sign In';
    }
  });

  // ── Register ────────────────────────────────────────
  registerForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = registerForm.querySelector('button[type="submit"]');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Creating account…';

    const password = document.getElementById('reg-password').value;
    const confirm = document.getElementById('reg-confirm').value;
    if (password !== confirm) {
      showToast('Passwords do not match', 'error');
      btn.disabled = false; btn.innerHTML = 'Create Account';
      return;
    }

    try {
      const data = await api.post('/api/auth/register', {
        username: document.getElementById('reg-username').value.trim(),
        email: document.getElementById('reg-email').value.trim(),
        password,
        full_name: document.getElementById('reg-fullname').value.trim(),
        role: selectedRole,
      });
      api.setAuth(data.access_token, data.user);
      showToast('Account created! Welcome, ' + data.user.full_name, 'success');
      setTimeout(() => {
        window.location.href = data.user.role === 'student' ? 'student.html' : 'teacher.html';
      }, 600);
    } catch (err) {
      showToast(err.message, 'error');
      btn.disabled = false; btn.innerHTML = 'Create Account';
    }
  });
});
