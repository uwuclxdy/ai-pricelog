// What the stylesheet cannot do. Every listener sits on the document, so markup added later works without a call.
// An element tells the page what happened with a `pro:*` event that bubbles; `preventDefault()` on it stops the default.

export const on = (type, handler, capture) => document.addEventListener(type, handler, capture);
export const hit = (event, selector) => (event.target instanceof Element ? event.target.closest(selector) : null);
export const all = (root, selector) => [...root.querySelectorAll(selector)];
export const clamp = (value, low, high) => Math.max(low, Math.min(high, value));
export const tell = (element, name, detail) =>
  element.dispatchEvent(new CustomEvent(`pro:${name}`, { bubbles: true, cancelable: true, detail }));
const make = (tag, properties) => Object.assign(document.createElement(tag), properties);

/** The index a key leads to in a list of `count`, or -1 for any other key. */
export function step(key, index, count, back, forth) {
  if (key === back) return (index - 1 + count) % count;
  if (key === forth) return (index + 1) % count;
  if (key === 'Home') return 0;
  return key === 'End' ? count - 1 : -1;
}

let typed = '';
let typedAt = 0;
/** The row whose name starts with what was typed lately, looked for from the one after `index`; undefined for other keys. */
export function seek(event, rows, index) {
  if (!/^[\p{L}\p{N}]$/u.test(event.key) || event.ctrlKey || event.metaKey || event.altKey) return undefined;
  typed = event.timeStamp - typedAt < 600 ? typed + event.key.toLowerCase() : event.key.toLowerCase();
  typedAt = event.timeStamp;
  const from = typed.length > 1 ? index : index + 1;
  return [...rows.slice(from), ...rows.slice(0, from)].find((row) =>
    row.querySelector('.name').textContent.trim().toLowerCase().startsWith(typed));
}

/* ---------- movement ---------- */

export const calm = matchMedia('(prefers-reduced-motion: reduce)');
export const TINT = 120;
export const NEAR = 180;
export const EASE ='cubic-bezier(0.35, 0, 0.15, 1)';

/** Takes an element out: at once for keys and clicks, for the eye when its `data-leaving` style has played. */
export async function goAway(element) {
  element.inert = true;
  element.dataset.leaving = '';
  await Promise.allSettled(element.getAnimations().map((animation) => animation.finished));
  element.remove();
}

/** Lets an element that was moved start where it stood on the screen, a movement under way included. */
export function moveFrom(element, was, duration = NEAR) {
  for (const running of element.getAnimations()) if (running.id === 'move') running.cancel();
  const now = element.getBoundingClientRect();
  const [x, y] = [was.left - now.left, was.top - now.top];
  if (calm.matches || (!x && !y)) return;
  const frames = [{ translate: `${x}px ${y}px`, height: `${was.height}px` }, { translate: '0 0', height: `${now.height}px` }];
  element.animate(frames, { duration, easing: EASE, id: 'move' });
}

/** Runs `change` and lets the height of `box` follow instead of jump. */
function growWith(box, change, previous = box) {
  const from = previous?.offsetHeight;
  for (const running of box.getAnimations()) if (running.id === 'grow') running.cancel();
  change();
  if (calm.matches || !from) return;
  const to = box.offsetHeight;
  if (from !== to) box.animate({ height: [`${from}px`, `${to}px`], overflow: ['clip', 'clip'] }, { duration: TINT, easing: EASE, id: 'grow' });
}

// What is chosen: one mark per list. It is drawn by the stylesheet on the chosen element, so without a script it is in its
// place too; here the new one starts where the old one is on the screen.
const LISTS = '.tabs, .etabs, .tree, .side, .hits';
const isOn = (value) => value !== null && value !== 'false';
const markOf = (element) => {
  if (element.matches('[role="treeitem"]')) return element.firstElementChild;
  return element.closest('.etab') ?? element;
};

