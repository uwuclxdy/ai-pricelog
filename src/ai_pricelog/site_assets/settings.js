// The settings every view shares, as a side beside the models and as one line of controls anywhere else.
import { firstDate, hasWorkload, makerName, sellerName, speeds, today, WORKLOADS, workloadOf } from './book.js';
import { h, icon, newId } from './dom.js';
import { readTokens, shortTokens, tokens, words } from './format.js';
import { isDefault, LIST_KEYS, reset, set, settings, SHARED_KEYS } from './state.js';

const PARTS = [['in', 'Input', 'input'], ['cached', 'Cached input', 'cached'], ['out', 'Output', 'output']];
const HOURS = [['now', 'Right now'], ['cheap', 'Cheapest hours'], ['peak', 'Peak hours']];
const presets = [...Object.entries(WORKLOADS).map(([key, one]) => [key, one.name]), ['custom', 'Custom']];
const speedNames = [['standard', 'Standard'], ...speeds.map((speed) => [speed, words(speed)])];

const wrap = (label, control, id, extra) => h('div', { class: `set ${extra ?? ''}` }, h('label', { for: id }, label), control);

/** A choice of one, bound to a setting. `options()` gives `[value, label]` pairs and is asked again at every sync. */
function choice(key, label, options, change = (value) => ({ [key]: value }), extra = '') {
  const id = newId(key);
  const select = h('select', { class: 'input', id, onchange: () => set(change(select.value)) });
  let was = '';
  return {
    element: wrap(label, h('span', { class: 'select' }, select, icon('chevron-down')), id, extra),
    sync() {
      const now = options();
      if (JSON.stringify(now) !== was) select.replaceChildren(...now.map(([value, text]) => h('option', { value }, text)));
      was = JSON.stringify(now);
      select.value = String(settings[key]);
    },
  };
}

const chooseWork = (work) => {
  const { input, cached, output } = workloadOf(settings);
  return work === 'custom' ? { work, in: input, cached, out: output } : { work };
};

function amount(label, read, change) {
  const id = newId('tokens');
  const input = h('input', { class: 'input num', id, inputmode: 'decimal', autocomplete: 'off', spellcheck: 'false', 'aria-describedby': `${id}-e` });
  input.addEventListener('input', () => {
    const value = readTokens(input.value);
    input.setAttribute('aria-invalid', value === null);
    if (value !== null) set(change(value), { soon: true });
  });
  input.addEventListener('blur', () => { input.removeAttribute('aria-invalid'); input.value = shortTokens(read()); });
  return {
    element: h('div', { class: 'set is-short' }, h('label', { for: id }, label), h('span', { class: 'amount' }, input), h('p', { class: 'field-error', id: `${id}-e` }, 'Enter a number like 1.5M or 200k.')),
    sync() { if (document.activeElement !== input) input.value = shortTokens(read()); },
  };
}
const part = ([key, label, name]) => amount(label, () => workloadOf(settings)[name], (value) => ({ ...chooseWork('custom'), work: 'custom', [key]: value }));

function day() {
  const id = newId('on');
  const input = h('input', { class: 'input', type: 'date', id, min: firstDate });
  input.addEventListener('change', () => {
    const value = input.value;
    set({ on: value && value >= firstDate && value < today() ? value : '' });
    input.value = settings.on || today();
  });
  return { element: wrap('On', input, id), sync() { input.max = today(); if (document.activeElement !== input) input.value = settings.on || today(); } };
}

/** The presets as rows, one chosen: a list box with its keys. */
function presetRows() {
  const rows = presets.map(([key, name]) => h('button', { class: 'row', type: 'button', role: 'option', 'data-key': key, onclick: () => set(chooseWork(key)) },
    h('span', { class: 'name' }, name)));
  const element = h('div', { class: 'side presets', role: 'listbox', 'aria-label': 'Workload' }, rows);
  element.addEventListener('keydown', (event) => {
    const at = rows.indexOf(event.target.closest('.row'));
    const next = { ArrowUp: at - 1, ArrowDown: at + 1, Home: 0, End: rows.length - 1 }[event.key];
    if (next === undefined || !rows[next]) return;
    event.preventDefault();
    rows[next].focus();
    rows[next].click();
  });
  return {
    element,
    sync() {
      for (const row of rows) {
        const isOn = row.dataset.key === settings.work;
        if (row.getAttribute('aria-selected') !== String(isOn)) row.setAttribute('aria-selected', isOn);
        row.tabIndex = isOn ? 0 : -1;
      }
    },
  };
}

