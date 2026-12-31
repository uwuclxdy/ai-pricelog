// The table of models. Its head stands outside of what scrolls, so both are grids over the same columns.
import { columnsOf, data, evaluate, factOf, firstSeen, isLive, lastDay, lastMove, makerName, ownPrice, pricedUnit, sellerName, soldOn, unit } from './book.js';
import { h, icon } from './dom.js';
import { ago, costDigits, dayNumber, digits, exactDollars, NONE, noPriceWords, NO_PRICE_TIP, percent, plural, tokens, words } from './format.js';
import { onWidth, placer, ROW, rowRuler, textWidth } from './ruler.js';
import { modelAddress } from './state.js';

const NARROW = matchMedia('(max-width: 899px)');
const NAME_LEAST = 250;
const NAME_TIGHT = 200;
const RULER = 180;
const RULER_LEAST = 110;
const RULER_MOST = 460;
const NEW_DAYS = 14;

/** A number that lines up at its decimal point with the others of its column; `tip` holds what rounding took away. */
export function aligned(text, tip) {
  const places = text.includes('.') ? text.length - text.indexOf('.') - 1 : -1;
  return h('span', { class: tip ? 'n tipped' : 'n', style: { '--d': places }, 'data-tip': tip }, text);
}
export function priceCell(price, name) {
  const value = price?.prices[name];
  if (typeof value !== 'number') return h('span', { class: 'none' }, NONE);
  if (value === 0) return aligned('0');
  const text = digits(value);
  return aligned(text, Number(text) === value ? undefined : `Exactly $${value}`);
}
const unknownTip = (price) => (price.exact ? undefined : `Price also depends on ${price.unknown.join(', ')}`);
/** The number a quote is compared by, with its dollar sign; words where there is none. */
export function costCell(found, { exact = false, missing = '' } = {}) {
  if (!found) return h('span', { class: 'none tipped', 'data-tip': missing || null }, NONE);
  const { price, value } = found;
  if (value === null) {
    const reason = price.no_price ?? 'not_stated';
    return h('span', { class: 'none tipped', 'data-tip': reason === 'not_stated' ? NO_PRICE_TIP : undefined }, noPriceWords(reason));
  }
  if (value === 0) return h('span', { class: 'free tipped', 'data-tip': unknownTip(price) }, price.exact ? 'Free' : '≈ Free');
  const text = exact ? digits(value) : costDigits(value);
  return aligned(`${price.exact ? '' : '≈'}$${text}`, unknownTip(price));
}
/** "-17 %" with its arrow: down in the colour of good news, up in the other. */
export function moveWords(ratio) {
  const down = ratio < 1;
  return h('span', { class: `move ${down ? 'is-down' : 'is-up'}` }, icon(down ? 'arrow-down' : 'arrow-up'), Number.isFinite(ratio) ? percent(ratio) : 'no longer free');
}

/** One row's data: the model under the question asked, or as it was on its last day when nobody sells it any more. */
export function rowOf(model, ask, limits) {
  const now = evaluate(model, ask, limits);
  const first = firstSeen(model);
  const ended = lastDay(model);
  if (now.sellers.length || isLive(model) || soldOn(model, ask.date) || (first && first > ask.date) || ended > ask.date) return { ...now, first };
  return { ...evaluate(model, { ...ask, date: ended }, limits), first, gone: ended };
}

const contextCol = new Map();
/** A tab shows the Context column when at least a third of its live models state a context. */
function hasContext(kind) {
  if (!contextCol.has(kind)) {
    const live = data.models.filter((model) => model.kind === kind && isLive(model));
    contextCol.set(kind, live.length > 0 && live.filter((model) => (factOf(model, 'context') ?? 0) > 0).length * 3 >= live.length);
  }
  return contextCol.get(kind);
}