function slideMark(from, to) {
  const pseudoElement = to.matches('.tab') ? '::after' : '::before';
  // A new result set has no previous position for the highlight.
  if (to.matches('.hit') && to.getAnimations().some(a => a.id === 'refresh')) return;
  const options = { duration: to.matches('.hit') ? TINT : NEAR, easing: EASE, pseudoElement, id: 'mark' };
  if (!from?.isConnected || !from.offsetHeight || calm.matches) return to.animate([{ opacity: 0 }, { opacity: 1 }], { ...options, duration: TINT });
  const old = getComputedStyle(from, pseudoElement);
  const shift = new DOMMatrix(old.transform === 'none' ? '' : old.transform);
  const [a, b] = [from.getBoundingClientRect(), to.getBoundingClientRect()];
  const frames = [
    { transform: `translate(${a.left + shift.e - b.left}px, ${a.top + shift.f - b.top}px)`, width: old.width },
    { transform: 'none', width: getComputedStyle(to, pseudoElement).width },
  ];
  for (const running of from.getAnimations({ subtree: true })) if (running.id === 'mark') running.cancel();
  return to.animate(frames, options);
}

// Keep a replacement readable even if the next key arrives during the fade.
function refresh(element) {
  element.animate({ opacity: [0.55, 1] }, { duration: TINT, easing: EASE, id: 'refresh' });
}

// What is counted or said: the old text goes one way, the new one follows it.
function turnText(element, was) {
  const now = element.textContent;
  if (was === now || !was.trim() || !element.checkVisibility()) return;
  if (element.closest('.crumbs, .btn') || calm.matches) return refresh(element);
  const [before, after] = [parseFloat(was), parseFloat(now)];
  element.dataset.was = was;
  element.style.setProperty('--turn', after > before ? 1 : -1);
  const { color } = getComputedStyle(element);
  const shift = `translateY(${after > before ? 0.5 : -0.5}em)`;
  for (const running of element.getAnimations({ subtree: true })) if (running.id === 'turn') running.cancel();
  // One after the other: two texts on one spot can be read neither way.
  element.animate([{ color: 'transparent', transform: shift }, { color: 'transparent', offset: 0.35 }, { color, transform: 'none' }], { duration: NEAR, id: 'turn' });
  element.animate([{ color }, { color: 'transparent' }], { duration: NEAR * 0.35, fill: 'forwards', pseudoElement: '::after', id: 'turn' })
    .finished.then(() => delete element.dataset.was, () => { /* A newer text took its place and cleans up. */ });
}

new MutationObserver((records) => {
  const marks = new Map();
  const texts = new Map();
  for (const { type, target, attributeName, oldValue, removedNodes } of records) {
    if (type === 'attributes') {
      const list = target.closest(LISTS);
      if (!list) continue;
      const mark = marks.get(list) ?? {};
      const now = isOn(target.getAttribute(attributeName));
      if (now && !isOn(oldValue)) mark.to = target;
      if (!now && isOn(oldValue)) mark.from ??= target;
      marks.set(list, mark);
    } else {
      // The count of a note runs with the typing: a number that rolls at every letter is noise.
      const text = (target.nodeType === Node.TEXT_NODE ? target.parentElement : target)?.closest('.count:not(.note *), [data-turns], .crumbs > li');
      if (text && !texts.has(text)) texts.set(text, oldValue ?? [...removedNodes].map((node) => node.textContent).join(''));
    }
  }
  for (const { from, to } of marks.values()) if (to) slideMark(from && markOf(from), markOf(to));
  for (const [text, was] of texts) turnText(text, was);
}).observe(document.documentElement, { subtree: true, attributes: true, attributeOldValue: true, attributeFilter: ['aria-selected', 'aria-current'], childList: true, characterData: true, characterDataOldValue: true });

/* ---------- tabs ---------- */

export const tabsOf = (list) => all(list, '[role="tab"]:not(:disabled)');

