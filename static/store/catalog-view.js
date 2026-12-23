'use strict';

(() => {
  const controls = document.querySelector('[data-view-controls]');
  const grid = document.querySelector('[data-catalog-grid]');
  if (!controls || !grid) return;
  const buttons = [...controls.querySelectorAll('[data-view]')];
  const key = 'willyam-catalog-view';

  function setView(view) {
    const list = view === 'list';
    grid.classList.toggle('is-list', list);
    buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.view === (list ? 'list' : 'grid'))));
    try { localStorage.setItem(key, list ? 'list' : 'grid'); } catch { /* Storage can be unavailable. */ }
  }

  let saved = 'grid';
  try { saved = localStorage.getItem(key) || saved; } catch { /* Use the default view. */ }
  setView(saved);
  buttons.forEach(button => button.addEventListener('click', () => setView(button.dataset.view)));
  controls.hidden = false;
})();
