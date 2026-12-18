'use strict';

(() => {
  const dialog = document.getElementById('brand-dialog');
  const content = dialog?.querySelector('[data-brand-dialog-content]');
  const closeButton = dialog?.querySelector('[data-close-brands]');
  let opener = null;
  let requestNumber = 0;

  function selectBrand(tab, focus = false) {
    const explorer = tab.closest('[data-brand-explorer]');
    if (!explorer) return;
    explorer.querySelectorAll('[data-brand-tab]').forEach(item => {
      const selected = item === tab;
      item.setAttribute('aria-selected', String(selected));
      item.tabIndex = selected ? 0 : -1;
    });
    explorer.querySelectorAll('[data-brand-panel]').forEach(panel => {
      panel.hidden = panel.dataset.brandPanel !== tab.dataset.brandTab;
    });
    if (explorer.dataset.inDialog === 'false') {
      history.replaceState(null, '', tab.href);
    }
    if (focus) tab.focus();
  }

  async function openBrands(link) {
    opener = link;
    const currentRequest = ++requestNumber;
    const url = new URL(dialog.dataset.brandsUrl, location.href);
    url.searchParams.set('fragmento', '1');
    url.searchParams.set('marca', link.dataset.openBrands || 'nike');
    content.innerHTML = '<p class="brand-dialog-status" role="status">Cargando marcas…</p>';
    dialog.showModal();
    document.documentElement.classList.add('brand-dialog-open');
    try {
      const response = await fetch(url);
      if (!response.ok) throw new Error('No se pudo cargar el menú');
      const html = await response.text();
      if (!dialog.open || currentRequest !== requestNumber) return;
      content.innerHTML = html;
      const selected = content.querySelector('[aria-selected="true"]');
      if (selected) {
        selectBrand(selected);
        selected.focus({preventScroll: true});
      }
    } catch {
      if (!dialog.open || currentRequest !== requestNumber) return;
      const message = document.createElement('p');
      message.className = 'brand-dialog-status';
      message.textContent = 'No se pudo cargar el menú. ';
      const fallback = document.createElement('a');
      fallback.href = link.href;
      fallback.className = 'text-link';
      fallback.textContent = 'Abrir página de marcas';
      message.append(fallback);
      content.replaceChildren(message);
    }
  }

  document.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest('[data-open-brands]');
    if (link && dialog && typeof dialog.showModal === 'function') {
      event.preventDefault();
      openBrands(link);
      return;
    }
    const tab = event.target.closest('[data-brand-tab]');
    if (tab) {
      event.preventDefault();
      selectBrand(tab);
    }
  });

  document.addEventListener('keydown', event => {
    const tab = event.target.closest('[data-brand-tab]');
    if (!tab || !['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
    const tabs = [...tab.closest('[data-brand-explorer]').querySelectorAll('[data-brand-tab]')];
    let index = tabs.indexOf(tab);
    if (event.key === 'Home') index = 0;
    else if (event.key === 'End') index = tabs.length - 1;
    else index = (index + (event.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
    event.preventDefault();
    selectBrand(tabs[index], true);
  });

  closeButton?.addEventListener('click', () => dialog.close());
  document.querySelectorAll('[data-brand-explorer]').forEach(explorer => {
    const selected = explorer.querySelector('[aria-selected="true"]');
    if (selected) selectBrand(selected);
  });
  dialog?.addEventListener('close', () => {
    requestNumber++;
    document.documentElement.classList.remove('brand-dialog-open');
    content.replaceChildren();
    opener?.focus();
  });
})();
