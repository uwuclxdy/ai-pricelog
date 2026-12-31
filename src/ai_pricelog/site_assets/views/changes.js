// Changes: the last 30 days at a glance, 26 weeks of bars, and every change by day.
import { askOf, data, makerName, scaleOf, sellerName, today, unit } from '../book.js';
import { changeRow } from '../change-list.js';
import { changesOf } from '../changes.js';
import { h, icon, s } from '../dom.js';
import { addDays, dayNumber, digits, longDate, plural, shortDate } from '../format.js';
import { moveWords } from '../models-table.js';
import { onWidth } from '../ruler.js';
import { address, modelAddress, route, settings } from '../state.js';

const WEEKS = 26, PAGE = 100, HEIGHT = 236, MIDDLE = 110, PEAK = 84;
const TABS = [['all', 'All'], ['cheaper', 'Cheaper'], ['dearer', 'Dearer'], ['new', 'New'], ['gone', 'Gone']];
// A new seller or a seller back after a gap is a new listing to the reader of this page.
const TAB_TYPES = { cheaper: ['cheaper'], dearer: ['dearer'], new: ['new', 'seller', 'back'], gone: ['gone'] };
const size = (ratio) => (ratio === undefined ? -1 : ratio === 0 || ratio === Infinity ? 99 : Math.abs(Math.log(ratio)));

export const tally = (rows) => {
  const count = { all: rows.length, cheaper: 0, dearer: 0, new: 0, gone: 0 };
  for (const row of rows) {
    const key = TAB_TYPES.new.includes(row.type) ? 'new' : row.type;
    if (key !== 'all' && key in count) count[key] += 1;
  }
  return count;
};
export const countsOf = (rows, day) => tally(rows.filter((row) => row.date >= addDays(day, -30) && row.date <= day));
export const inTab = (row, tab) => !TAB_TYPES[tab] || TAB_TYPES[tab].includes(row.type);

/** One bar per week counted back from `day`: the newest ends on `day`, the oldest starts 25 weeks and a day earlier. */
export function weeklyBars(rows, day, weeks = WEEKS) {
  const bars = [];
  for (let turn = weeks - 1; turn >= 0; turn -= 1) {
    const end = addDays(day, -turn * 7); bars.push({ start: addDays(end, -6), end, cheaper: 0, dearer: 0 });
  }
  const endDay = dayNumber(day);
  for (const row of rows) {
    const back = endDay - dayNumber(row.date);
    if ((row.type === 'cheaper' || row.type === 'dearer') && back >= 0 && back < weeks * 7) bars[weeks - 1 - Math.floor(back / 7)][row.type] += 1;
  }
  return bars;
}

/** The largest price move of a range (the last 30 days by default), a price leaving or coming to free counted as the largest there is. */
export function biggest(rows, day, from = addDays(day, -30), to = day) {
  let best = null;
  for (const row of rows) {
    if (row.date < from || row.date > to || (row.type !== 'cheaper' && row.type !== 'dearer')) continue;
    const ratio = row.moves[0]?.ratio; if (ratio === undefined) continue;
    const score = size(ratio);
    if (!best || score > best.score || (score === best.score && row.date > best.row.date)) best = { score, row };
  }
  return best?.row ?? null;
}

/** The rows grouped by day, the largest move of each day first; rows of equal size keep the order they came in. */
export function byDay(rows) {
  const days = [];
  for (const row of rows) {
    if (!days.length || days.at(-1).date !== row.date) days.push({ date: row.date, rows: [] });
    days.at(-1).rows.push(row);
  }
  return days.map(({ date, rows: found }) => ({ date, rows: found.map((row, turn) => [size(row.moves[0]?.ratio), turn, row]).sort((a, b) => b[0] - a[0] || a[1] - b[1]).map((one) => one[2]) }));
}

