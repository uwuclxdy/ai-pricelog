// All sellers, or one of them when the address names its key.
import { askOf, data, evaluate, kindName, makerName, scaleOf, sellerName, today } from '../book.js';
import { changeRow } from '../change-list.js';
import { changesOf } from '../changes.js';
import { away, h, icon } from '../dom.js';
import { addDays, capital, longDate, NONE, percent, plural, shortDate } from '../format.js';
import { modelsTable, newestFirst, rowOf } from '../models-table.js';
import { entryOn, settle } from '../price.js';
import { dayNotice } from '../settings.js';
import { address, route, settings } from '../state.js';

const askFor = (kind) => ({ ...askOf(settings, kind), speed: 'standard' });
const isSame = (ratio) => Math.abs(ratio - 1) < 0.0005;

export function medianOf(values) {
  if (values.length < 3) return null;
  const sorted = [...values].sort((a, b) => a - b), mid = sorted.length >> 1;
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

let calm = null;
/** One line per seller: models for sale on `day`, the models it shares with their makers and how many of those it sells cheapest, the median of its price to the maker's, its changes in the 30 days before and the last of them. */
export function sellerRows(ask = askFor, day = today()) {
  const all = (calm ??= changesOf(data));
  const table = data.sellers ?? {};
  const rows = new Map();
  const of = (key) => {
    if (!rows.has(key)) rows.set(key, { key, name: sellerName(key), kind: table[key]?.maker !== undefined ? 'maker' : 'reseller', models: 0, shared: 0, cheapest: 0, ratios: [], changes30: 0, last: '' });
    return rows.get(key);
  };
  for (const key of Object.keys(table)) of(key);
  const from = addDays(day, -30);
  for (const row of all) {
    if (row.date > day) continue;
    const one = of(row.seller);
    if (row.date >= from) one.changes30 += 1;
    if (!one.last) one.last = row.date;
  }
  for (const model of data.models) {
    const sold = new Set(model.offers.filter((offer) => entryOn(offer, day)).map((offer) => offer.seller));
    if (!sold.size) continue;
    for (const key of sold) of(key).models += 1;
    const found = evaluate(model, ask(model.kind)).sellers, priced = found.filter((one) => one.value !== null);
    const maker = found.find((one) => one.isMaker && one.value !== null), shared = found.length > 1 && found.some((one) => one.isMaker);
    for (const one of found) {
      if (!sold.has(one.seller)) continue;
      const stats = of(one.seller);
      if (shared) { stats.shared += 1; if (priced[0]?.seller === one.seller) stats.cheapest += 1; }
      if (maker && maker.seller !== one.seller && one.value !== null && maker.value > 0) stats.ratios.push(settle(one.value) / settle(maker.value));
    }
  }
  return [...rows.values()].map(({ ratios, ...rest }) => ({ ...rest, ratio: medianOf(ratios) }));
}

/** Where the seller's prices were read: the page its offers cite most, an archive copy only when nothing else is cited. */
export function pricePage(key) {
  if (key === 'openrouter') return 'https://openrouter.ai/models';
  const count = new Map(), seen = new Map();
  for (const model of data.models) for (const offer of model.offers) {
    if (offer.seller !== key || typeof offer.url !== 'string' || !offer.url.startsWith('https://')) continue;
    count.set(offer.url, (count.get(offer.url) ?? 0) + 1);
    if ((offer.seen ?? '') > (seen.get(offer.url) ?? '')) seen.set(offer.url, offer.seen ?? '');
  }
  const live = [...count].filter(([url]) => !/^https:\/\/(web\.archive\.org|arquivo\.pt)\//.test(url));
  let best = null;
  for (const [url, times] of live.length ? live : [...count]) if (!best || times > best.times || (times === best.times && seen.get(url) > seen.get(best.url))) best = { url, times };
  return best?.url ?? '';
}

/** A seller's line of the table in sentences, its numbers strong. */
function sentence(row) {
  const strong = (text) => h('strong', null, text);
  const others = row.kind === 'maker' ? 'other sellers have too' : 'their makers sell too';
  const size = row.ratio === null ? 0 : percent(row.ratio).slice(1);
  return [strong(row.models.toLocaleString('en')), row.models === 1 ? ' model for sale.' : ' models for sale.',
    row.shared > 0 && [row.cheapest ? [' Cheapest for ', strong(row.cheapest)] : ' Cheapest for none', ` of the ${row.shared} that ${others}.`],
    row.ratio !== null && [' Typically ', isSame(row.ratio) ? 'at the makers’ own price.' : [strong(size), ` ${row.ratio < 1 ? 'below' : 'above'} the makers’ own price.`]],
    row.changes30 ? [' ', strong(row.changes30.toLocaleString('en')), row.changes30 === 1 ? ' change in the last 30 days.' : ' changes in the last 30 days.'] : row.last && ` No change since ${longDate(row.last)}.`];
}

/* ---------- all sellers ---------- */

const COLS = [['name', 'Seller', 1], ['models', 'Models', -1], ['share', 'Cheapest', -1], ['vs', 'Against makers', 1], ['changes', 'Changes, 30 days', -1], ['last', 'Last change', -1]];
const VALUE = {
  name: (row) => row.name.toLowerCase(), models: (row) => row.models, share: (row) => (row.shared ? row.cheapest / row.shared : null),
  vs: (row) => row.ratio, changes: (row) => row.changes30, last: (row) => row.last || null,
};
const parseSort = (text) => {
  const found = /^(-?)(name|models|share|vs|changes|last)$/.exec(text ?? ''); return found ? { key: found[2], desc: Boolean(found[1]) } : { key: 'models', desc: true };
};
function sorted(rows, sort) {
  const value = VALUE[sort.key], way = sort.desc ? -1 : 1;
  return [...rows].sort((a, b) => {
    const [x, y] = [value(a), value(b)];
    if (x === null || y === null) return (x === null) - (y === null) || b.models - a.models || a.name.localeCompare(b.name);
    return (x < y ? -1 : x > y ? 1 : 0) * way || b.models - a.models || a.name.localeCompare(b.name);
  });
}
function vsCell(row, spread) {
  if (row.ratio === null) return h('td', { class: 'num vs' }, h('span', { class: 'none tipped', 'data-tip': row.kind === 'maker' ? 'It is the maker' : 'Fewer than 3 models both it and the maker sell' }, NONE));
  if (isSame(row.ratio)) return h('td', { class: 'num vs' }, h('span', { class: 'none' }, 'the same'));
  const diff = row.ratio - 1, down = diff < 0, width = Math.min(1, Math.abs(diff) / spread) * 50;
  return h('td', { class: `num vs ${down ? 'is-down' : 'is-up'}` },
    h('span', { class: 'vs-in' }, h('span', { class: 'vs-bar', style: { '--w': `${width.toFixed(1)}%` }, 'aria-hidden': 'true' }, h('i')), h('strong', { class: 'vs-n' }, icon(down ? 'arrow-down' : 'arrow-up'), percent(row.ratio))));
}

function showAll(main) {
  const head = h('tr'), body = h('tbody'), lead = h('p', { class: 'sellers-lead' }), notice = h('div', { class: 'notice-slot' });
  main.replaceChildren(h('article', { class: 'page sellers-page' },
    h('header', { class: 'sellers-head' }, h('h1', { tabindex: -1 }, 'Sellers'), lead), notice,
    h('div', { class: 'table-box sellers-box' }, h('div', { class: 'table-wrap', tabindex: 0, role: 'region', 'aria-label': 'Sellers' }, h('table', { class: 'table sellers-table' }, h('thead', null, head), body))),
    h('p', { class: 'quiet sellers-note' }, 'Against makers is the median of a seller’s price to the maker’s own, over the models both sell; shown from three models. Cheapest counts the shared models where its price is the lowest, a tie going to the maker.')));
  const commit = (change) => {
    const sort = change.sort && /^-?(name|models|share|vs|changes|last)$/.test(change.sort) ? change.sort : '';
    route.query = sort ? { sort } : {}; history.replaceState(history.state, '', address('/sellers', route.query)); update();
  };
  const press = (key) => {
    const now = parseSort(route.query.sort), col = COLS.find((one) => one[0] === key), next = now.key === key ? (now.desc ? key : `-${key}`) : (col[2] === 1 ? key : `-${key}`);
    commit({ sort: next === '-models' ? '' : next });
  };
  const update = () => {
    const day = settings.on || today();
    const rows = sellerRows(askFor, day);
    lead.textContent = `${plural(rows.length, 'seller')}. Prices of ${longDate(settings.on || data.updated)}.`;
    notice.replaceChildren(...[dayNotice(longDate)].filter(Boolean));
    const sort = parseSort(route.query.sort), spread = Math.max(0.01, ...rows.map((row) => (row.ratio === null ? 0 : Math.abs(row.ratio - 1))));
    const held = document.activeElement?.closest?.('.sellers-table thead') ? document.activeElement.dataset.key : null;
    head.replaceChildren(...COLS.map(([key, label]) => {
      const on = key === sort.key, mark = on && icon(sort.desc ? 'arrow-down' : 'arrow-up');
      const first = key === 'name' ? label : mark, second = key === 'name' ? mark : label;
      return h('th', { scope: 'col', class: key === 'name' ? '' : 'num', 'aria-sort': on ? (sort.desc ? 'descending' : 'ascending') : 'none' },
        h('button', { class: 'sort', type: 'button', 'data-key': key, onclick: () => press(key) }, first, second));
    }));
    if (held) head.querySelector(`[data-key="${CSS.escape(held)}"]`)?.focus({ preventScroll: true });
    body.replaceChildren(...sorted(rows, sort).map((row) => h('tr', null,
      h('th', { scope: 'row' }, h('a', { href: address(`/seller/${encodeURIComponent(row.key)}`) }, row.name), h('span', { class: 'maker' }, row.kind)),
      h('td', { class: 'num' }, row.models.toLocaleString('en')),
      h('td', { class: 'num' }, row.shared ? [h('b', null, row.cheapest), h('span', { class: 'quiet' }, ` of ${row.shared}`)] : h('span', { class: 'none' }, NONE)),
      vsCell(row, spread),
      h('td', { class: 'num' }, row.changes30 ? h('a', { href: address('/changes', { seller: row.key }) }, row.changes30.toLocaleString('en')) : h('span', { class: 'none' }, '0')),
      h('td', { class: 'num last' }, row.last ? h('time', { datetime: row.last, 'data-tip': longDate(row.last) }, shortDate(row.last)) : h('span', { class: 'none' }, NONE)))));
  };
  return { title: 'Sellers', update };
}

/* ---------- one seller ---------- */

function ruleText(text) {
  const long = text.length > 260;
  const body = h('p', { class: long ? 'rule-text cut-off' : 'rule-text' }, text);
  const button = long && h('button', { class: 'more-button', type: 'button', onclick: () => { body.classList.remove('cut-off'); button.remove(); } }, 'Read it all');
  return [body, button];
}
function foldRules(items, most = 3) {
  const box = h('ul', { class: 'rules' }, items.slice(0, most));
  if (items.length <= most) return box;
  const button = h('button', { class: 'btn btn-quiet more', type: 'button', onclick: () => { box.append(...items.slice(most)); button.remove(); } }, `Show ${items.length - most} more notes`);
  return [box, button];
}

function showOne(main, key) {
  if (!Object.hasOwn(data.sellers ?? {}, key)) {
    main.replaceChildren(h('div', { class: 'empty lost', role: 'alert' }, icon('search'), h('b', null, `No seller called ${key} here`),
      h('span', null, 'Check the name, or pick one from the list.'), h('a', { class: 'btn', href: address('/sellers') }, 'Show all sellers')));
    return { title: 'No such seller', update() {} };
  }
  const name = sellerName(key), seller = data.sellers[key];
  const kindWords = seller.maker === undefined ? 'Reseller' : makerName(seller.maker) === name ? 'Maker' : `Maker for ${makerName(seller.maker)}`;
  const url = pricePage(key), host = url ? new URL(url).hostname.replace(/^www\./, '') : '';
  const said = h('p', { class: 'answer' }), notice = h('div', { class: 'notice-slot' });
  let [day, pool, count, kinds] = ['', [], new Map(), []];
  const kindNow = () => (kinds.some(([kind]) => kind === route.query.kind) ? route.query.kind : kinds[0]?.[0] ?? 'chat');
  const kindTabs = h('div', { class: 'tabs kinds seller-kinds', role: 'tablist', 'aria-label': 'Kinds of models' });
  kindTabs.addEventListener('pro:open', (event) => {
    const kind = event.target.dataset.kind; if (kind && kind !== kindNow()) commit({ kind: kind === kinds[0]?.[0] ? '' : kind });
  });
  const clean = (query) => {
    const out = {};
    if (typeof query.kind === 'string' && kinds.some(([kind]) => kind === query.kind) && query.kind !== kinds[0]?.[0]) out.kind = query.kind;
    if (typeof query.sort === 'string' && /^-?[\w.:-]{1,60}$/.test(query.sort)) out.sort = query.sort;
    return out;
  };
  const commit = (change) => {
    route.query = clean({ ...route.query, ...change });
    history.replaceState(history.state, '', address(`/seller/${encodeURIComponent(key)}`, route.query)); update();
  };
  const table = modelsTable({ label: `Models at ${name}`, onSort: (sort) => commit({ sort }) });
  const modelsEmpty = h('p', { class: 'still', hidden: true });
  const latestBox = h('div');
  const rules = (data.rules ?? []).filter((rule) => rule.seller === key);
  const notes = foldRules(rules.map((rule) => h('li', null,
    h('p', { class: 'rule-head' }, h('span', null, `effective ${longDate(rule.effective)}`),
      (rule.links ?? []).filter((link) => link.startsWith('https://')).map((link, turn, allLinks) => away(link, allLinks.length > 1 ? `Source ${turn + 1}` : 'Source', icon('external-link')))),
    ruleText(capital(String(rule.text)).replace(/([^.])$/, '$1.')))));
  main.replaceChildren(h('article', { class: 'page model-page seller-page' },
    h('ol', { class: 'crumbs', 'aria-label': 'Where this is' }, h('li', null, h('a', { href: address('/sellers') }, 'Sellers')), h('li', { 'aria-current': 'page' }, name)),
    h('header', { class: 'seller-head' }, h('h1', { tabindex: -1 }, name)),
    h('ul', { class: 'facts' }, h('li', null, kindWords), url && h('li', null, 'Its price page: ', away(url, host, icon('external-link')))),
    notice, said,
    h('section', { class: 'part seller-models work' }, h('h2', null, 'Models'), kindTabs, table.element, modelsEmpty),
    h('section', { class: 'part' }, h('h2', null, 'Latest changes'), latestBox),
    rules.length > 0 && h('section', { class: 'part' }, h('h2', null, 'Billing notes'), notes)));

  const update = () => {
    day = settings.on || today();
    pool = data.models.filter((model) => model.offers.some((offer) => offer.seller === key && entryOn(offer, day)));
    count = new Map();
    for (const model of pool) count.set(model.kind, (count.get(model.kind) ?? 0) + 1);
    kinds = [...count].sort((a, b) => b[1] - a[1] || kindName(a[0]).localeCompare(kindName(b[0])));
    kindTabs.hidden = kinds.length < 2;
    const signature = kinds.map(([one]) => one).join(' ');
    if (kindTabs.dataset.signature !== signature) {
      kindTabs.dataset.signature = signature;
      kindTabs.replaceChildren(...kinds.map(([one]) => h('button', { class: 'tab', type: 'button', role: 'tab', 'data-kind': one, 'aria-selected': 'false' }, kindName(one), h('span', { class: 'count' }))));
    }
    const kind = kindNow(), stats = sellerRows(askFor, day).find((one) => one.key === key);
    said.replaceChildren(...sentence(stats).flat(3).filter(Boolean));
    notice.replaceChildren(...[dayNotice(longDate)].filter(Boolean));
    const asks = new Map();
    const askOfKind = (one) => { if (!asks.has(one)) asks.set(one, askFor(one)); return asks.get(one); };
    for (const tab of kindTabs.children) {
      const on = tab.dataset.kind === kind;
      tab.setAttribute('aria-selected', String(on));
      tab.tabIndex = on ? 0 : -1;
      tab.lastElementChild.textContent = count.get(tab.dataset.kind);
    }
    const ask = askOfKind(kind), limits = { seller: key };
    const rows = pool.filter((model) => model.kind === kind).map((model) => rowOf(model, ask, limits)).filter((one) => one.shown);
    const sort = /^-?[\w.:-]{1,60}$/.test(route.query.sort ?? '') ? route.query.sort : '';
    if (!sort) rows.sort(newestFirst);
    table.element.hidden = !rows.length;
    modelsEmpty.hidden = Boolean(rows.length);
    modelsEmpty.textContent = pool.length ? `No model of this kind is for sale at ${name} on this day.` : `No model is for sale at ${name} on this day.`;
    table.show(rows, { kind, ask, scale: scaleOf(kind, ask), sort, picked: new Set(), limits });
    const latest = (calm ??= changesOf(data)).filter((row) => row.seller === key && row.date <= day).slice(0, 10);
    let seen = '';
    const items = latest.map((row) => {
      const found = askOfKind(row.model.kind);
      const item = changeRow(row, { withSeller: false, scale: scaleOf(row.model.kind, found), ask: found, width: 150 });
      item.prepend(h('time', { datetime: row.date }, row.date === seen ? '' : shortDate(row.date)));
      seen = row.date;
      return item;
    });
    latestBox.replaceChildren(...(latest.length
      ? [h('ul', { class: 'changes' }, items), h('p', { class: 'more-row' }, h('a', { class: 'news', href: address('/changes', { seller: key }) }, `All changes at ${name}`, icon('arrow-right')))]
      : [h('p', { class: 'still' }, `No change is recorded for ${name} yet.`)]));
  };
  return { title: name, update };
}

export function show(main, _side, key) {
  return key ? showOne(main, key) : showAll(main);
}
