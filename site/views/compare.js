// Up to six models of one kind side by side: the ruler, the table, then the price history. `arg` is the address's ids, parted by commas.
import { askOf, columnsOf, factOf, kindName, makerName, measureWords, models, modelSpans, perWords, scaleOf, sellerName, today, unit, unitsOf } from '../book.js';
import { priceChart } from '../chart.js';
import { h, icon } from '../dom.js';
import { addDays, costDigits, digits, dollars, exactDollars, list, longDate, NONE, NO_PRICE_TIP, plural, tokens, words } from '../format.js';
import { changeCell, costCell, priceCell, rowOf } from '../models-table.js';
import { wirePalette } from '../palette.js';
import { settle } from '../price.js';
import { bigRuler, legend } from '../ruler.js';
import { dayNotice, settingsLine } from '../settings.js';
import { address, modelAddress, settings } from '../state.js';

const MOST = 6;

function parse(arg) {
  const asked = [...new Set(arg.split(',').filter(Boolean))];
  const found = asked.map((id) => models.get(id)).filter(Boolean);
  const kind = found[0]?.kind ?? '';
  const kept = found.filter((model) => model.kind === kind);
  return { asked: asked.length > 0, missing: asked.filter((id) => !models.has(id)), kind, models: kept.slice(0, MOST), dropped: found.length - kept.length, over: Math.max(0, kept.length - MOST) };
}

let dialog = null;
let adding = { kind: '', ids: [], add() {} };

function addDialog() {
  if (dialog) return dialog;
  dialog = h('dialog', { class: 'palette', id: 'compare-find', 'aria-label': 'Add a model to compare' },
    h('label', { class: 'search' }, icon('search'),
      h('input', { role: 'combobox', 'aria-expanded': 'true', 'aria-controls': 'compare-hits', 'aria-label': 'Search models to add', placeholder: 'Models to add', autocomplete: 'off', spellcheck: 'false' }),
      h('kbd', { class: 'key' }, 'Esc')),
    h('div', { class: 'hits', id: 'compare-hits', role: 'listbox', 'aria-label': 'Hits' }), h('p', { class: 'hits-none', hidden: true }));
  document.body.append(dialog);
  wirePalette(dialog, { onPick: (id) => adding.add(id), only: () => adding.kind, except: () => adding.ids, prefix: 'add' });
  dialog.addEventListener('close', () => { dialog.querySelector('input').value = ''; });
  addEventListener('hashchange', () => { if (dialog.open) dialog.close(); });
  return dialog;
}

/** The units any of these models is priced in at the offer shown, a workload's own first, then the kind's order; not the main unit a non-token kind shows as its price. */
function allUnits(rows, kind, hasCost) {
  const found = new Set();
  for (const row of rows) for (const name of Object.keys(row.shown?.price.prices ?? {})) found.add(name);
  const main = unitsOf(kind)[0];
  const order = [...columnsOf(kind), ...unitsOf(kind)];
  const rank = (name) => (order.includes(name) ? order.indexOf(name) : order.length);
  return [...found].filter((name) => hasCost || name !== main).sort((a, b) => rank(a) - rank(b) || (a < b ? -1 : 1));
}

