// Who sells a model at what price: a row per offer, its conditions under it, the sellers that stopped folded below.
import { columnsOf, evaluate, sellerName, today, unit } from './book.js';
import { away, h, icon } from './dom.js';
import { exactDollars, longDate, NONE, percent, plural, shortDate, shortTokens, termWords, tokens, whenWords, words } from './format.js';
import { costCell, priceCell } from './models-table.js';
import { applies, entryOn, quote, settle, weekdayOf } from './price.js';

const NARROW = matchMedia('(max-width: 899px)');
const MOST_UNITS = 5;
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const isTimed = (when) => [when].flat().some((one) => one?.window || one?.days);

const sizeTest = (when) => {
  const tests = [when].flat().filter((one) => one && typeof one === 'object');
  const [test] = tests;
  return tests.length === 1 && Object.keys(test).length === 1 && test.input_tokens && typeof test.input_tokens === 'object' ? test.input_tokens : null;
};
const RANGE_WORDS = { above: 'Up to', below: 'From', min: 'Under', max: 'Over' };
/** What the plain price still holds for, given the conditions in force that took its units: "All other hours", "Up to 200K tokens per request", or "Otherwise". */
function otherWords(whens) {
  if (!whens.length) return 'Otherwise';
  if (whens.every((when) => isTimed(when))) return 'All other hours';
  const keyOf = (test) => JSON.stringify(Object.entries(test).sort());
  const sizes = whens.map(sizeTest);
  const [first] = sizes;
  if (first && sizes.every((one) => one && keyOf(one) === keyOf(first))) {
    const [entry] = Object.entries(first);
    if (entry && entry[0] in RANGE_WORDS && typeof entry[1] === 'number') return `${RANGE_WORDS[entry[0]]} ${shortTokens(entry[1])} tokens per request`;
  }
  return 'Otherwise';
}

/** Conditions that differ only in their window become one line with all windows. */
function gathered(conditions) {
  const lines = [];
  for (const condition of conditions) {
    const { window, ...when } = Array.isArray(condition.when) ? { any: condition.when } : (condition.when ?? {});
    const twin = window && lines.find((line) => line.windows.length && same([line.rest, line.when], [{ ...condition, when: 0 }, when]));
    if (twin) twin.windows.push(window);
    else lines.push({ condition, rest: { ...condition, when: 0 }, when, windows: window ? [window] : [] });
  }
  return lines.map(({ condition, when, windows }) => ({ condition, words: windows.length > 1 ? whenWords({ ...when, window: windows }) : whenWords(condition.when), whens: windows.length > 1 ? windows.map((window) => ({ ...when, window })) : condition.when }));
}

function changedPrices(entry, condition) {
  const prices = { ...condition.prices };
  if (condition.factor !== undefined) {
    for (const [name, value] of Object.entries({ ...entry.prices, ...condition.prices })) {
      const factor = typeof condition.factor === 'object' ? condition.factor[name] : condition.factor;
      if (factor !== undefined) prices[name] = value * factor;
    }
  }
  return Object.fromEntries(Object.entries(prices).filter(([name, value]) => value !== entry.prices?.[name]));
}

/** The units with a column: a workload's own first, then those that half of these offers have. A column of dashes says nothing, so any other stands in a line of its offer. */
function unitsHere(model, date) {
  const count = new Map();
  const sold = model.offers.filter((offer) => entryOn(offer, date));
  for (const offer of sold) {
    const entry = entryOn(offer, date);
    for (const name of new Set([entry, ...(entry?.conditions ?? [])].flatMap((one) => Object.keys(one?.prices ?? {})))) count.set(name, (count.get(name) ?? 0) + 1);
  }
  const first = columnsOf(model.kind);
  const rank = (name) => (first.includes(name) ? first.indexOf(name) - 99 : -count.get(name) / 1000);
  return [...count.keys()].sort((a, b) => rank(a) - rank(b)).filter((name, turn) => turn < MOST_UNITS && (first.includes(name) || count.get(name) * 2 >= sold.length));
}
/** The prices without a column in words: "web searches $14.00, web fetches $0.75 per 1,000". */
function otherPrices(prices, units) {
  const groups = new Map();
  for (const [name, value] of Object.entries(prices)) {
    if (!units.includes(name)) groups.set(unit(name).per, [...(groups.get(unit(name).per) ?? []), `${unit(name).label.toLowerCase().replace(', ', ' for ')} ${value ? exactDollars(value) : '$0'}`]);
  }
  return [...groups].map(([per, said]) => said.join(', ') + (per ? ` per ${per}` : '')).join('; ');
}