export function weekWords({ start, end }) {
  const [a, b] = [longDate(start).split(' '), longDate(end).split(' ')];
  return a[1] === b[1] ? `${a[0]} to ${b[0]} ${b[1]} ${b[2]}` : a[2] === b[2] ? `${a[0]} ${a[1]} to ${b[0]} ${b[1]} ${b[2]}` : `${a[0]} ${a[1]} ${a[2]} to ${b[0]} ${b[1]} ${b[2]}`;
}
const dayName = (date, day) => (date === day ? 'Today' : date === addDays(day, -1) ? 'Yesterday' : longDate(date));
const money = (value) => (value === undefined ? '–' : value === 0 ? 'free' : `$${digits(value)}`);

/* ---------- the weekly bars ---------- */

function weekBars(bars, onPick) {
  const box = h('div', { class: 'weeks-chart' });
  let chosen = '';
  const draw = (width) => {
    const most = Math.max(1, ...bars.map((one) => Math.max(one.cheaper, one.dearer))), slot = width / bars.length;
    const bar = Math.max(6, Math.min(18, slot * 0.46)), height = (count) => (count ? Math.max(2, (count / most) * PEAK) : 0);
    const months = [];
    let was = '';
    bars.forEach((one, turn) => {
      const month = one.start.slice(0, 7);
      if (month !== was) months.push({ turn, text: `${shortDate(one.start).split(' ')[1]}${turn === 0 || month.endsWith('-01') ? ` ${one.start.slice(0, 4)}` : ''}` }); was = month;
    });
    const groups = bars.map((one, turn) => {
      const cx = (turn + 0.5) * slot, x = cx - bar / 2, [down, up] = [height(one.cheaper), height(one.dearer)];
      const words = `${weekWords(one)}: ${one.cheaper} cheaper, ${one.dearer} dearer`;
      return s('g', { class: 'wk', role: 'button', tabindex: 0, 'data-start': one.start, 'aria-pressed': String(one.start === chosen), 'aria-label': words, 'data-tip': words },
        s('rect', { class: 'hit', x: (turn * slot).toFixed(1), y: 0, width: slot.toFixed(1), height: HEIGHT }),
        s('rect', { class: 'ground', x: (turn * slot + 2).toFixed(1), y: 4, width: (slot - 4).toFixed(1), height: 210, rx: 4 }),
        down > 0 && s('rect', { class: 'bar', x: x.toFixed(1), y: MIDDLE, width: bar.toFixed(1), height: down.toFixed(1), rx: 2 }), up > 0 && s('rect', { class: 'bar up', x: x.toFixed(1), y: (MIDDLE - up).toFixed(1), width: bar.toFixed(1), height: up.toFixed(1), rx: 2 }),
        down > 0 && s('text', { class: 'count', x: cx.toFixed(1), y: (MIDDLE + down + 13).toFixed(1), 'text-anchor': 'middle' }, one.cheaper), up > 0 && s('text', { class: 'count', x: cx.toFixed(1), y: (MIDDLE - up - 5).toFixed(1), 'text-anchor': 'middle' }, one.dearer));
    });
    box.replaceChildren(s('svg', { width, height: HEIGHT, viewBox: `0 0 ${width} ${HEIGHT}`, role: 'group', 'aria-label': 'Changes a week: cheaper below the line, dearer above' },
      s('path', { class: 'wk-base', d: `M0 ${MIDDLE}H${width}` }), groups,
      months.map((one) => s('text', { class: 'wk-month', x: ((one.turn + 0.5) * slot).toFixed(1), y: HEIGHT - 8, 'text-anchor': one.turn === 0 ? 'start' : 'middle' }, one.text))));
    const wrap = box.closest('.weeks-wrap');
    if (wrap && wrap.scrollWidth > wrap.clientWidth) wrap.scrollLeft = wrap.scrollWidth;
  };
  onWidth(box, draw);
  const pick = (event) => {
    const group = event.target.closest?.('g.wk');
    if (!group || (event.type === 'keydown' && event.key !== 'Enter' && event.key !== ' ')) return;
    if (event.type === 'keydown') event.preventDefault(); onPick(group.dataset.start);
  };
  box.addEventListener('click', pick); box.addEventListener('keydown', pick);
  return { element: box, point(week) { chosen = week || ''; for (const group of box.querySelectorAll('g.wk')) group.setAttribute('aria-pressed', String(group.dataset.start === chosen)); } };
}

