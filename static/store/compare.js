'use strict';

(() => {
  const tray = document.querySelector('[data-compare-tray]');
  const dialog = document.querySelector('[data-compare-dialog]');
  const status = document.querySelector('[data-compare-status]');
  if (!tray || !dialog || typeof dialog.showModal !== 'function') return;
  const buttons = [...document.querySelectorAll('[data-compare-toggle]')];
  const columns = dialog.querySelector('[data-compare-columns]');
  const key = 'willyam-compare';
  let items = [];

  function read() {
    try {
      const saved = JSON.parse(localStorage.getItem(key) || '[]');
      if (Array.isArray(saved)) items = saved.slice(0, 3);
    } catch { /* Keep the current selection in memory. */ }
  }

  function save() {
    try { localStorage.setItem(key, JSON.stringify(items)); } catch { /* Keep the selection in memory. */ }
  }

  function id(item) { return `${item.id}:${item.surface}`; }
  function fromButton(button) {
    const { id, name, brand, price, url, photo, surface } = button.dataset;
    return { id, name, brand, price, url, photo, surface };
  }

  function renderColumns() {
    columns.replaceChildren();
    items.forEach(item => {
      const card = document.createElement('article');
      if (item.photo) {
        const image = document.createElement('img');
        image.src = item.photo;
        image.alt = '';
        card.append(image);
      }
      const brand = document.createElement('small');
      brand.textContent = item.brand;
      const title = document.createElement('h3');
      title.textContent = item.name;
      const surface = document.createElement('p');
      surface.textContent = `Suela ${item.surface}`;
      const price = document.createElement('strong');
      price.textContent = item.price;
      const link = document.createElement('a');
      link.href = item.url;
      link.textContent = 'Ver modelo';
      const remove = document.createElement('button');
      remove.type = 'button';
      remove.textContent = 'Quitar';
      remove.addEventListener('click', () => change(items.filter(entry => id(entry) !== id(item)), 'Modelo quitado.'));
      card.append(brand, title, surface, price, link, remove);
      columns.append(card);
    });
  }

  function render() {
    tray.hidden = items.length === 0;
    tray.querySelector('[data-compare-count]').textContent = `${items.length} de 3 modelos`;
    buttons.forEach(button => {
      const selected = items.some(item => id(item) === id(fromButton(button)));
      button.setAttribute('aria-pressed', String(selected));
      button.querySelector('[data-compare-label]').textContent = selected ? 'En comparación' : 'Comparar modelo';
    });
    if (dialog.open) {
      if (items.length) renderColumns();
      else dialog.close();
    }
  }

  function change(nextItems, message) {
    items = nextItems;
    save();
    render();
    status.textContent = message;
  }

  read();
  buttons.forEach(button => {
    button.hidden = false;
    button.addEventListener('click', () => {
      const item = fromButton(button);
      if (items.some(entry => id(entry) === id(item))) {
        change(items.filter(entry => id(entry) !== id(item)), 'Modelo quitado.');
      } else if (items.length < 3) {
        change([...items, item], 'Modelo añadido a la comparación.');
      } else status.textContent = 'Puedes comparar hasta tres modelos. Quita uno para añadir otro.';
    });
  });
  tray.querySelector('[data-compare-open]').addEventListener('click', () => { renderColumns(); dialog.showModal(); });
  tray.querySelector('[data-compare-clear]').addEventListener('click', () => change([], 'Comparación vaciada.'));
  dialog.querySelector('[data-compare-close]').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  window.addEventListener('storage', event => { if (event.key === key) { items = []; read(); render(); } });
  render();
})();
