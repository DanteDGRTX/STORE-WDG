'use strict';

(() => {
  const key = 'willyam-recent-models';
  function read() {
    try {
      const items = JSON.parse(localStorage.getItem(key) || '[]');
      return Array.isArray(items) ? items.slice(0, 6) : [];
    } catch { return []; }
  }
  function save(items) {
    try { localStorage.setItem(key, JSON.stringify(items)); } catch { /* History is optional. */ }
  }

  const product = document.querySelector('[data-recent-product]');
  if (product) {
    const item = { ...product.dataset };
    save([item, ...read().filter(entry => entry.id !== item.id)].slice(0, 6));
  }

  const section = document.querySelector('[data-recent-section]');
  if (!section) return;
  const grid = section.querySelector('[data-recent-grid]');
  const items = read();
  if (!items.length) return;
  items.forEach(item => {
    const card = document.createElement('a');
    card.className = 'recent-model-card';
    card.href = item.url;
    if (item.photo) {
      const image = document.createElement('img');
      image.src = item.photo;
      image.alt = '';
      image.loading = 'lazy';
      card.append(image);
    }
    const brand = document.createElement('small');
    brand.textContent = item.brand;
    const name = document.createElement('strong');
    name.textContent = item.name;
    const price = document.createElement('span');
    price.textContent = item.price;
    card.append(brand, name, price);
    grid.append(card);
  });
  section.hidden = false;
  section.querySelector('[data-recent-clear]').addEventListener('click', () => {
    save([]);
    grid.replaceChildren();
    section.hidden = true;
  });
})();
