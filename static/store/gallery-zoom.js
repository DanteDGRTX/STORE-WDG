'use strict';

(() => {
  const opener = document.querySelector('[data-zoom-open]');
  const dialog = document.querySelector('[data-zoom-dialog]');
  const main = document.getElementById('main-photo');
  if (!opener || !dialog || !main || typeof dialog.showModal !== 'function') return;
  const thumbnails = [...document.querySelectorAll('[data-gallery]')];
  const image = dialog.querySelector('[data-zoom-image]');
  const count = dialog.querySelector('[data-zoom-count]');
  const previous = dialog.querySelector('[data-zoom-prev]');
  const next = dialog.querySelector('[data-zoom-next]');
  let photos = [];
  let current = 0;

  function show(index) {
    current = (index + photos.length) % photos.length;
    image.src = photos[current];
    count.textContent = `${current + 1} de ${photos.length}`;
    previous.disabled = next.disabled = photos.length < 2;
  }

  opener.addEventListener('click', () => {
    current = Math.max(0, thumbnails.findIndex(button => button.classList.contains('active')));
    photos = thumbnails.length ? thumbnails.map(button => button.dataset.gallery) : [main.src];
    photos[current] = main.src;
    show(current);
    dialog.showModal();
  });
  dialog.querySelector('[data-zoom-close]').addEventListener('click', () => dialog.close());
  previous.addEventListener('click', () => show(current - 1));
  next.addEventListener('click', () => show(current + 1));
  dialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      show(current + (event.key === 'ArrowLeft' ? -1 : 1));
    }
  });
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener('close', () => opener.focus());
  opener.hidden = false;
})();
