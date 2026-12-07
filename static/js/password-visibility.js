document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.auth-card input[type="password"], [data-password-toggle] input[type="password"]').forEach(input => {
    const wrap = document.createElement('div'); wrap.className = 'password-wrap';
    input.before(wrap); wrap.append(input);
    const button = document.createElement('button'); button.type = 'button'; button.className = 'password-eye';
    const eye = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/></svg>';
    function update() { const shown = input.type === 'text'; button.innerHTML = eye + (shown ? '<span class="eye-slash" aria-hidden="true"></span>' : ''); button.setAttribute('aria-label', shown ? 'Hide password' : 'Show password'); button.setAttribute('aria-pressed', String(shown)); }
    if (input.id) button.setAttribute('aria-controls', input.id);
    button.addEventListener('click', () => { input.type = input.type === 'password' ? 'text' : 'password'; update(); });
    wrap.append(button); update();
  });
});