function biggestLine(row, label) {
  const move = row.moves[0];
  return h('p', { class: 'biggest' }, label, h('a', { href: modelAddress(row.model.id) }, row.model.name),
    ` at ${sellerName(row.seller)} · ${unit(move.unit).label} `, h('span', { class: 'was' }, money(move.was)), ' → ', h('b', null, money(move.now)), ' ', moveWords(move.ratio), h('span', { class: 'quiet' }, ` · ${shortDate(row.date)}`));
}

let pending = 0;
const flush = () => {
  if (!pending) return; clearTimeout(pending); pending = 0;
  history.replaceState(history.state, '', address(location.hash.slice(1).split('?')[0] || '/', route.query));
};
addEventListener('click', flush, true);
addEventListener('hashchange', () => { clearTimeout(pending); pending = 0; }, true);

export function show(main) {
  const day = today(), calm = changesOf(data, { until: day }), every = changesOf(data, { often: true, until: day });
  const bars = weeklyBars(calm, day), month = countsOf(calm, day);
  const sellerKeys = Object.keys(data.sellers ?? {}).sort((a, b) => sellerName(a).localeCompare(sellerName(b)));
  const makerKeys = [...new Set(every.map((row) => row.model.maker).filter(Boolean))].sort((a, b) => makerName(a).localeCompare(makerName(b)));
  const writeNow = () => { clearTimeout(pending); pending = 0; history.replaceState(history.state, '', address('/changes', route.query)); };
  const clean = (query) => {
    const out = {};
    if (TABS.some(([key]) => key === query.tab) && query.tab !== 'all') out.tab = query.tab;
    if (sellerKeys.includes(query.seller)) out.seller = query.seller; if (makerKeys.includes(query.maker)) out.maker = query.maker;
    if (typeof query.q === 'string' && query.q) out.q = query.q.slice(0, 100); if (bars.some((one) => one.start === query.week)) out.week = query.week;
    if (query.often === '1') out.often = '1';
    return out;
  };
  const commit = (change, { soon = false, push = false } = {}) => {
    route.query = clean({ ...route.query, ...change });
    if (soon) { clearTimeout(pending); pending = setTimeout(writeNow, 300); }
    else if (push) { clearTimeout(pending); pending = 0; history.pushState({ entry: Date.now() }, '', address('/changes', route.query)); }
    else writeNow();
    update();
  };
  const pickTab = (event) => commit({ tab: (route.query.tab || 'all') === event.currentTarget.dataset.tab ? '' : event.currentTarget.dataset.tab });
  const counts = h('p', { class: 'month-counts' }, 'In the last 30 days: ',
    h('button', { class: 'ct is-down', type: 'button', 'data-tab': 'cheaper', onclick: pickTab }, icon('arrow-down'), `${month.cheaper.toLocaleString('en')} cheaper`), ', ',
    h('button', { class: 'ct is-up', type: 'button', 'data-tab': 'dearer', onclick: pickTab }, icon('arrow-up'), `${month.dearer.toLocaleString('en')} dearer`), ', ',
    h('button', { class: 'ct', type: 'button', 'data-tab': 'new', onclick: pickTab }, `${month.new.toLocaleString('en')} new`), ', ',
    h('button', { class: 'ct', type: 'button', 'data-tab': 'gone', onclick: pickTab }, `${month.gone.toLocaleString('en')} gone`), '.');
  const tabs = h('div', { class: 'tabs change-tabs', role: 'tablist', 'aria-label': 'Kind of change' },
    TABS.map(([key, name]) => h('button', { class: 'tab', type: 'button', role: 'tab', 'data-tab': key, 'aria-selected': String(key === 'all'), tabindex: key === 'all' ? 0 : -1 }, name, h('span', { class: 'count' }))));
  tabs.addEventListener('pro:open', (event) => {
    const key = event.target.dataset.tab; if (key && key !== (route.query.tab || 'all')) commit({ tab: key === 'all' ? '' : key });
  });
  const sellerSelect = h('select', { class: 'input', 'aria-label': 'Seller', onchange: () => commit({ seller: sellerSelect.value }) },
    h('option', { value: '' }, 'All sellers'), sellerKeys.map((key) => h('option', { value: key }, sellerName(key))));
  const makerSelect = h('select', { class: 'input', 'aria-label': 'Maker', onchange: () => commit({ maker: makerSelect.value }) },
    h('option', { value: '' }, 'All makers'), makerKeys.map((key) => h('option', { value: key }, makerName(key))));
  const search = h('input', { type: 'search', class: 'input', 'aria-label': 'Filter these changes', placeholder: 'Filter these changes', autocomplete: 'off', spellcheck: 'false' });
  search.addEventListener('input', () => commit({ q: search.value }, { soon: true }));
  search.addEventListener('keydown', (event) => { if (event.key === 'Escape' && search.value) { event.preventDefault(); search.value = ''; commit({ q: '' }); } });
  const chart = weekBars(bars, (start) => pickWeek(start));
  const weekNote = h('div', { class: 'week-note' }), dayList = h('div', { class: 'day-list' }), older = h('div', { class: 'older' });
  const list = h('section', { class: 'days', 'aria-label': 'Changes by day' }, weekNote, dayList, older);
  const oftenLine = h('p', { class: 'often-line' }), empty = h('div', { class: 'empty', hidden: true }), bigSlot = h('span'), hint = h('span', { class: 'weeks-hint' }, 'Press a week to see its changes');
  main.replaceChildren(h('article', { class: 'page changes-page' },
    h('header', { class: 'changes-head' }, h('h1', { tabindex: -1 }, 'Changes'), counts),
    h('section', { class: 'weeks', 'aria-label': 'Changes by week' },
      h('div', { class: 'weeks-head' }, h('span', { class: 'label' }, 'Last 26 weeks'), h('span', { class: 'weeks-key' }, h('i'), 'Cheaper below', h('i', { class: 'up' }), 'Dearer above')),
      h('div', { class: 'weeks-wrap' }, chart.element),
      h('div', { class: 'weeks-foot' }, bigSlot, hint)),
    h('div', { class: 'changes-filters' }, tabs,
      h('div', { class: 'change-controls' }, h('label', { class: 'select' }, sellerSelect, icon('chevron-down')), h('label', { class: 'select' }, makerSelect, icon('chevron-down')), h('span', { class: 'filter' }, icon('search'), search))),
    oftenLine, list, empty));
  const hay = new WeakMap();
  const textOf = (row) => {
    let text = hay.get(row);
    if (!text) hay.set(row, text = [row.model.name, row.model.id, makerName(row.model.maker), sellerName(row.seller), row.seller, row.offer.model_id, ...(row.model.aliases ?? []).map((one) => one.id)].join('\n').toLowerCase());
    return text;
  };
  const pickWeek = (start) => { const next = (route.query.week || '') === start ? '' : start; commit({ week: next }, { push: true }); if (next) list.scrollIntoView({ block: 'start' }); };
  let limit = PAGE, last = '';
  const update = () => {
    const query = (route.query = clean(route.query));
    const { week, often } = query, tab = query.tab ?? 'all', typed = query.q ?? '';
    const terms = typed.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const bar = bars.find((one) => one.start === week) ?? null;
    const fits = (row) => (!query.seller || row.seller === query.seller) && (!query.maker || row.model.maker === query.maker)
      && (!bar || (row.date >= bar.start && row.date <= bar.end)) && terms.every((term) => textOf(row).includes(term));
    const base = calm.filter(fits), nums = tally(base), moved = inTab({ type: 'cheaper' }, tab) || inTab({ type: 'dearer' }, tab);
    const topRow = moved ? biggest(base.filter((row) => inTab(row, tab)), day, bar ? bar.start : addDays(day, -30), bar ? bar.end : day) : null;
    bigSlot.replaceChildren(...(topRow ? [biggestLine(topRow, bar ? 'Biggest move that week: ' : 'Biggest move in 30 days: ')] : []));
    for (const button of tabs.children) {
      const on = button.dataset.tab === tab;
      button.lastElementChild.textContent = nums[button.dataset.tab].toLocaleString('en');
      button.setAttribute('aria-selected', String(on));
      button.tabIndex = on ? 0 : -1;
    }
    if (sellerSelect.value !== (query.seller ?? '')) sellerSelect.value = query.seller ?? ''; if (makerSelect.value !== (query.maker ?? '')) makerSelect.value = query.maker ?? '';
    for (const button of counts.querySelectorAll('button')) button.setAttribute('aria-pressed', String(button.dataset.tab === tab));
    if (search.value !== typed) search.value = typed;
    chart.point(week);
    hint.textContent = bar ? 'Press the week again to show all weeks' : 'Press a week to see its changes';
    weekNote.replaceChildren(...(bar ? [h('p', null, h('b', null, `Week of ${weekWords(bar)}`), h('span', { class: 'quiet' }, `${bar.cheaper} cheaper, ${bar.dearer} dearer`), h('button', { class: 'btn btn-quiet', type: 'button', onclick: () => commit({ week: '' }, { push: true }) }, 'Show all weeks'))] : []));
    const marked = new Set(every.filter((row) => row.often).map((row) => row.offer)).size;
    oftenLine.hidden = !marked;
    if (marked) {
      const words = `${plural(marked, 'offer')} that ${marked === 1 ? 'moves' : 'move'} often ${marked === 1 ? 'is' : 'are'} ${often ? 'shown' : 'not counted'}`;
      oftenLine.replaceChildren(h('button', { class: 'often-toggle', type: 'button', 'aria-expanded': String(Boolean(often)), onclick: () => commit({ often: often ? '' : '1' }) }, words));
    }
    const signature = JSON.stringify(query); if (signature !== last) { last = signature; limit = PAGE; }
    const listed = (often ? every : calm).filter(fits).filter((row) => inTab(row, tab));
    empty.hidden = Boolean(listed.length); list.hidden = !listed.length;
    if (!listed.length) {
      const named = [tab !== 'all' && `${tab} changes`, query.seller && `sold by ${sellerName(query.seller)}`, query.maker && `made by ${makerName(query.maker)}`,
        typed.trim() && `matching “${typed.trim()}”`, bar && `in the week of ${weekWords(bar)}`].filter(Boolean);
      empty.replaceChildren(icon('search'), h('b', null, 'No change matches'), h('span', null, named.length ? `You filtered for ${named.join(', ')}.` : 'There is no change here yet.'),
        h('button', { class: 'btn', type: 'button', onclick: () => commit({ tab: '', seller: '', maker: '', q: '', week: '', often: '' }) }, 'Show all changes'));
      return;
    }
    const asks = new Map();
    const askOfKind = (kind) => { if (!asks.has(kind)) asks.set(kind, askOf({ ...settings, speed: 'standard' }, kind)); return asks.get(kind); };
    let shown = 0;
    const blocks = [];
    for (const one of byDay(listed)) {
      if (shown >= limit) break;
      const rows = one.rows.slice(0, limit - shown);
      shown += rows.length;
      const name = dayName(one.date, day);
      blocks.push(h('section', { class: 'day' },
        h('h2', { class: 'day-head' }, h('span', { class: 'day-name' }, name), name !== longDate(one.date) && h('span', { class: 'day-sub' }, longDate(one.date)), h('span', { class: 'day-n' }, plural(one.rows.length, 'change'))), h('ul', { class: 'changes' }, rows.map((row) => {
          const ask = askOfKind(row.model.kind);
          const item = changeRow(row, { withModel: true, scale: scaleOf(row.model.kind, ask), ask, width: 150 });
          if (row.often) item.querySelector('.who').append(h('span', { class: 'often-word', 'data-tip': 'This offer moved more than six times in 30 days' }, 'moves often'));
          return item;
        }))));
    }
    dayList.replaceChildren(...blocks);
    if (shown < listed.length) {
      older.replaceChildren(h('button', { class: 'btn btn-quiet more', type: 'button', onclick: () => { const at = shown; limit += PAGE; update(); dayList.querySelectorAll('.change .who a')[at]?.focus(); } }, 'Show older'));
    } else older.replaceChildren();
  };
  return { title: 'Changes', update };
}