export function openTab(tab, quiet = false) {
  if (tab.getAttribute('aria-selected') === 'true' || !tell(tab, 'open')) return;
  let previous = null, panel;
  for (const other of all(tab.closest('[role="tablist"]'), '[role="tab"]')) {
    const open = other === tab;
    other.setAttribute('aria-selected', open);
    other.tabIndex = open ? 0 : -1;
    const page = document.getElementById(other.getAttribute('aria-controls'));
    if (page?.getAttribute('role') !== 'tabpanel') continue;
    if (open) panel = page;
    else if (!page.hidden) previous = page;
  }
  const swap = () => {
    if (previous) previous.setAttribute('hidden', 'until-found');
    if (panel) panel.hidden = false;
  };
  if (panel) {
    if (quiet) swap(); else growWith(panel, swap, previous);
    panel.animate({ opacity: [0, 1] }, { duration: TINT, easing: EASE });
  } else swap();
  if (!quiet) tab.scrollIntoView({ block: 'nearest', inline: 'nearest' });
}

on('click', (event) => {
  const tab = hit(event, '[role="tab"]:not(:disabled)');
  if (tab) openTab(tab);
});
// The browser's own search or an address can open a closed panel: every closed panel around the target opens, outer first, its tab with it.
const openAround = (element) => {
  const chain = [];
  for (let at = element.closest('[role="tabpanel"]'); at; at = at.parentElement.closest('[role="tabpanel"]')) chain.unshift(at);
  for (const panel of chain) {
    const tab = all(document, '[role="tab"]').find((one) => one.getAttribute('aria-controls') === panel.id);
    if (tab) openTab(tab, true); else if (panel.hidden) panel.hidden = false;
  }
};
on('beforematch', (event) => openAround(event.target), true);
// A browser that opened the panel before this script ran leaves its tab unselected; the address's target still has to come into view.
const openPanels = all(document, '[role="tabpanel"]:not([hidden])').filter((panel) => all(document, '[role="tab"]').some((tab) => tab.getAttribute('aria-controls') === panel.id && tab.getAttribute('aria-selected') !== 'true'));
for (const panel of openPanels) openAround(panel);
if (openPanels.length) document.getElementById(location.hash.slice(1))?.scrollIntoView();
on('keydown', (event) => {
  const tab = hit(event, '[role="tab"]');
  if (!tab) return;
  const tabs = tabsOf(tab.closest('[role="tablist"]'));
  const next = step(event.key, tabs.indexOf(tab), tabs.length, 'ArrowLeft', 'ArrowRight');
  if (next < 0) return;
  event.preventDefault();
  openTab(tabs[next]);
  tabs[next].focus();
});

/* ---------- dialog and palette ---------- */

function openDialog(dialog, opener) {
  if (dialog.open) return;
  const at = opener.getBoundingClientRect();
  const towards = (from, to) => `${clamp((from - to) / 40, -12, 12)}px`;
  dialog.style.setProperty('--from-x', towards(at.left + at.width / 2, innerWidth / 2));
  dialog.style.setProperty('--from-y', towards(at.top + at.height / 2, innerHeight / 3));
  dialog.showModal();
  const field = dialog.querySelector('[role="combobox"]');
  if (!field) return;
  field.select();
  filter(field);
}

on('click', (event) => {
  const opener = hit(event, '[data-opens]');
  if (opener) openDialog(document.getElementById(opener.dataset.opens), opener);
  hit(event, '[data-closes]')?.closest('dialog').close();
  if (event.target instanceof HTMLDialogElement) {
    const box = event.target.getBoundingClientRect();
    const inside = event.clientX >= box.left && event.clientX <= box.right && event.clientY >= box.top && event.clientY <= box.bottom;
    if (!inside) event.target.close();
  }
});

const hitsOf = (palette) => all(palette, '[role="option"]:not([hidden])');

function pointAt(palette, option) {
  if (option?.getAttribute('aria-selected') !== 'true') {
    for (const other of all(palette, '[role="option"][aria-selected="true"]')) other.setAttribute('aria-selected', false);
    option?.setAttribute('aria-selected', true);
  }
  palette.querySelector('[role="combobox"]').setAttribute('aria-activedescendant', option?.id ?? '');
}

