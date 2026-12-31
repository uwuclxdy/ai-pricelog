// What happened: every difference between two neighbouring history entries of an offer. Pure, without a document.
import { moments, offerPrice, settle } from './price.js';

const DAY = 86400000;
const OFTEN = 6;
const WINDOW = 30;
const dayOf = (date) => Date.parse(date) / DAY;

/** The entries by day: several on one day count once, by the last. */
function days(history) {
  const byDay = new Map();
  for (const entry of history) byDay.set(entry.from, entry);
  return [...byDay.values()];
}

function moves(was = {}, now = {}, when) {
  const found = [];
  for (const unit of new Set([...Object.keys(was), ...Object.keys(now)])) {
    const [old, next] = [was[unit] ?? undefined, now[unit] ?? undefined];
    if (old === next || (old !== undefined && next !== undefined && settle(old) === settle(next))) continue;
    const both = old !== undefined && next !== undefined;
    found.push({ unit, was: old, now: next, ...(when && { when }), ...(both && { ratio: old === 0 ? Infinity : next / old }) });
  }
  return found;
}
const size = (ratio) => (ratio === undefined ? -1 : ratio === 0 || ratio === Infinity ? 99 : Math.abs(Math.log(ratio)));

// A cached price stands behind the price it falls back to: that one falling to 0 is no news beside an input price six times as high.
const bySizeOf = (units) => (a, b) => Boolean(units?.[a.unit]?.falls_back) - Boolean(units?.[b.unit]?.falls_back) || size(b.ratio) - size(a.ratio);

function boundsOf(test) {
  if (typeof test === 'number') return [test];
  if (Array.isArray(test)) return test.flatMap(boundsOf);
  return test && typeof test === 'object' ? Object.values(test).filter((value) => typeof value === 'number') : [];
}

/** Whether two entries sell for the same at every moment of a week, speed and request size. */
function samePrice(offer, was, now) {
  const speeds = new Set(['standard']);
  const sizes = new Set([0]);
  for (const entry of [was, now]) {
    if (offer.terms?.offer) speeds.add(offer.terms.offer);
    for (const condition of entry.conditions ?? []) {
      for (const when of [condition.when].flat()) {
        if (!when || typeof when !== 'object') continue;
        for (const speed of [when.offer].flat()) if (typeof speed === 'string') speeds.add(speed);
        for (const size of boundsOf(when.input_tokens)) for (const near of [size - 1, size, size + 1]) if (near >= 0) sizes.add(near);
      }
    }
  }
  const points = new Map();
  for (const entry of [was, now]) for (const one of moments(entry)) points.set(`${one.weekday} ${one.minute}`, one);
  const say = (entry, asked) => {
    const price = offerPrice({ ...offer, history: [{ ...entry, to: undefined }] }, asked);
    return price ? JSON.stringify([Object.entries(price.prices).sort().map(([unit, value]) => [unit, settle(value)]), price.no_price ?? '']) : '';
  };
  for (const speed of speeds) {
    for (const promptTokens of sizes) {
      for (const { weekday, minute } of points.values()) {
        const asked = { date: '9999-12-31', weekday, minute, promptTokens, offer: speed };
        if (say(was, asked) !== say(now, asked)) return false;
      }
    }
  }
  return true;
}

function underPrices(base, condition) {
  if (condition.no_price) return {};
  const prices = { ...base };
  for (const [unit, price] of Object.entries(condition.prices ?? {})) {
    if (price === null) delete prices[unit];
    else prices[unit] = price;
  }
  if (condition.factor !== undefined) {
    for (const unit of Object.keys(prices)) prices[unit] *= typeof condition.factor === 'object' ? (condition.factor[unit] ?? 1) : condition.factor;
  }
  return prices;
}