function columns(kind, ask, scale) {
  const units = columnsOf(kind);
  const hasCost = Boolean(ask.workload);
  const low = (value) => value ?? null;
  return [
    { key: 'pick', width: 34, label: '', drop: 0 },
    { key: 'name', width: NAME_LEAST, label: 'Model', sort: (row) => row.model.name.toLowerCase() },
    ...units.map((name, turn) => ({
      key: `u.${name}`, width: hasCost ? 76 : 104, pad: true, unit: name, label: name === 'cache_read' ? 'Cached' : unit(name).label, class: !hasCost && turn === 0 ? 'num strong' : 'num', under: unit(name).per ? `$ per ${unit(name).per}` : '$',
      drop: hasCost ? (name === 'cache_read' ? 1 : 0) : turn >= 2 ? 1 : 0, sort: (row) => low(row.shown?.price.prices[name]),
    })),
    hasCost && { key: 'cost', width: 94, pad: true, label: 'Cost', class: 'num strong', under: ask.workload.name, sort: (row) => low(row.shown?.value) },
    scale && { key: 'sellers', width: RULER + 24, label: 'Sellers’ prices', class: 'ruler', drop: 2, first: -1, sort: (row) => row.sellers.length },
    { key: 'at', width: 132, label: scale ? 'Cheapest at' : 'Sold at', drop: 3, sort: (row) => (row.sellers[0] ? sellerName(row.sellers[0].seller).toLowerCase() : null) },
    hasContext(kind) && { key: 'context', width: 66, pad: true, label: 'Context', class: 'num context', drop: 5, first: -1, sort: (row) => contextOf(row) ?? null },
    { key: 'changed', width: 100, label: 'Changed', class: 'num', drop: 4, first: -1, sort: (row) => changeOf(row, ask).day },
  ].filter(Boolean);
}
const contextOf = (row) => row.shown?.offer.facts?.context ?? factOf(row.model, 'context');
function changeOf(row, ask) {
  if (row.gone) return { day: dayNumber(row.gone), gone: row.gone };
  row.move ??= row.shown ? lastMove(row.shown.offer, ask) ?? 'none' : 'none';
  if (row.move !== 'none') return { day: dayNumber(row.move.date), ...row.move };
  return row.first && dayNumber(ask.date) - dayNumber(row.first) <= NEW_DAYS ? { day: dayNumber(row.first), isNew: true, date: row.first } : { day: null };
}

export function changeCell(row, ask) {
  const change = changeOf(row, ask);
  if (change.gone) return h('span', { class: 'quiet' }, `gone ${ago(change.gone, ask.date)}`);
  if (change.isNew) return [h('span', { class: 'new' }, 'new'), h('span', { class: 'ago' }, ago(change.date, ask.date))];
  return change.date ? [moveWords(change.ratio), h('span', { class: 'ago' }, ago(change.date, ask.date))] : h('span', { class: 'none' }, NONE);
}

/**
 * `show(rows, {kind, ask, scale, sort, picked, limits})` draws rows made by `rowOf` with these limits. `sort` is a column's key, `-` in front turns it.
 * `onPick(id, isOn)` hears the checkboxes, `onSort(sort)` the heads, `onPoint(id)` the pointer.
 */