/** Hides what lacks the typed words. A page that finds its own hits answers `pro:query` with `preventDefault()`. */
function filter(field) {
  const palette = field.closest('.palette');
  const query = field.value.trim().toLowerCase();
  const rows = () => all(palette, '.hit:not([hidden]), .hits .label, .hits-none:not([hidden])');
  const before = new Map(rows().map(row => [row, row.offsetTop]));
  growWith(palette, () => {
    if (tell(field, 'query', { query })) {
      const words = query.split(/\s+/);
      for (const option of all(palette, '[role="option"]')) {
        const text = option.textContent.toLowerCase();
        option.hidden = !words.every((word) => text.includes(word));
      }
      for (const group of all(palette, '[role="group"]')) group.hidden = !group.querySelector('[role="option"]:not([hidden])');
    }
    const none = palette.querySelector('.hits-none');
    if (none) none.hidden = hitsOf(palette).length > 0;
  });
  pointAt(palette, hitsOf(palette)[0]);
  palette.querySelector('.hits').scrollTop = 0;
  const changed = rows().filter(row => row.offsetHeight && before.get(row) !== row.offsetTop);
  changed.forEach(refresh);
}

on('input', (event) => {
  const field = hit(event, '.palette [role="combobox"]');
  if (field) filter(field);
});
on('keydown', (event) => {
  const palette = hit(event, '.palette [role="combobox"]')?.closest('.palette');
  if (!palette || event.isComposing || event.defaultPrevented) return;
  const hits = hitsOf(palette);
  const index = hits.findIndex((option) => option.getAttribute('aria-selected') === 'true');
  if (event.key === 'Enter') {
    event.preventDefault();
    return hits[index]?.click();
  }
  const next = { ArrowUp: index - 1, ArrowDown: index + 1 }[event.key];
  if (next === undefined || !hits.length) return;
  event.preventDefault();
  const option = hits[(next + hits.length) % hits.length];
  pointAt(palette, option);
  option.scrollIntoView({ block: 'nearest' });
});
// `pointermove`, not `pointerover`: a list that scrolls under a hand at rest must not take the mark from the keyboard.
on('pointermove', (event) => {
  const option = hit(event, '.palette [role="option"]');
  if (option) pointAt(option.closest('.palette'), option);
});
on('click', (event) => {
  const option = hit(event, '.palette [role="option"]');
  if (option && tell(option, 'pick')) option.closest('dialog').close();
});

/* ---------- menu, select, tooltip ---------- */

const EDGE = 8;

/** Opens a popover at its anchor. The side is guessed from its rows, because it decides which way the box comes in. */
function openAt(box, anchor, gap) {
  const at = anchor.getBoundingClientRect();
  const likely = box.matches('.tip') ? 40 : Math.min(420, box.childElementCount * 32 + 12);
  const above = at.bottom + gap + likely > innerHeight - EDGE && at.top > likely;
  box.dataset.side = above ? 'above' : 'below';
  if (!box.matches(':popover-open')) box.showPopover();
  box.style.top = `${Math.round(above ? at.top - gap - box.offsetHeight : at.bottom + gap)}px`;
  const left = box.matches('.tip') ? at.left + (at.width - box.offsetWidth) / 2 : at.left;
  box.style.left = `${Math.round(clamp(left, EDGE, Math.max(EDGE, innerWidth - box.offsetWidth - EDGE)))}px`;
}

let menuOpener = null;

function openMenu(menu, opener) {
  menuOpener = opener;
  openAt(menu, opener, 6);
  (menu.querySelector('.row[aria-selected="true"]') ?? menu.querySelector('.row'))?.focus();
}

