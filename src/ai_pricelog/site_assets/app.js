// The page: opens the view an address names, keeps the way back, and says when something could not start.
import { data } from './book.js';
import { h, icon } from './dom.js';
import { PAGES, wirePalette } from './palette.js';
import { edgesOf } from './price.js';
import { address, onChange, readAddress, route } from './state.js';
import * as changes from './views/changes.js';
import * as compare from './views/compare.js';
import * as dataView from './views/data.js';
import * as model from './views/model.js';
import * as models from './views/models.js';
import * as sellers from './views/sellers.js';

// view: [its module, the link of the bar it belongs to]. `show(main, side, arg)` draws the view once and returns
// `{title, update(), tick?(), scroller?(), focusOn?(id)}`; `update()` brings it to the settings and runs after every change of them.
const VIEWS = {
  models: [models, '/'], model: [model, '/'], compare: [compare, '/'],
  changes: [changes, '/changes'], sellers: [sellers, '/sellers'], seller: [sellers, '/sellers'], data: [dataView, '/data'],
};

const site = document.querySelector('.site');
const main = document.getElementById('main');
const side = document.getElementById('side');
const nav = document.getElementById('nav');
const links = PAGES.map(([name, path]) => h('a', { class: 'tab', 'data-path': path }, name));
nav.append(...links);
wirePalette(document.getElementById('find'));

let view = null;
let opened = '';
let entry = 0;
const places = new Map();
const scroller = () => view?.scroller?.() ?? document.scrollingElement;

const lost = {
  show(target, _side, name) {
    target.replaceChildren(h('div', { class: 'empty lost', role: 'alert' }, icon('search'), h('b', null, `No page called ${name} here`), h('a', { class: 'btn', href: address('/') }, 'Show all models')));
    return { title: 'No such page', update() {} };
  },
};
function broken(error) {
  console.error(error);
  view = null;
  document.title = 'ai-pricelog';
  main.replaceChildren(h('div', { class: 'empty lost', role: 'alert' }, icon('triangle-alert'), h('b', null, 'This page did not start.'), h('span', null, 'Reload it, or read the data as a file.'), h('a', { class: 'btn', href: 'flat-v3.json' }, 'Open the file')));
}
const attempt = (act) => { try { act(); } catch (error) { broken(error); } };

function refresh() {
  attempt(() => {
    for (const link of links) link.href = address(link.dataset.path);
    view?.update();
  });
}

function open() {
  readAddress();
  const [module, path] = VIEWS[route.view] ?? [lost, ''];
  const arg = VIEWS[route.view] ? route.arg : route.view;
  const place = `${route.view}/${route.arg}`;
  const isNew = place !== opened;
  if (isNew) {
    attempt(() => {
      side.replaceChildren();
      side.hidden = route.view !== 'models';
      delete site.dataset.pane;
      site.dataset.view = route.view;
      view = module.show(main, side, arg);
    });
  }
  for (const link of links) {
    if (link.dataset.path === path) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  }
  refresh();
  if (view) document.title = `${view.title} - ai-pricelog`;
  opened = place;

  const known = places.get(history.state?.entry);
  if (history.state?.entry === undefined) history.replaceState({ entry: Date.now() }, '');
  const isFirst = !entry;
  entry = history.state.entry;
  if (!isNew) return;
  scroller().scrollTo({ top: known?.top ?? 0, behavior: 'instant' });
  if (isFirst) return;
  // The reader goes on from where the view begins, or from the row that led away from it.
  if (known?.row && view?.focusOn) view.focusOn(known.row);
  else main.querySelector('h1, .lost')?.focus?.({ preventScroll: true });
}

history.scrollRestoration = 'manual';
const remember = () => { if (view && entry) places.set(entry, { top: scroller().scrollTop, row: document.activeElement?.closest?.('.grid-row')?.dataset.id }); };
// Written down before the browser moves on, because by the time the address has changed the old view may have scrolled.
addEventListener('scroll', remember, { capture: true, passive: true });
addEventListener('click', remember, true);
addEventListener('hashchange', open);
addEventListener('pagehide', () => { try { sessionStorage.setItem('place', JSON.stringify([entry, scroller().scrollTop])); } catch { /* Without storage a reload starts at the top. */ } });
try {
  const [was, top] = JSON.parse(sessionStorage.getItem('place') ?? '[]');
  if (was) places.set(was, { top });
} catch { /* As above. */ }

document.querySelector('.skip').addEventListener('click', () => { const title = main.querySelector('h1'); title?.focus(); title?.scrollIntoView(); });
onChange(refresh);
open();
// Prices change at the window edges of the data, and a sentence that counts down changes every minute.
const edges = new Set([0]);
for (const model of data.models) for (const offer of model.offers) for (const entry of offer.history ?? []) for (const condition of entry.conditions ?? []) edgesOf(condition.when, { minutes: edges, timed: false });
const crossed = (before, now) => {
  if (now - before > 2 * 86400000) return true;
  for (let at = Math.floor(before / 60000) * 60000 + 60000; at <= now; at += 60000) {
    const when = new Date(at);
    if (edges.has(when.getUTCHours() * 60 + when.getUTCMinutes())) return true;
  }
  return false;
};
let lastAt = Date.now();
const clock = () => {
  const now = Date.now();
  if (crossed(lastAt, now)) refresh();
  else attempt(() => view?.tick?.());
  lastAt = now;
};
setInterval(() => { if (!document.hidden) clock(); }, 60000);
document.addEventListener('visibilitychange', () => {
  if (document.hidden) return;
  lastAt = Date.now();
  refresh();
});
main.addEventListener('wheel', (event) => {
  if (event.ctrlKey || !event.deltaY) return;
  const box = view?.scroller?.();
  if (!box || box === document.scrollingElement || event.target.closest?.('.grid-body') === box) return;
  const delta = event.deltaMode === 1 ? event.deltaY * 32 : event.deltaMode === 2 ? event.deltaY * box.clientHeight : event.deltaY;
  box.scrollTop += delta;
  if (box.scrollHeight > box.clientHeight) event.preventDefault();
}, { passive: false });
document.documentElement.dataset.page = 'ready';