export function show(main, _side, arg) {
  const pick = parse(arg);
  const box = addDialog();
  const go = (ids) => { location.hash = ids.length ? address(`/compare/${ids.map(encodeURIComponent).join(',')}`) : address('/compare'); };
  adding = { kind: pick.kind, ids: pick.models.map((model) => model.id), add(id) { if (!adding.ids.includes(id) && adding.ids.length < MOST) go([...adding.ids, id]); } };

  if (!pick.models.length) {
    main.replaceChildren(h('article', { class: 'page compare-page' }, pick.asked
      ? h('div', { class: 'empty lost', role: 'alert' }, icon('search'), h('b', null, `No model called ${list(pick.missing)} here`), h('span', null, 'It may have another name, or this index never read it.'), h('a', { class: 'btn', href: address('/') }, 'Show all models'))
      : h('div', { class: 'empty lost' }, icon('layout-grid'), h('b', null, 'Compare models'), h('span', null, 'Pick up to six models of one kind to compare them side by side.'),
        h('button', { class: 'btn btn-main', type: 'button', 'data-opens': box.id }, icon('plus'), 'Add a model'), h('a', { class: 'btn btn-quiet', href: address('/') }, 'Show all models'))));
    return { title: pick.asked ? 'No such model' : 'Compare', update() {} };
  }

  const { kind } = pick;
  const order = pick.models;
  const names = order.map((model) => model.name);
  const heading = names.length === 1 ? `Compare ${names[0]}` : names.join(' ').length <= 44 ? `Compare ${list(names)}` : `Compare ${names.length} models`;
  const title = h('h1', { tabindex: -1 }, heading);
  const notes = [
    pick.missing.length && `No model called ${list(pick.missing)} here.`,
    pick.dropped && `Models of one kind only: the ${kindName(kind)} models are shown.`,
    pick.over && `Six at most: the first six of this kind are shown.`,
  ].filter(Boolean);
  const note = Object.assign(h('p', { class: 'compare-note' }, notes.join(' ')), { hidden: !notes.length });
  const notice = h('div', { class: 'notice-slot' });
  const line = settingsLine({ priceOf: true });
  const axisName = h('p', { class: 'axis-name' });
  const ruler = bigRuler({ onPoint: (id) => point(id) });
  const rulerPart = h('section', { class: 'part', 'aria-label': 'Prices on the scale' }, h('div', { class: 'field-head' }, axisName, legend()), ruler.element);
  const labelBox = h('table', { class: 'compare-names', 'aria-hidden': 'true' });
  const values = h('table', { class: 'compare-values', 'aria-label': 'Models compared' });
  const scroller = h('div', { class: 'compare-scroll', tabindex: 0, role: 'region', 'aria-label': 'Models compared' }, values);
  const more = h('button', { class: 'btn', type: 'button', 'data-opens': box.id, hidden: order.length >= MOST }, icon('plus'), 'Add a model');
  const tablePart = h('section', { class: 'part', 'aria-label': 'Compared side by side' }, h('div', { class: 'compare-box' }, labelBox, scroller),
    h('div', { class: 'compare-foot' }, more, order.length >= MOST && h('span', { class: 'quiet' }, 'Six models at most.')));
  const chart = priceChart();
  const chartPart = h('section', { class: 'part' }, h('h2', null, 'Price over time'), chart.element);
  main.replaceChildren(h('article', { class: 'page compare-page' }, title, note, notice, line.element, rulerPart, tablePart, chartPart));

  let ask = null;
  let scale = null;
  let rows = [];

  function point(id) {
    ruler.point(id);
    chart.point(id);
    for (const one of values.querySelectorAll('[data-id]')) one.classList.toggle('pointed', one.dataset.id === id);
  }
  const remove = (id) => go(adding.ids.filter((one) => one !== id));
  const factValue = (row, name) => row.shown?.offer.facts?.[name] ?? factOf(row.model, name);
  const sizeWord = (size) => (size ? h('span', null, tokens(size)) : h('span', { class: 'none' }, NONE));
  const why = (row) => {
    if (row.first && row.first > ask.date) return 'Not sold yet on this day';
    if (ask.speed !== 'standard') return `No seller has a ${words(ask.speed)} price for it`;
    if (ask.date !== today()) return `Nobody sold it on ${longDate(ask.date)}`;
    return settings.of === 'maker' ? 'Its maker does not sell it here' : NO_PRICE_TIP;
  };

  const tableRows = () => {
    const out = [];
    const push = (label, under, cls, valuesOf, word, way, cell) => {
      const active = valuesOf.map((value, i) => (typeof value === 'number' && !rows[i].gone ? value : null));
      const known = active.filter((value) => value !== null);
      // Two that read alike are alike, and where all are nobody wins.
      const [best, alike] = way === 'low' ? [Math.min(...known), settle] : [Math.max(...known), tokens];
      const wins = active.map((value) => value !== null && alike(value) === alike(best));
      const isWon = wins.filter(Boolean).length < known.length;
      out.push({ label, under, cls, cells: rows.map((row, i) => cell(row, i, isWon && wins[i] && h('span', { class: 'best-word' }, word))) });
    };
    const priceIn = (name) => (row) => row.shown?.price.prices?.[name] ?? null;
    const shownValue = (row) => (row.shown ? row.shown.value : null);
    // What a model is priced in instead of the main unit has rows of its own below.
    const isElsewhere = (row) => !ask.workload && shownValue(row) === null && Object.keys(row.shown?.price.prices ?? {}).length > 0;
    const strong = (row, i, badge) => [badge, isElsewhere(row) ? h('span', { class: 'none' }, NONE) : costCell(row.shown, { exact: !ask.workload, missing: why(row) })];
    if (!rows.every(isElsewhere)) push(ask.workload ? 'Cost' : 'Price', ask.workload ? ask.workload.name : perWords(unitsOf(kind)[0]), 'cost', rows.map(shownValue), 'Cheapest', 'low', strong);
    for (const name of allUnits(rows, kind, Boolean(ask.workload))) push(unit(name).label, unit(name).per ? `$ per ${unit(name).per}` : '$', 'unit', rows.map(priceIn(name)), 'Cheapest', 'low', (row, i, badge) => [badge, priceCell(row.shown?.price, name)]);
    push('Context', '', 'fact', rows.map((row) => factValue(row, 'context') ?? null), 'Largest', 'high', (row, i, badge) => [badge, sizeWord(factValue(row, 'context'))]);
    push('Output limit', '', 'fact', rows.map((row) => factValue(row, 'output') ?? null), 'Largest', 'high', (row, i, badge) => [badge, sizeWord(factValue(row, 'output'))]);
    push('Sellers', '', 'fact', rows.map((row) => row.sellers.length), 'Most', 'high', (row, i, badge) => [badge, row.sellers.length ? plural(row.sellers.length, 'seller') : h('span', { class: 'none' }, NONE)]);
    push('Cheapest at', '', 'fact', rows.map(() => null), '', 'high', (row) => {
      const first = row.sellers[0];
      return first ? h('span', { class: 'at' }, h('span', { class: 'cut' }, sellerName(first.seller)), row.sellers.length > 1 && h('span', { class: 'more' }, `+${row.sellers.length - 1}`)) : h('span', { class: 'none' }, NONE);
    });
    push('Last change', '', 'fact', rows.map(() => null), '', 'high', (row) => changeCell({ ...row, first: row.first && row.first <= ask.date ? row.first : '' }, ask));
    return out;
  };

  const headCell = (row) => {
    const { model } = row;
    return h('th', { scope: 'col', class: 'compare-col', 'data-id': model.id },
      h('a', { class: 'col-name', href: modelAddress(model.id) }, model.name),
      h('div', { class: 'col-meta' }, h('span', { class: 'cut' }, makerName(model.maker)), row.gone && h('span', { class: 'gone-word' }, 'gone'),
        h('button', { class: 'btn btn-icon remove', type: 'button', 'aria-label': `Remove ${model.name}`, 'data-tip': 'Remove', onclick: () => remove(model.id) }, icon('x'))));
  };

  const drawTable = () => {
    const left = scroller.scrollLeft;
    const list_ = tableRows();
    labelBox.replaceChildren(
      h('thead', null, h('tr', { class: 'head' }, h('th', { scope: 'col', class: 'row-name' }))),
      h('tbody', null, list_.map((one) => h('tr', { class: one.cls }, h('th', { scope: 'row', class: 'row-name' }, h('span', { class: 'row-label' }, one.label), one.under && h('span', { class: 'row-under' }, one.under))))));
    values.style.setProperty('--n', rows.length);
    values.replaceChildren(
      h('colgroup', null, rows.map(() => h('col', { style: { width: `calc(100% / ${rows.length})` } }))),
      h('thead', null, h('tr', { class: 'head' }, rows.map(headCell))),
      h('tbody', null, list_.map((one) => h('tr', { class: one.cls }, one.cells.map((cell, i) => h('td', { 'data-id': rows[i].model.id, class: one.cls === 'cost' ? 'strong' : null },
        h('span', { class: 'sr-only' }, `${one.label}: `), cell))))));
    scroller.scrollLeft = left;
  };

  const drawRuler = () => {
    const priced = rows.filter((row) => row.shown && row.shown.value !== null);
    const text = (row) => `${row.shown.price.exact ? '' : '≈'}${ask.workload ? dollars(row.shown.value) : exactDollars(row.shown.value)}`;
    const marks = priced.map((row) => ({ id: row.model.id, label: `${row.model.name}${row.gone ? ' (gone)' : ''}`, tip: row.model.name, text: text(row), value: row.shown.value, own: row.shown.isMaker }));
    rulerPart.hidden = !scale || !marks.length;
    axisName.textContent = measureWords(ask);
    if (!rulerPart.hidden) ruler.show({ scale, title: `${measureWords(ask)}: ${priced.map((row) => `${row.model.name} ${text(row)}`).join(', ')}`, marks });
  };

  const drawChart = () => {
    const lines = rows.flatMap((row) => {
      const spans = modelSpans(row.model, ask, settings.of);
      return spans.length ? [{ id: row.model.id, label: row.model.name, own: false, spans }] : [];
    });
    chartPart.hidden = !lines.length;
    if (!lines.length) return;
    const end = today();
    const starts = lines.flatMap((line) => line.spans.map((span) => span.from)).sort();
    const current = lines.filter((line) => { const last = line.spans.at(-1); return !last.to || last.to > end; });
    const least = current.length ? Math.min(...current.map((line) => settle(line.spans.at(-1).value))) : null;
    for (const line of lines) line.best = current.includes(line) && settle(line.spans.at(-1).value) === least;
    chart.show({
      lines, from: starts[0] < end ? starts[0] : addDays(end, -1), to: end, title: measureWords(ask),
      write: (value) => (value === 0 ? '$0' : `$${ask.workload ? costDigits(value) : digits(value)}`),
    });
  };

  const update = () => {
    ask = askOf(settings, kind);
    scale = scaleOf(kind, ask);
    rows = order.map((model) => rowOf(model, ask, { of: settings.of }));
    line.sync(kind);
    notice.replaceChildren(...[dayNotice(longDate)].filter(Boolean));
    drawRuler();
    drawTable();
    drawChart();
  };

  values.addEventListener('pointerover', (event) => {
    const cut = event.target.closest('.cut');
    if (cut && (cut.scrollWidth > cut.clientWidth || cut.scrollHeight > cut.clientHeight)) cut.dataset.tip = cut.textContent;
    point(event.target.closest('[data-id]')?.dataset.id ?? null);
  });
  values.addEventListener('pointerleave', () => point(null));

  return { title: heading, update };
}