on('click', (event) => {
  const opener = hit(event, '[popovertarget]');
  const menu = opener && document.getElementById(opener.getAttribute('popovertarget'));
  if (menu?.matches('.menu')) {
    // Opened here and not by the attribute, which would show it for a frame before it has its place.
    event.preventDefault();
    if (menu.matches(':popover-open')) menu.hidePopover();
    else openMenu(menu, opener);
  }
  const row = hit(event, '.menu > .row:not([aria-disabled="true"])');
  if (row && tell(row, 'pick')) row.parentElement.hidePopover();
});
on('beforetoggle', (event) => {
  if (!event.target.matches?.('.menu')) return;
  const open = event.newState === 'open';
  menuOpener?.setAttribute('aria-expanded', open);
  if (!open && event.target.contains(document.activeElement)) menuOpener?.focus({ focusVisible: false });
}, true);
on('keydown', (event) => {
  const row = hit(event, '.menu > .row');
  if (!row) return;
  const menu = row.parentElement;
  if (event.key === 'Tab') {
    event.preventDefault();
    return menu.hidePopover();
  }
  const rows = all(menu, '.row');
  const next = rows[step(event.key, rows.indexOf(row), rows.length, 'ArrowUp', 'ArrowDown')] ?? seek(event, rows, rows.indexOf(row));
  if (!next) return;
  event.preventDefault();
  next.focus();
});
// A menu does not follow its button, so it goes when the page under it moves.
on('scroll', (event) => {
  const menu = document.querySelector('.menu:popover-open');
  if (menu && event.target.contains?.(menuOpener)) menu.hidePopover();
}, true);

// Browsers that cannot draw the list of a select get it as a menu. On touch the system's own wheel is the better list.
const drawsLists = CSS.supports('appearance', 'base-select');
const SELECT = '.select > select:enabled';

function openList(select) {
  const list = make('div', { className: 'menu', popover: 'auto' });
  list.setAttribute('role', 'listbox');
  list.setAttribute('aria-label', select.labels[0]?.textContent ?? '');
  for (const option of select.options) {
    const row = make('button', { type: 'button', className: 'row', disabled: option.disabled });
    row.setAttribute('role', 'option');
    row.setAttribute('aria-selected', option.selected);
    row.append(make('span', { className: 'name', textContent: option.label }));
    row.addEventListener('click', () => {
      if (option.selected) return;
      select.value = option.value;
      for (const type of ['input', 'change']) select.dispatchEvent(new Event(type, { bubbles: true }));
    });
    list.append(row);
  }
  list.style.minWidth = `${select.offsetWidth}px`;
  list.addEventListener('toggle', (event) => { if (event.newState === 'closed') setTimeout(() => list.remove(), NEAR); });
  select.after(list);
  openMenu(list, select);
}

if (!drawsLists) {
  on('mousedown', (event) => {
    const select = hit(event, SELECT);
    if (!select || matchMedia('(pointer: coarse)').matches) return;
    event.preventDefault();
    select.focus();
  });
  // Not at the press: a popover that opens under a finger still down is dismissed when it lifts.
  on('click', (event) => {
    const select = hit(event, SELECT);
    if (select && !matchMedia('(pointer: coarse)').matches && !select.parentElement.querySelector('.menu')) openList(select);
  });
  on('keydown', (event) => {
    const select = hit(event, SELECT);
    if (!select || !([' ', 'Enter', 'F4'].includes(event.key) || (event.altKey && event.key === 'ArrowDown'))) return;
    event.preventDefault();
    openList(select);
  });
}

const tip = make('div', { className: 'tip', id: 'pro-tip', role: 'tooltip', popover: 'manual' });
let tipTimer = 0;

function showTip(anchor) {
  const was = tip.matches(':popover-open') && tip.getBoundingClientRect();
  tip.textContent = anchor.dataset.tip;
  if (anchor.dataset.tipKey) tip.append(make('kbd', { className: 'key', textContent: anchor.dataset.tipKey }));
  const home = anchor.closest('dialog') ?? document.body;
  if (tip.parentElement !== home) home.append(tip);
  openAt(tip, anchor, 6);
  if (was) moveFrom(tip, was, TINT);
}

function hideTip() {
  clearTimeout(tipTimer);
  if (tip.matches(':popover-open')) tip.hidePopover();
}

on('pointerover', (event) => {
  const anchor = hit(event, '[data-tip]');
  if (event.pointerType === 'touch' || anchor?.contains(event.relatedTarget)) return;
  clearTimeout(tipTimer);
  // Once one is open the next follows at once, and the way between two buttons does not close it.
  if (anchor && tip.matches(':popover-open')) showTip(anchor);
  else tipTimer = anchor ? setTimeout(showTip, 450, anchor) : setTimeout(hideTip, 90);
});
on('focusin', (event) => {
  hideTip();
  const anchor = hit(event, '[data-tip]');
  if (anchor?.matches(':focus-visible')) showTip(anchor);
});
for (const type of ['focusout', 'pointerdown', 'scroll']) on(type, hideTip, true);