export function modelsTable({ label, onPick, onSort, onPoint }) {
  let shown = null;
  let wanted = [];
  let current = null;
  let ruler = RULER;
  const cache = new Map();
  let cacheOf = '';
  const head = h('div', { class: 'grid-head', role: 'rowgroup' });
  const body = h('div', { class: 'grid-body', role: 'rowgroup' });
  const element = h('div', { class: 'grid', role: 'table', 'aria-label': label }, head, body);

  const fit = (width) => {
    const all = columns(shown.kind, shown.ask, shown.scale).filter((one) => onPick || one.key !== 'pick');
    const side = parseFloat(getComputedStyle(element).getPropertyValue('--side')) || 0;
    const room = width - 2 * side;
    const [PAD, PAD_LEAST, AGE] = [24, 12, 44];
    let [pad, age, rulerWidth, nameWidth] = [PAD, true, RULER, NAME_LEAST];
    const adjust = () => all.map((one) => {
      let next = one.width;
      if (one.key === 'name') next = nameWidth;
      if (one.pad) next -= PAD - pad;
      if (one.key === 'changed' && !age) next -= AGE;
      if (one.key === 'sellers') next = rulerWidth + 24;
      return { ...one, width: next };
    });
    const sum = (list) => list.reduce((total, one) => total + one.width, 0);
    let cols = adjust();
    if (sum(cols) <= room) {
      // Names need little more than the least; what a wide screen has left makes the rulers finer.
      const spare = room - sum(cols) - 80;
      rulerWidth = Math.round(Math.max(RULER, Math.min(RULER_MOST, RULER + spare * 0.62)));
      cols = adjust();
    } else {
      rulerWidth = RULER_LEAST;
      cols = adjust();
      if (sum(cols) <= room) {
        const spare = room - sum(cols) - 24;
        rulerWidth = Math.round(Math.max(RULER_LEAST, Math.min(RULER, RULER_LEAST + spare * 0.62)));
        cols = adjust();
      }
    }
    if (sum(cols) > room) {
      const numeric = cols.filter((one) => one.pad).length || 1;
      pad = PAD - Math.min(PAD - PAD_LEAST, Math.max(1, Math.ceil((sum(cols) - room) / numeric)));
      cols = adjust();
    }
    if (sum(cols) > room) {
      age = false;
      cols = adjust();
    }
    if (sum(cols) > room) {
      nameWidth = NAME_TIGHT;
      cols = adjust();
    }
    for (let weight = 5; weight > 0 && sum(cols) > room; weight -= 1) {
      for (const one of cols.filter((each) => each.drop === weight).reverse()) {
        if (sum(cols) <= room) break;
        cols = cols.filter((each) => each !== one);
      }
    }
    ruler = rulerWidth;
    element.style.setProperty('--pad', `${pad}px`);
    element.classList.toggle('is-tight', !age);
    return cols;
  };

  const sortButton = (one) => {
    const [key, turned] = [shown.sort.replace(/^-/, ''), shown.sort.startsWith('-')];
    const isOn = key === one.key;
    const isDown = (one.first === -1) !== turned;
    const press = () => onSort(!isOn ? one.key : shown.sort === one.key ? `-${one.key}` : '');
    const mark = isOn && icon(isDown ? 'arrow-down' : 'arrow-up');
    const label = h('span', null, one.label);
    return h('div', { class: `cell ${one.class ?? ''}`, role: 'columnheader', 'aria-sort': isOn ? (isDown ? 'descending' : 'ascending') : 'none' },
      h('button', { type: 'button', class: 'sort', 'data-key': one.key, onclick: press }, ...(one.class?.includes('num') ? [mark, label] : [label, mark])));
  };
  const drawHead = (all) => {
    const focused = document.activeElement?.closest?.('.grid-head') === head && document.activeElement.dataset.key;
    const top = all.map((one) => (one.sort ? sortButton(one) : h('div', { class: 'cell', role: 'columnheader' }, h('span', { class: 'sr-only' }, 'Compare'))));
    const under = [];
    for (const [turn, one] of all.entries()) {
      const last = under.at(-1);
      if (one.unit && last?.text === one.under) last.end = turn + 2;
      else if (one.under || one.key === 'sellers') under.push({ text: one.under, start: turn + 1, end: turn + 2, isUnit: one.unit, isScale: one.key === 'sellers', per: one.unit ? unit(one.unit).per : null });
    }
    // A label under a column never runs into the one before it: it shortens to the room the columns leave it.
    const underText = (one, at) => {
      if (!one.isUnit || !one.per) return one.text;
      const prev = under.slice(0, at).findLast((each) => !each.isScale);
      if (!prev) return `$ per ${one.per}`;
      const span = all.slice(prev.end - 1, one.end - 1).reduce((total, each) => total + each.width, 0);
      const fits = (text) => textWidth(text, '400 11px Onest') <= span - 4;
      const bare = one.per.replace(/\s+(?:of|per)\s.*$/, '');
      return [`$ per ${one.per}`, `$ / ${bare}`, `$ / ${bare.split(/[\s-]/)[0]}`].find(fits) ?? `$ / ${bare}`;
    };
    head.replaceChildren(h('div', { class: 'grid-row', role: 'row' }, top),
      h('div', { class: 'grid-under', 'aria-hidden': 'true' }, under.map((one, at) => h('div', { class: one.isScale ? 'cell ruler' : `cell num${one.end - one.start > 1 ? ' spans' : ''}`, style: { 'grid-column': `${one.start} / ${one.end}` } }, one.isScale ? scaleHead(shown.scale, ruler) : underText(one, at)))));
    if (focused) head.querySelector(`[data-key="${CSS.escape(focused)}"]`)?.focus();
  };

  const hiddenTip = (row, all) => {
    const prices = row.shown?.price.prices ?? {};
    return Object.keys(prices).filter((name) => !all.some((each) => each.unit === name)).map((name) => pricedUnit(name, prices[name])).join(', ');
  };
  const ownSpan = (own, tip) => h('span', { class: 'tipped own-units', 'data-tip': tip },
    h('span', { class: 'own-name' }, unit(own.name).label), h('span', { class: 'own-price' }, exactDollars(own.value)));
  const withTip = (cell, tip) => {
    if (!tip) return cell;
    cell.classList.add('tipped');
    cell.dataset.tip = cell.dataset.tip ? `${cell.dataset.tip}; ${tip}` : tip;
    return cell;
  };
  const drawRow = (row, all) => {
    const { model, shown: found, priced, sellers } = row;
    const maker = makerName(model.maker);
    const more = new Set(sellers.map((one) => one.seller)).size - 1;
    const link = h('a', { class: 'row-link', href: modelAddress(model.id), tabindex: -1 }, model.name);
    const cells = {
      pick: () => h('label', { class: 'check' }, h('input', { type: 'checkbox', tabindex: -1, 'aria-label': `Compare ${model.name}`, onchange: (event) => onPick(model.id, event.target.checked) })),
      name: () => [link, h('span', { class: 'maker' }, maker)],
      cost: () => withTip(costCell(found, { missing: whyNone() }), hiddenTip(row, all)),
      sellers: () => priced.length > 0 && rowRuler(shown.scale, priced, ruler),
      at: () => (sellers[0] ? [h('span', { class: 'cut' }, sellerName(sellers[0].seller)), more > 0 && h('span', { class: 'more' }, `+${more}`)] : h('span', { class: 'none' }, NONE)),
      context: () => { const size = contextOf(row); return size ? tokens(size) : h('span', { class: 'none' }, NONE); },
      changed: () => changeCell(row, shown.ask),
    };
    if (NARROW.matches) {
      const own = !shown.ask.workload && found && found.value === null ? ownPrice(found, model.kind) : null;
      const cost = own ? ownSpan(own, own.tip)
        : found?.value === undefined || shown.ask.workload || found.value === null ? costCell(found) : costCell(found, { exact: true });
      return h('div', { class: row.gone ? 'grid-row two gone' : 'grid-row two', role: 'row', 'data-id': model.id },
        h('div', { class: 'cell name', role: 'cell' }, link), h('div', { class: 'cell num strong', role: 'cell' }, cost),
        h('div', { class: 'cell sub', role: 'cell' }, [maker, sellers.length ? plural(sellers.length, 'seller') : ''].filter(Boolean).join(' · ')),
        shown.scale && innerWidth > 560 && h('div', { class: 'cell ruler', role: 'cell' }, priced.length > 0 && rowRuler(shown.scale, priced, Math.min(420, body.clientWidth - 380), 20)),
        h('div', { class: 'cell sub num', role: 'cell' }, changeCell(row, shown.ask)));
    }
    return h('div', { class: row.gone ? 'grid-row gone' : 'grid-row', role: 'row', 'data-id': model.id },
      all.map((one) => h('div', { class: `cell ${one.class ?? one.key}`, role: 'cell' }, one.unit ? unitCell(row, one, all) : cells[one.key]())));
  };
  const whyNone = () => (shown.limits?.of === 'maker' ? 'Its maker does not sell it here' : shown.ask.speed === 'standard' ? '' : `No seller has a ${words(shown.ask.speed)} price for it`);
  const unitCell = (row, one, all) => {
    const prices = row.shown?.price.prices ?? {};
    if (one.class === 'num strong') {
      const tip = hiddenTip(row, all);
      if (row.shown && one.unit in prices) return withTip(costCell(row.shown, { exact: true }), tip);
      const own = ownPrice(row.shown, row.model.kind);
      // A price that has a column of its own stands there and nowhere else.
      if (own && !all.some((each) => each.unit === own.name)) return withTip(ownSpan(own), tip);
      return own ? priceCell(row.shown.price, one.unit) : costCell(row.shown, { missing: whyNone() });
    }
    return priceCell(row.shown?.price, one.unit);
  };

  const makeCurrent = (row) => {
    for (const control of current?.querySelectorAll('.row-link, input') ?? []) control.tabIndex = -1;
    current = row;
    for (const control of current?.querySelectorAll('.row-link, input') ?? []) control.tabIndex = 0;
  };

  const draw = (width) => {
    if (!shown) return;
    const { ask, kind, scale } = shown;
    const all = fit(width);
    const version = JSON.stringify([kind, ask.date, ask.hour, ask.speed, ask.promptTokens, ask.workload, Math.floor(ask.minute / 5), shown.limits, all.map((one) => one.key), ruler, NARROW.matches && width]);
    if (version !== cacheOf) cache.clear();
    cacheOf = version;
    element.style.setProperty('--cols', all.map((one) => (one.key === 'name' ? 'minmax(0, 1fr)' : `${one.width}px`)).join(' '));
    drawHead(all);
    const key = shown.sort.replace(/^-/, '');
    const by = columns(kind, ask, scale).find((one) => one.key === key);
    const way = by && (by.first === -1) !== shown.sort.startsWith('-') ? -1 : 1;
    if (by) {
      const measured = new Map(wanted.map((row) => [row, by.sort(row)]));
      wanted = [...wanted].sort((a, b) => {
        const [x, y] = [measured.get(a), measured.get(b)];
        // What is not known stands last whichever way the column is turned.
        if (x === null || y === null) return (x === null) - (y === null);
        return (x < y ? -1 : x > y ? 1 : 0) * way;
      });
    }
    const elements = wanted.map((row) => {
      if (!cache.has(row.model.id)) cache.set(row.model.id, drawRow(row, all));
      return cache.get(row.model.id);
    });
    const active = body.contains(document.activeElement) ? document.activeElement.closest('.grid-row')?.dataset.id : null;
    const wasBox = document.activeElement?.matches?.('input');
    // Taking rows out and in again scrolls to the top, which only another list may do.
    const top = elements.every((one, turn) => one.dataset.id === body.children[turn]?.dataset.id) ? body.scrollTop : 0;
    body.replaceChildren(...elements);
    body.scrollTop = top;
    makeCurrent(elements.find((one) => one.dataset.id === active) ?? elements[0] ?? null);
    if (active && current?.dataset.id === active) current.querySelector(wasBox ? 'input' : '.row-link')?.focus({ preventScroll: true });
    markPicked();
  };
  const markPicked = () => {
    const isFull = shown.picked?.size >= 6;
    for (const box of body.querySelectorAll('.check > input')) {
      const id = box.closest('.grid-row').dataset.id;
      box.checked = Boolean(shown.picked?.has(id));
      box.disabled = isFull && !box.checked;
      box.parentElement.toggleAttribute('data-tip', box.disabled);
      if (box.disabled) box.parentElement.dataset.tip = 'Six at most';
    }
  };
  const redraw = onWidth(element, draw);
  NARROW.addEventListener('change', redraw);

  body.addEventListener('click', (event) => {
    if (event.target.closest('a, label, input') || String(getSelection())) return;
    event.target.closest('.grid-row')?.querySelector('.row-link').click();
  });
  body.addEventListener('auxclick', (event) => {
    if (event.button !== 1 || event.target.closest('a, label')) return;
    const link = event.target.closest('.grid-row')?.querySelector('.row-link');
    if (link) open(link.href, '_blank', 'noopener');
  });
  body.addEventListener('focusin', (event) => { const row = event.target.closest('.grid-row'); if (row !== current) makeCurrent(row); });
  body.addEventListener('keydown', (event) => {
    const row = event.target.closest('.grid-row');
    const next = { ArrowDown: row?.nextElementSibling, ArrowUp: row?.previousElementSibling, Home: body.firstElementChild, End: body.lastElementChild }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    next?.querySelector(event.target.matches('input') ? 'input' : '.row-link').focus();
  });
  let over = null;
  body.addEventListener('pointerover', (event) => {
    const row = event.target.closest('.grid-row');
    const link = event.target.closest('.row-link') ?? (event.target.closest('.cell.name') && row.querySelector('.row-link'));
    if (link) {
      if (link.scrollWidth > link.clientWidth) link.dataset.tip = link.textContent;
      else delete link.dataset.tip;
    }
    if (row?.dataset.id !== over) onPoint?.(over = row?.dataset.id ?? null);
  });
  body.addEventListener('pointerleave', () => { over = null; onPoint?.(null); });

  let pointedRow = null;
  return {
    element, head, body,
    show(rows, next) { wanted = rows; shown = next; redraw(); },
    pick(picked) { shown.picked = picked; markPicked(); },
    /** Marks the row of a model that is pointed at somewhere else. */
    point(id) {
      pointedRow?.classList.remove('pointed');
      pointedRow = id ? cache.get(id) : null;
      pointedRow?.classList.add('pointed');
    },
    /** Puts the focus on a model's row, or on the first one. */
    enter(id) { (body.querySelector(`[data-id="${CSS.escape(id ?? '')}"]`) ?? current)?.querySelector('.row-link').focus({ preventScroll: Boolean(id) }); },
  };
}

/** The decades of the scale over the column of rulers, so that a tick can be read without a legend. */
function scaleHead(scale, width) {
  const x = placer(scale, width, ROW);
  const majors = scale.ticks.filter((tick) => tick.major);
  const ends = majors.length > 2 ? majors.filter((_, turn) => width / majors.length > 46 || turn % 2 === (majors.length + 1) % 2) : majors;
  return h('span', { class: 'scale-head', style: { width: `${width}px` } }, ends.map((tick) => h('span', { style: { left: `${x(tick.value)}px` } }, tick.label)));
}

export const newestFirst = (a, b) => (a.first < b.first ? 1 : a.first > b.first ? -1 : b.sellers.length - a.sellers.length || (a.model.name < b.model.name ? -1 : 1));