const counted = (all, rows, name) => [['', all], ...rows.map(([key, count]) => [key, `${name(key)} (${count})`])];

/**
 * The side of the models page. `sync({kind, makers, sellers})` brings it up to date, the last two being `[key, count]`
 * pairs of what the kind on the screen has.
 */
export function settingsSide() {
  let around = { kind: '', makers: [], sellers: [] };
  const work = [presetRows(), ...PARTS.map(part), amount('Tokens per request', () => settings.size, (size) => ({ size }))];
  const price = [
    choice('speed', 'Speed', () => speedNames),
    choice('hour', 'Hour', () => HOURS),
    day(),
    choice('of', 'Price of', () => [['cheapest', 'Cheapest seller'], ['maker', 'The maker']]),
  ];
  const id = newId('gone');
  const gone = h('input', { type: 'checkbox', role: 'switch', id, onchange: () => set({ gone: gone.checked }) });
  const show = [
    choice('maker', 'Maker', () => counted('All', around.makers, makerName)),
    choice('seller', 'Seller', () => counted('All', around.sellers, sellerName)),
    choice('context', 'Context at least', () => [[0, 'Any'], ...[32000, 128000, 200000, 1000000].map((size) => [size, tokens(size)])], (value) => ({ context: Number(value) }), 'is-short'),
    { element: h('label', { class: 'check' }, 'Models no longer sold', gone), sync() { gone.checked = settings.gone; } },
  ];
  const group = (label, controls) => h('section', { 'aria-label': label }, h('h2', { class: 'label' }, label), controls.map((one) => one.element));
  const workload = group('Workload', work);
  const back = h('button', { class: 'btn btn-quiet', type: 'button', onclick: () => reset([...SHARED_KEYS, 'maker', 'seller', 'context', 'gone', 'sort']) }, icon('undo-2'), 'Reset');
  const done = h('button', { class: 'btn narrow', type: 'button', 'data-pane-button': true, 'aria-controls': 'side', 'aria-expanded': 'true' }, 'Show the models');
  const element = h('div', { class: 'settings work fades-y' }, workload, group('Price as', price), group('Show', show), h('div', { class: 'settings-foot' }, back, done));
  return {
    element,
    sync(next) {
      around = next;
      workload.hidden = !hasWorkload(around.kind);
      for (const one of [...work, ...price, ...show]) one.sync();
      back.hidden = isDefault([...SHARED_KEYS, ...LIST_KEYS.filter((key) => ['maker', 'seller', 'context', 'gone', 'sort'].includes(key))]);
    },
  };
}

/** The same settings as one line, for a page about models of one kind: `sync(kind)` brings it up to date. `priceOf` adds the choice of seller. */
export function settingsLine({ priceOf = false } = {}) {
  const work = choice('work', 'Workload', () => presets, chooseWork);
  const parts = PARTS.map(part);
  const rest = [choice('speed', 'Speed', () => speedNames), choice('hour', 'Hour', () => HOURS), day(),
    priceOf && choice('of', 'Price of', () => [['cheapest', 'Cheapest seller'], ['maker', 'The maker']])].filter(Boolean);
  const custom = h('div', { class: 'line-parts' }, parts.map((one) => one.element));
  const element = h('div', { class: 'settings-line work', role: 'group', 'aria-label': 'How to price it' }, work.element, custom, rest.map((one) => one.element));
  return {
    element,
    sync(kind) {
      for (const one of [work, ...parts, ...rest]) one.sync();
      work.element.hidden = !hasWorkload(kind);
      custom.hidden = !hasWorkload(kind) || settings.work !== 'custom';
    },
  };
}

/** The line above a view while it shows another day than today; null today. */
export function dayNotice(longDate) {
  if (!settings.on) return null;
  return h('p', { class: 'day-notice' }, icon('info'), h('span', null, `Prices on ${longDate(settings.on)}`), h('button', { class: 'btn btn-quiet', type: 'button', onclick: () => reset(['on']) }, 'Back to today'));
}
