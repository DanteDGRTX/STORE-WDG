const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

const script = fs.readFileSync(path.join(__dirname, '../static/store/home-campaign.js'), 'utf8');

class Element {
  constructor(dataset = {}) {
    this.dataset = dataset;
    this.events = {};
    this.attributes = {};
    this.hidden = false;
    this.classList = { toggle() {} };
  }
  addEventListener(name, fn) { this.events[name] = fn; }
  setAttribute(name, value) { this.attributes[name] = value; }
  removeAttribute(name) { delete this.attributes[name]; }
  fire(name, event = {}) { this.events[name]?.(event); }
}

function setup(reduced = false) {
  const slides = ['Nike', 'Adidas', 'Puma'].map(title =>
    new Element({ title, action: 'Conocer ' + title, url: '/' + title }));
  const dots = slides.map(() => new Element());
  const controls = new Element();
  controls.hidden = true;
  const pause = new Element(), cta = new Element(), status = new Element();
  const prev = new Element(), next = new Element();
  const lookup = {
    '[data-campaign-controls]': controls, '[data-campaign-pause]': pause,
    '[data-campaign-cta]': cta, '[data-campaign-status]': status,
    '[data-campaign-prev]': prev, '[data-campaign-next]': next,
  };
  const root = new Element();
  root.querySelector = selector => lookup[selector];
  root.querySelectorAll = selector => selector === '[data-campaign-slide]' ? slides : dots;
  root.matches = () => false;
  root.contains = element => element === root;
  const document = new Element();
  document.querySelector = () => root;
  const motion = new Element();
  motion.matches = reduced;
  let id = 0;
  const timers = new Map();
  const window = {
    matchMedia: () => motion,
    setTimeout(fn, ms) { timers.set(++id, { fn, ms }); return id; },
    clearTimeout(key) { timers.delete(key); },
  };
  vm.runInNewContext(script, { document, window });
  function tick() {
    const [key, timer] = timers.entries().next().value;
    timers.delete(key);
    timer.fn();
    return timer.ms;
  }
  return { slides, dots, controls, pause, cta, status, prev, next, root, document, motion, timers, tick };
}

test('rotates every 30 seconds and wraps around', () => {
  const c = setup();
  assert.equal(c.controls.hidden, false);
  assert.equal(c.tick(), 30000);
  assert.equal(c.cta.href, '/Adidas');
  assert.deepEqual(c.slides.map(s => s.hidden), [true, false, true]);
  c.tick();
  c.tick();
  assert.equal(c.cta.href, '/Nike');
});

test('manual navigation updates links, indicators and status', () => {
  const c = setup();
  c.prev.fire('click');
  assert.equal(c.cta.href, '/Puma');
  assert.equal(c.dots[2].attributes['aria-current'], 'true');
  assert.match(c.status.textContent, /Puma/);
  c.dots[1].fire('click');
  assert.equal(c.cta.textContent, 'Conocer Adidas');
  c.next.fire('click');
  assert.equal(c.cta.href, '/Puma');
});

test('pause, focus, visibility and reduced motion stop automatic rotation', () => {
  const c = setup(true);
  assert.equal(c.timers.size, 0);
  c.pause.fire('click');
  assert.equal(c.timers.size, 1);
  c.root.fire('focusin');
  assert.equal(c.timers.size, 0);
  c.root.fire('focusout', { relatedTarget: null });
  assert.equal(c.timers.size, 1);
  c.document.hidden = true;
  c.document.fire('visibilitychange');
  assert.equal(c.timers.size, 0);
  c.document.hidden = false;
  c.document.fire('visibilitychange');
  c.pause.fire('click');
  assert.equal(c.timers.size, 0);
});
