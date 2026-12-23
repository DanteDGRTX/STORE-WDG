'use strict';

(() => {
  const nav = document.getElementById('main-nav');
  if (nav) {
    const normalize = path => path.replace(/\/$/, '') || '/';
    nav.querySelectorAll('a').forEach(link => {
      if (normalize(new URL(link.href).pathname) === normalize(location.pathname)) link.setAttribute('aria-current', 'page');
    });
  }
  const menu = document.querySelector('[data-menu]');
  if (menu) menu.addEventListener('click', () => {
    menu.setAttribute('aria-label', menu.getAttribute('aria-expanded') === 'true' ? 'Cerrar menú' : 'Abrir menú');
  });

  const top = document.querySelector('[data-back-top]');
  if (!top) return;
  let scheduled = false;
  function update() { top.hidden = window.scrollY < 600; scheduled = false; }
  window.addEventListener('scroll', () => {
    if (!scheduled) { scheduled = true; window.requestAnimationFrame(update); }
  }, { passive: true });
  top.addEventListener('click', event => {
    event.preventDefault();
    window.scrollTo({ top: 0, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
  });
  update();
})();