/** What differs between two entries, or null: `{moves, added, lost, stated, list, noPrice, structural}`. */
function differ(was, now, units) {
  const key = (condition) => JSON.stringify(condition.when ?? {});
  const [old, next] = [new Map((was.conditions ?? []).map((one) => [key(one), one])), new Map((now.conditions ?? []).map((one) => [key(one), one]))];
  const plain = moves(was.prices, now.prices);
  const list = [];
  const noPrice = [];
  const under = [];
  let changed = false;
  for (const [when, one] of next) {
    if (!old.has(when)) continue;
    const before = old.get(when);
    if (before.factor !== one.factor) changed = true;
    if (JSON.stringify(before.list ?? null) !== JSON.stringify(one.list ?? null)) { changed = true; list.push({ when: one.when, was: before.list, now: one.list }); }
    if (before.no_price !== one.no_price) { changed = true; noPrice.push({ when: one.when, was: before.no_price, now: one.no_price }); }
    const both = before.factor !== one.factor || before.no_price !== one.no_price;
    const found = both ? moves(underPrices(was.prices, before), underPrices(now.prices, one), one.when) : moves(before.prices, one.prices, one.when);
    under.push(...found);
  }
  const priced = (one) => one.prices || one.factor !== undefined || one.no_price;
  const terms = (one) => one.factor !== undefined || one.no_price || one.list;
  const added = [...next].filter(([when, one]) => !old.has(when) && priced(one));
  const lost = [...old].filter(([when, one]) => !next.has(when) && priced(one));
  const stated = was.no_price !== now.no_price ? { was: was.no_price, now: now.no_price } : undefined;
  if (!plain.length && !under.length && !added.length && !lost.length && !stated && !list.length && !noPrice.length && !changed) return null;
  const bySize = bySizeOf(units);
  // The plain price speaks for the row; one under a condition only where the plain one stood still.
  return {
    moves: [...plain.sort(bySize), ...under.sort(bySize)], added: added.map(([, one]) => one.when), lost: lost.map(([, one]) => one.when),
    ...(stated && { stated }), ...(list.length && { list }), ...(noPrice.length && { noPrice }),
    structural: Boolean(list.length || noPrice.length || stated || changed || added.some(([, one]) => terms(one)) || lost.some(([, one]) => terms(one))),
  };
}

/** Marks every row of an offer that moved more than six times within thirty days. */
function markOften(rows) {
  const moved = rows.filter((row) => row.type === 'cheaper' || row.type === 'dearer');
  if (moved.some((row, first) => moved[first + OFTEN] && dayOf(moved[first + OFTEN].date) - dayOf(row.date) < WINDOW)) for (const row of rows) row.often = true;
}

const ORDER = ['cheaper', 'dearer', 'new', 'seller', 'back', 'gone', 'terms'];

/**
 * Every change of the data, newest first and the largest move of a day first. A row is `{date, type, model, offer, seller}` with
 * `moves` (`{unit, was, now, ratio, when}`, the one that speaks for the row first), `added` and `lost` conditions and `stated`.
 * `type` is `cheaper`, `dearer`, `new` (a model nobody sold before), `seller` (a known model at one more seller), `gone`, `back`
 * or `terms` (conditions alone). `often` marks an offer whose price moves too often to be counted as news.
 */
export function changesOf(data, { model: only, seller, from = '', until = '', often = false } = {}) {
  const all = [];
  for (const model of data.models) {
    if (only && model.id !== only) continue;
    const starts = model.offers.map((offer) => offer.history?.[0]?.from).filter(Boolean).sort();
    let isNew = true;
    for (const offer of [...model.offers].sort((a, b) => Boolean(a.terms) - Boolean(b.terms))) {
      if (!offer.history?.length) continue;
      const rows = [];
      const add = (date, type, more) => rows.push({ date, type, model, offer, seller: offer.seller, moves: [], ...more });
      const entries = days(offer.history);
      for (const [turn, entry] of entries.entries()) {
        const before = entries[turn - 1];
        if (!before) {
          const first = isNew && entry.from === starts[0];
          add(entry.from, first ? 'new' : 'seller', { prices: entry.prices });
          if (first) isNew = false;
        } else if (before.to && before.to < entry.from) {
          add(before.to, 'gone');
          add(entry.from, 'back', { moves: moves(before.prices, entry.prices).sort(bySizeOf(data.units)), prices: entry.prices });
        } else {
          let found = differ(before, entry, data.units);
          if (found && !found.structural && (before.conditions?.length || entry.conditions?.length) && samePrice(offer, before, entry)) found = null;
          if (found) {
            delete found.structural;
            const ratio = found.moves.find((move) => move.ratio !== undefined)?.ratio;
            add(entry.from, ratio === undefined ? 'terms' : ratio < 1 ? 'cheaper' : 'dearer', found);
          }
        }
      }
      if (entries.at(-1).to) add(entries.at(-1).to, 'gone');
      markOften(rows);
      all.push(...rows);
    }
  }
  const lead = (row) => size(row.moves[0]?.ratio);
  return all
    .filter((row) => row.date >= from && (!until || row.date <= until) && (!seller || row.seller === seller) && (often || !row.often))
    .sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : ORDER.indexOf(a.type) - ORDER.indexOf(b.type) || lead(b) - lead(a) || (a.model.name < b.model.name ? -1 : 1)));
}
