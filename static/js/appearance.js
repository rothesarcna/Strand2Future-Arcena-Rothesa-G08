(() => {
 const media = matchMedia('(prefers-color-scheme: dark)');
 let choice = 'light';
 try { choice = localStorage.getItem('s2f-theme') || 'light'; } catch {}
 if (!['system','light','dark'].includes(choice)) choice = 'light';
 function apply() { document.documentElement.dataset.theme = choice === 'system' ? (media.matches ? 'dark' : 'light') : choice; document.querySelectorAll('[data-theme-choice]').forEach(el => el.value = choice); }
 apply();
 media.addEventListener('change', apply);
 document.addEventListener('DOMContentLoaded', () => { apply(); document.querySelectorAll('[data-theme-choice]').forEach(el => el.addEventListener('change', () => { choice = el.value; try { localStorage.setItem('s2f-theme', choice); } catch {} apply(); })); });
})();