/* ---------- the pane beside the page ---------- */

const NARROW = matchMedia('(max-width: 899px)');
const paneIsOpen = (frame) => (frame.dataset.pane ? frame.dataset.pane === 'open' : !NARROW.matches);

/** A column on a wide screen, over the page on a narrow one while the side is shown. */
const paneIsOver = (frame) => NARROW.matches && paneIsOpen(frame) && Boolean(frame.querySelector('.app-side, .site-side')?.checkVisibility({ visibilityProperty: true }));
const paneBehind = (frame) => [...(frame.matches('.site') ? [frame.querySelector('.site-body > :last-child')] : all(frame, '.app-main > :not(.app-top)'))].filter(Boolean);
const syncPane = (frame) => {
  for (const button of all(frame, '[data-pane-button]')) button.setAttribute('aria-expanded', paneIsOpen(frame));
  for (const part of paneBehind(frame)) part.inert = paneIsOver(frame);
};
const paneWatch = new MutationObserver((records) => { for (const frame of new Set(records.map(({ target }) => target.closest('.app, .site')))) syncPane(frame); });
for (const frame of all(document, '.app, .site')) {
  for (const node of [frame, frame.querySelector('.app-side, .site-side')].filter(Boolean)) paneWatch.observe(node, { attributes: true });
  syncPane(frame);
}
NARROW.addEventListener('change', () => { for (const frame of all(document, '.app, .site')) syncPane(frame); });
function setPane(frame, open) {
  frame.dataset.pane = open ? 'open' : 'shut';
  syncPane(frame);
}
function shutPane(frame) {
  setPane(frame, false);
  all(frame, '[data-pane-button]').find((button) => button.offsetWidth)?.focus({ focusVisible: false });
}

on('click', (event) => {
  const frame = hit(event, '.app, .site');
  if (hit(event, '[data-pane-button]')) return setPane(frame, !paneIsOpen(frame));
  const leaves = hit(event, 'a.row, [role="treeitem"][aria-selected] > .row, [data-opens]');
  if (frame && leaves && paneIsOver(frame)) shutPane(frame);
});

/* ---------- toast ---------- */

function toastPlace() {
  const place = document.querySelector('.toasts') ?? make('div', { className: 'toasts', role: 'status' });
  if (!place.isConnected) document.body.append(place);
  return place;
}

/** Says what happened. With `undo` it carries the way back; it waits while a hand or the focus is on it. */
export function toast({ text, undo, undoLabel = 'Undo', closeLabel = 'Close', stay = 8000, place = toastPlace() }) {
  const box = make('div', { className: 'toast' });
  box.append(make('span', { className: 'grow', textContent: text }));
  const button = (className, textContent, act) => {
    const made = make('button', { type: 'button', className, textContent });
    made.addEventListener('click', () => { goAway(box); act?.(); });
    box.append(made);
  };
  if (undo) button('btn btn-quiet toast-undo', undoLabel, undo);
  button('btn btn-quiet', closeLabel);
  let timer = 0;
  const wait = () => { clearTimeout(timer); timer = setTimeout(goAway, stay, box); };
  for (const type of ['pointerenter', 'focusin']) box.addEventListener(type, () => clearTimeout(timer));
  for (const type of ['pointerleave', 'focusout']) box.addEventListener(type, () => { if (!box.inert) wait(); });
  for (const old of all(place, '.toast:not([data-leaving])')) goAway(old);
  place.append(box);
  wait();
  return box;
}

/* ---------- copy, theme, keys ---------- */

