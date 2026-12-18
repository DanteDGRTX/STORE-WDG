'use strict';
const menu=document.querySelector('[data-menu]');
if(menu){menu.addEventListener('click',()=>{const nav=document.getElementById(menu.getAttribute('aria-controls'));const open=menu.getAttribute('aria-expanded')!=='true';menu.setAttribute('aria-expanded',String(open));nav.classList.toggle('open',open);});}
document.querySelectorAll('[data-gallery]').forEach(button=>button.addEventListener('click',()=>{const image=document.getElementById('main-photo');image.src=button.dataset.gallery;document.querySelectorAll('[data-gallery]').forEach(x=>x.classList.remove('active'));button.classList.add('active');image.closest('.product-gallery').classList.remove('has-cutout');}));
document.querySelectorAll('[data-autosubmit]').forEach(control=>control.addEventListener('change',()=>control.form.requestSubmit()));
const format=value=>new Intl.NumberFormat('es-PE',{style:'currency',currency:'PEN'}).format(Number(value));
const updateQuote=()=>{const selected=document.querySelector('[data-plan]:checked');if(!selected)return;for(const key of ['total','advance','balance']){const el=document.querySelector('[data-quote-'+key+']');if(el)el.textContent=format(selected.dataset[key]);}};
document.querySelectorAll('[data-plan]').forEach(input=>input.addEventListener('change',updateQuote));updateQuote();
document.querySelectorAll('[data-copy]').forEach(button=>button.addEventListener('click',async()=>{const el=document.getElementById(button.dataset.copy);try{await navigator.clipboard.writeText(el.textContent.trim());button.textContent='Copiado';}catch{const range=document.createRange();range.selectNodeContents(el);const sel=window.getSelection();sel.removeAllRanges();sel.addRange(range);button.textContent='Seleccionado: copia el código';}}));
document.querySelectorAll('[data-print]').forEach(button=>button.addEventListener('click',()=>window.print()));
