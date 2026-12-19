'use strict';

(() => {
  const root = document.querySelector('[data-campaign-carousel]');
  if (!root) return;
  const slides = Array.from(root.querySelectorAll('[data-campaign-slide]'));
  const controls = root.querySelector('[data-campaign-controls]');
  if (slides.length < 2 || !controls) return;

  const dots = Array.from(root.querySelectorAll('[data-campaign-dot]'));
  const pauseButton = root.querySelector('[data-campaign-pause]');
  const cta = root.querySelector('[data-campaign-cta]');
  const status = root.querySelector('[data-campaign-status]');
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const interval = 30000;
  let current = 0;
  let timer;
  let paused = motion.matches;
  let focused = root.contains(document.activeElement);
  let playingWithFocus = false;

  function updatePauseButton() {
    pauseButton.textContent = paused ? 'Reproducir' : 'Pausa';
    pauseButton.setAttribute('aria-label', paused ? 'Reproducir carrusel' : 'Pausar carrusel');
  }

  function schedule() {
    window.clearTimeout(timer);
    if (!paused && (!focused || playingWithFocus) && !document.hidden) {
      timer = window.setTimeout(() => show(current + 1, false), interval);
    }
  }

  function show(index, announce) {
    current = (index + slides.length) % slides.length;
    slides.forEach((slide, i) => {
      slide.hidden = i !== current;
      slide.classList.toggle('is-active', i === current);
      if (i === current) dots[i].setAttribute('aria-current', 'true');
      else dots[i].removeAttribute('aria-current');
    });
    if (cta) {
      cta.href = slides[current].dataset.url;
      cta.textContent = slides[current].dataset.action;
    }
    if (announce && status) {
      status.textContent = `Diapositiva ${current + 1} de ${slides.length} · ${slides[current].dataset.title}`;
    }
    schedule();
  }

  root.querySelector('[data-campaign-prev]').addEventListener('click', () => show(current - 1, true));
  root.querySelector('[data-campaign-next]').addEventListener('click', () => show(current + 1, true));
  dots.forEach((dot, index) => dot.addEventListener('click', () => show(index, true)));
  pauseButton.addEventListener('click', () => {
    paused = !paused;
    playingWithFocus = !paused;
    updatePauseButton();
    schedule();
  });
  root.addEventListener('focusin', () => {
    focused = true;
    playingWithFocus = false;
    schedule();
  });
  root.addEventListener('focusout', event => {
    if (!root.contains(event.relatedTarget)) {
      focused = false;
      playingWithFocus = false;
      schedule();
    }
  });
  document.addEventListener('visibilitychange', schedule);
  motion.addEventListener('change', event => {
    if (event.matches) { paused = true; updatePauseButton(); schedule(); }
  });

  controls.hidden = false;
  updatePauseButton();
  schedule();
})();