on('click', async (event) => {
  const button = hit(event, '.code-copy');
  if (!button) return;
  const code = button.closest('.code').querySelector('pre');
  try {
    await navigator.clipboard.writeText(code.textContent);
    button.dataset.state = 'copied';
  } catch {
    // Without the clipboard the text is selected, one key press from copied.
    getSelection().selectAllChildren(code);
    button.dataset.state = 'failed';
  }
  clearTimeout(button.proTimer);
  button.proTimer = setTimeout(() => delete button.dataset.state, 1600);
});

// The colours that fade when the theme turns. Only a registered property has values between two colours.
// No view transition does this: while one runs the browser takes every click away from the page.
const COLOURS = 'well bg surface-1 surface-2 surface-3 line text text-2 text-3 text-4 text-placeholder text-disabled accent accent-press accent-text accent-line on-accent eye ink-on-eye ink cel fur cat-blue success warning danger danger-text on-danger success-quiet warning-quiet danger-quiet chart-series-3'.split(' ');
for (const name of COLOURS) CSS.registerProperty?.({ name: `--${name}`, syntax: '<color>', inherits: true, initialValue: 'transparent' });
const fade = [...COLOURS, 'lit'].map(name => `--${name} var(--dur-near) ease-in-out`).join();

async function fadeColours(theme) {
  const root = document.documentElement;
  root.dataset.turning = '';
  root.style.transition = fade;
  setTheme(theme);
  // Read after the click, not in it: a synchronous style flush delays the next input.
  await new Promise(requestAnimationFrame);
  const ground = () => root.getAnimations().find(a => a.transitionProperty === '--bg');
  const turn = ground();
  if (turn) await Promise.allSettled([turn.finished]);
  if (!ground()) {
    root.style.transition = '';
    delete root.dataset.turning;
  }
}

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  for (const button of all(document, '[data-theme-switch]')) button.setAttribute('aria-pressed', theme === 'light');
}

on('click', (event) => {
  if (!hit(event, '[data-theme-switch]')) return;
  const theme = document.documentElement.dataset.theme === 'light' ? 'dark' : 'light';
  fadeColours(theme);
  try { localStorage.setItem('theme', theme); } catch { /* A sandboxed frame has no storage: the choice lasts as long as the page. */ }
});
setTheme(document.documentElement.dataset.theme ?? 'dark');

function isPressed(event, shortcut) {
  const parts = shortcut.split('+');
  const key = parts.pop();
  const wants = (name) => parts.includes(name);
  return event.key.toLowerCase() === key.toLowerCase() && (event.ctrlKey || event.metaKey) === wants('Control') && event.altKey === wants('Alt')
    && (event.shiftKey === wants('Shift') || !/^[\p{L}]$/u.test(key));
}

const isOnScreen = (element) => {
  const box = element.getBoundingClientRect();
  return element.checkVisibility({ visibilityProperty: true }) && box.bottom > 0 && box.top < innerHeight;
};

/** Whether the key belongs to what has the focus: text to a field, letters and Enter to a list, Enter to a button. */
function isTaken(event) {
  if (event.ctrlKey || event.metaKey || event.altKey) return false;
  if (hit(event, 'input, textarea, select, [contenteditable]')) return true;
  if (event.key === 'Enter') return Boolean(hit(event, 'a, button, summary, [role="tree"]'));
  return /^[\p{L}\p{N}]$/u.test(event.key) && Boolean(hit(event, '[role="tree"], .menu'));
}

// `aria-keyshortcuts` is what a screen reader says, so it is also what the keyboard obeys.
on('keydown', (event) => {
  if (event.defaultPrevented || event.repeat || event.isComposing) return;
  const modal = document.querySelector('dialog:modal');
  if (event.key === 'Escape') {
    hideTip();
    const over = !modal && all(document, '.app, .site').find(paneIsOver);
    if (!over) return;
    event.preventDefault();
    return shutPane(over);
  }
  if (isTaken(event)) return;
  const pressed = all(modal ?? document, '[aria-keyshortcuts]').find((element) =>
    element.getAttribute('aria-keyshortcuts').split(' ').some((shortcut) => isPressed(event, shortcut)) && isOnScreen(element));
  if (!pressed) return;
  event.preventDefault();
  pressed.click();
});