/** Every offer on the asked day in the sequence of the table: sellers by price, a seller's plain offer before its others. */
export function offerRows(model, ask) {
  const { sellers } = evaluate(model, ask);
  const place = new Map(sellers.map((one, turn) => [one.seller, turn]));
  const rows = model.offers.filter((offer) => entryOn(offer, ask.date)).map((offer) => {
    const speed = offer.terms ? offer.terms.offer ?? 'standard' : ask.speed;
    const isMaker = ask.sellers[offer.seller]?.maker !== undefined && ask.sellers[offer.seller].maker === model.maker;
    return { offer, entry: entryOn(offer, ask.date), found: quote(offer, { ...ask, speed }), isMaker };
  });
  const rank = (row) => place.get(row.offer.seller) ?? 999;
  const value = (row) => settle(row.found?.value ?? null);
  return rows.sort((a, b) => rank(a) - rank(b) || (a.offer.seller < b.offer.seller ? -1 : a.offer.seller > b.offer.seller ? 1 : 0)
    || Boolean(a.offer.terms) - Boolean(b.offer.terms) || (value(a) === value(b) ? 0 : value(a) - value(b)));
}

/** `show(model, ask)` draws it; `onPoint(seller)` hears which seller the pointer is on. */
export function offersTable({ onPoint } = {}) {
  const body = h('div', { class: 'table-box' });
  const stopped = h('div', { class: 'stopped' });
  const element = h('div', { class: 'offers' }, body, stopped);
  element.addEventListener('pointerover', (event) => onPoint?.(event.target.closest('tr[data-id]')?.dataset.id ?? null));
  element.addEventListener('pointerleave', () => onPoint?.(null));

  const show = (model, ask) => {
    const rows = offerRows(model, ask);
    const units = unitsHere(model, ask.date);
    const maker = rows.find((row) => row.isMaker && !row.offer.terms)?.found;
    const contexts = new Set(rows.map((row) => row.offer.facts?.context).filter(Boolean));
    const isToday = ask.date === today();
    const now = new Date();
    const clock = { weekday: weekdayOf(ask.date), minute: now.getUTCHours() * 60 + now.getUTCMinutes(), promptTokens: ask.promptTokens };
    const dot = () => h('span', { class: 'now' }, h('span', { class: 'dot' }), 'now');
    const has = { cost: Boolean(ask.workload), against: Boolean(maker?.value) && rows.length > 1, context: contexts.size > 1 };
    // A phone shows the first columns only, so there the cost comes before the prices it is made of.
    const inTurn = (prices, costs) => (NARROW.matches ? [costs, prices] : [prices, costs]);
    const sums = has.cost + has.against;
    const head = h('tr', null, h('th', { scope: 'col' }, 'Seller'),
      inTurn(units.map((name) => h('th', { scope: 'col', class: 'num' }, name === 'cache_read' ? 'Cached' : unit(name).label)),
        [has.cost && h('th', { scope: 'col', class: 'num strong' }, 'Cost'), has.against && h('th', { scope: 'col', class: 'num' }, 'Against')]),
      has.context && h('th', { scope: 'col', class: 'num' }, 'Context'),
      h('th', { scope: 'col' }, units.length ? 'Price since' : 'Sold since'), h('th', { scope: 'col' }, 'Its id there'));
    // What a price is per stands once over all columns that share it.
    const pers = [];
    for (const name of units) {
      const text = unit(name).per ? `$ per ${unit(name).per}` : '$';
      if (pers.at(-1)?.text === text) pers.at(-1).span += 1;
      else pers.push({ text, span: 1 });
    }
    const headUnder = h('tr', { class: 'under' }, h('td'), inTurn(pers.map((one) => h('td', { class: 'num', colspan: one.span }, one.text)), [has.cost && h('td', { class: 'num' }, ask.workload.name), has.against && h('td', { class: 'num' }, 'the maker')]), h('td', { colspan: 2 + has.context }));
    const rest = 2 + has.context;

    const lines = rows.flatMap(({ offer, entry, found, isMaker }) => {
      const price = found?.price;
      const effective = price?.prices ?? {};
      const terms = offer.terms && termWords(offer.terms);
      const speed = offer.terms ? offer.terms.offer ?? 'standard' : ask.speed;
      const asked = { ...clock, offer: speed === 'standard' ? undefined : speed };
      const conditions = gathered(entry.conditions ?? []).map((line) => ({ ...line, prices: changedPrices(entry, line.condition), quota: line.condition.quota_multiplier }))
        .filter((line) => Object.keys(line.prices).length || line.quota !== undefined || line.condition.no_price);
      const priced = conditions.filter((line) => line.quota === undefined || Object.keys(line.prices).length);
      const running = priced.filter((line) => applies(line.whens, asked) === true);
      const timed = priced.some((line) => isTimed(line.whens));
      const isPlain = !price || same(effective, entry.prices ?? {});
      // Only a price that depends on the clock has a now.
      const plainNow = timed && isPlain && isToday && !running.length;
      const base = Object.fromEntries(Object.entries(entry.prices ?? {}).filter(([name, one]) => one !== effective[name]));
      const notes = [isMaker && 'maker', offer.via && `read through ${sellerName(offer.via)}`, offer.currency && `charges in ${offer.currency}`].filter(Boolean);
      const cell = (name) => {
        const list = price?.list?.[name];
        return [list !== undefined && list !== effective[name] && h('s', null, priceCell({ prices: { [name]: list } }, name)), priceCell(price, name)];
      };
      const value = found?.value ?? null;
      const ratio = value !== null && maker?.value && !(isMaker && !offer.terms) ? settle(value) / settle(maker.value) : null;
      const missing = !found && ask.speed !== 'standard' && !offer.terms ? `no ${words(ask.speed)} price` : null;
      const own = h('tr', { class: offer.terms ? 'offer with-terms' : 'offer', 'data-id': offer.seller },
        h('th', { scope: 'row' }, h('span', { class: 'seller' }, sellerName(offer.seller)), terms && h('span', { class: 'terms' }, terms), notes.map((note) => h('span', { class: 'note-word' }, note)), plainNow && dot()),
        inTurn(units.map((name) => h('td', { class: !has.cost && name === ask.main ? 'num strong' : 'num' }, !has.cost && name === ask.main && value !== null ? costCell(found, { exact: true }) : cell(name))), [
          has.cost && h('td', { class: 'num strong' }, missing ? h('span', { class: 'none' }, missing) : costCell(found)),
          has.against && h('td', { class: `num against ${ratio < 1 && ratio !== null ? 'is-down' : ''}` }, ratio === null ? '' : ratio === 1 ? h('span', { class: 'none' }, 'the same') : percent(ratio))]),
        has.context && h('td', { class: 'num context' }, offer.facts?.context ? tokens(offer.facts.context) : h('span', { class: 'none' }, NONE)),
        h('td', { class: 'since' }, shortDate(entry.from)),
        h('td', { class: 'source' }, away(offer.url, h('code', null, offer.model_id), offer.url?.startsWith('https://') && icon('external-link'))));
      const priceLine = (text, prices, isNow) => h('tr', { class: 'condition', 'data-id': offer.seller }, h('th', { scope: 'row' }, h('span', null, text), isNow && dot()),
        inTurn(units.map((name) => h('td', { class: 'num' }, name in prices && priceCell({ prices }, name))), sums > 0 && h('td', { colspan: sums })), h('td', { colspan: rest }));
      // A line without a price in a column takes the whole width, or its words would push every column aside.
      const wordLine = (text) => h('tr', { class: 'condition', 'data-id': offer.seller }, h('th', { scope: 'row', colspan: 1 + units.length + sums + rest }, h('span', null, text)));
      const under = (text, prices, isNow) => {
        const [hasColumn, said] = [units.some((name) => name in prices), otherPrices(prices, units)];
        return [hasColumn && priceLine(text, prices, isNow), (said || !hasColumn) && wordLine(said ? `${text}: ${said}` : text)];
      };
      const others = otherPrices(effective, units);
      return [own, others && wordLine(`Also ${others}`),
        !isPlain && Object.keys(base).length > 0 && under(otherWords(running.map((line) => line.whens)), base, false),
        priced.map((line) => under(line.words + (line.condition.no_price ? `: ${words(line.condition.no_price).toLowerCase()}` : ''), line.prices, isToday && isTimed(line.whens) && running.includes(line))),
        conditions.filter((line) => line.quota !== undefined).map((line) => under(`${line.words === 'Always' ? 'Counts' : `${line.words}: counts`} ${line.quota}× against the plan’s quota`, {}, false)),
      ].flat(2).filter(Boolean);
    });
    body.replaceChildren(h('div', { class: 'table-wrap', tabindex: 0, role: 'region', 'aria-label': 'Sellers and their prices' }, h('table', { class: 'table' }, h('thead', null, head, headUnder), h('tbody', null, lines))));
    body.hidden = !rows.length;

    const gone = model.offers.filter((offer) => !entryOn(offer, ask.date) && offer.history?.at(-1)?.to <= ask.date);
    const goneSellers = new Set(gone.map((offer) => offer.seller));
    for (const { offer } of rows) goneSellers.delete(offer.seller);
    stopped.replaceChildren(...(gone.length ? [h('details', { open: !rows.length }, h('summary', null, icon('chevron-right'), goneSellers.size ? `${plural(goneSellers.size, 'seller')} stopped selling it` : `${plural(gone.length, 'offer')} ended`),
      h('ul', null, gone.sort((a, b) => (a.history.at(-1).to < b.history.at(-1).to ? 1 : -1)).map((offer) => {
        const last = { ...ask, date: offer.history.at(-1).from, speed: offer.terms?.offer ?? 'standard' };
        return h('li', null, h('b', null, sellerName(offer.seller), offer.terms && ` ${termWords(offer.terms)}`), h('span', null, costCell(quote(offer, last), { exact: !ask.workload })), h('span', { class: 'quiet' }, `until ${longDate(offer.history.at(-1).to)}`));
      })))] : []));
  };
  return {
    element, show,
    point(id) { for (const row of body.querySelectorAll('tr[data-id]')) row.classList.toggle('pointed', row.dataset.id === id); },
  };
}
