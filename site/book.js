// The page's data with its indexes: names, today's date, the scale of each kind, and a model priced as the settings ask.
import { addDays, exactDollars, shortTokens, tickDollars, words } from './format.js';
import { cost, entryOn, lasting, moments, mostly, quote, sellersOf, settle } from './price.js';

export const data = JSON.parse(document.getElementById('page-data').textContent);
export const models = new Map(data.models.map((model) => [model.id, model]));
export const offers = data.models.flatMap((model) => (model.offers ?? []).map((offer) => ({ model, offer })));

export const unit = (name) => ({ label: words(name), ...data.units?.[name] });
export const sellerName = (key) => data.sellers?.[key]?.name ?? words(key);
export const makerName = (key) => data.makers?.[key] ?? (key ? words(key) : '');
export const kindName = (key) => data.kinds?.[key] ?? words(key);
export const isLive = (model) => model.offers.some((offer) => !offer.gone);
export const firstSeen = (model) => model.offers.reduce((first, { first: day }) => (day && (!first || day < first) ? day : first), '');

/* ---------- days ---------- */

/** The reader's own date in UTC. */
export function today() {
  return new Date().toISOString().slice(0, 10);
}
export const firstDate = offers.reduce((first, { offer }) => {
  const from = offer.history?.[0]?.from;
  return from && from < first ? from : first;
}, data.updated);

/* ---------- workloads ---------- */

export const WORKLOADS = {
  blend: { name: 'Blend 3:1', input: 750000, cached: 0, output: 250000, says: '1M tokens, 3 in : 1 out' },
  agent: { name: 'Agent session', input: 300000, cached: 4000000, output: 40000, says: 'an agent session' },
  chat: { name: 'Chat', input: 20000, cached: 0, output: 5000, says: 'a chat' },
};
/** The one kind whose models are priced by a workload; every other goes by its main unit. */
export const hasWorkload = (kind) => kind === 'chat';

export function workloadOf(settings) {
  if (settings.work !== 'custom') return WORKLOADS[settings.work];
  const { in: input, cached, out: output } = settings;
  const parts = [input && `${shortTokens(input)} in`, cached && `${shortTokens(cached)} cached`, output && `${shortTokens(output)} out`];
  return { name: 'Custom', input, cached, output, says: parts.filter(Boolean).join(', ') || 'no tokens' };
}

/* ---------- what there is to choose from ---------- */

const offersAsked = (when) => [when].flat().flatMap((one) => [one?.offer ?? []].flat());
/** Every speed on sale, most models offering it first; standard is the settings' own first choice. */
export const speeds = (() => {
  const count = new Map();
  for (const model of data.models) {
    const found = new Set((model.offers ?? []).flatMap((offer) => [
      offer.terms?.offer ?? [],
      ...(offer.history ?? []).flatMap((entry) => (entry.conditions ?? []).flatMap((condition) => offersAsked(condition.when))),
    ]).flat());
    found.delete('free');
    for (const speed of found) count.set(speed, (count.get(speed) ?? 0) + 1);
  }
  return [...count].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1)).map(([speed]) => speed);
})();

const unitCounts = new Map();
/** The units a kind is priced in, the one most of its plain live offers are priced in first. */
export function unitsOf(kind) {
  if (unitCounts.has(kind)) return unitCounts.get(kind);
  const count = new Map();
  for (const model of data.models) {
    if (model.kind !== kind || !isLive(model)) continue;
    for (const offer of model.offers) {
      if (offer.gone || offer.terms) continue;
      for (const [name, value] of Object.entries(offer.history?.at(-1)?.prices ?? {})) {
        if (value > 0) count.set(name, (count.get(name) ?? 0) + 1);
      }
    }
  }
  const units = [...count].sort((a, b) => b[1] - a[1]).map(([name]) => name);
  unitCounts.set(kind, units);
  return units;
}
/** The price columns of a kind: a workload's own units, else the four most frequent. */
export const columnsOf = (kind) => (hasWorkload(kind) ? ['input', 'cache_read', 'output'] : unitsOf(kind).slice(0, 4));

/* ---------- the question the settings ask ---------- */

export function askOf(settings, kind) {
  const now = new Date();
  return {
    date: settings.on || today(),
    minute: now.getUTCHours() * 60 + now.getUTCMinutes(),
    hour: settings.hour,
    speed: settings.speed,
    promptTokens: settings.size,
    workload: hasWorkload(kind) ? workloadOf(settings) : null,
    main: unitsOf(kind)[0],
    units: data.units ?? {},
    sellers: data.sellers ?? {},
  };
}
/** "Cost of 1M tokens, 3 in : 1 out" or "Price per hour of audio": what the scale measures. */
export const measureWords = (ask) => (ask.workload ? `Cost of ${ask.workload.says}` : ask.main ? `${unit(ask.main).tokens ? `${unit(ask.main).label}, price` : 'Price'} ${perWords(ask.main)}` : 'Price');
export const forWords = (ask) => (ask.workload ? `for ${ask.workload.says}` : ask.main ? perWords(ask.main) : '');
export const perWords = (name) => (!name ? '' : unit(name).per ? `per ${unit(name).per}` : `for ${unit(name).label.toLowerCase()}`);
/** A price with its unit's name in words, and the tip naming every unit an offer has. */
export const pricedUnit = (name, value) => `${unit(name).label}: ${exactDollars(value)}${unit(name).per ? ` per ${unit(name).per}` : ''}`;
export function ownPrice(found, kind) {
  const prices = found?.price.prices ?? {};
  const names = Object.keys(prices);
  if (!names.length) return null;
  const name = unitsOf(kind).find((one) => one in prices) ?? names[0];
  return { name, value: prices[name], text: `${unit(name).label} ${exactDollars(prices[name])}`, tip: names.map((one) => pricedUnit(one, prices[one])).join(', ') };
}

/**
 * One model under one question: every seller's quote cheapest first, and the one that is shown.
 * `seller` limits the shown one to that seller, `of: 'maker'` to the model's own maker.
 */
export function evaluate(model, ask, { seller = '', of = 'cheapest' } = {}) {
  const sellers = sellersOf(model, ask);
  const priced = sellers.filter((one) => one.value !== null);
  let shown = sellers[0];
  if (seller) shown = sellers.find((one) => one.seller === seller);
  else if (of === 'maker') shown = sellers.find((one) => one.isMaker);
  return { model, sellers, priced, shown };
}
/** Every stretch of days on which no seller of a model changed anything: `{from, to}`. */
function stretches(model) {
  const dates = new Set(model.offers.flatMap((offer) => (offer.history ?? []).flatMap((entry) => [entry.from, entry.to ?? []].flat())));
  return [...dates].sort().map((from, turn, all) => ({ from, to: all[turn + 1] }));
}
/** Adds the week of quotes of a stretch to the spans of a chart's line, `{from, to, value, low, high}`; a price that stood still is one span. */
function lengthen(spans, { from, to }, week, read) {
  const next = mostly(week, read);
  if (!next) return;
  const last = spans.at(-1);
  if (last?.to === from && ['value', 'low', 'high'].every((key) => settle(last[key]) === settle(next[key]))) last.to = to;
  else spans.push({ from, to, ...next });
}
/** The lines of a price chart, one per seller. `read(quote)` gives the number to draw, null for none. */
export function sellerLines(model, ask, read) {
  const lines = new Map();
  for (const stretch of stretches(model)) {
    for (const found of sellersOf(model, { ...lasting(ask), date: stretch.from })) {
      if (!lines.has(found.seller)) lines.set(found.seller, { id: found.seller, label: sellerName(found.seller), own: found.isMaker, spans: [] });
      lengthen(lines.get(found.seller).spans, stretch, found.week ?? [{ ...found, lasts: 1 }], read);
    }
  }
  return [...lines.values()].filter((line) => line.spans.length);
}
/** The spans of a model's one line: at each hour of the week the price of the seller the settings choose, who may be another at the peak. */
export function modelSpans(model, ask, of) {
  const spans = [];
  for (const stretch of stretches(model)) {
    const hours = ask.hour === 'now' ? moments(model.offers.map((offer) => entryOn(offer, stretch.from))) : [{ lasts: 1 }];
    lengthen(spans, stretch, hours.map((moment) => ({ ...evaluate(model, { ...ask, date: stretch.from, moment }, { of }).shown, lasts: moment.lasts })));
  }
  return spans;
}
/** How the number an offer is compared by last moved before the asked day: `{ratio, was, now, date}`, null when it never did. */
export function lastMove(offer, ask) {
  const entries = (offer.history ?? []).filter((entry) => entry.from <= ask.date);
  let later = null;
  for (const entry of entries.reverse()) {
    const value = quote(offer, { ...lasting(ask), date: entry.from })?.value ?? null;
    if (later && later.entry.from !== entry.to) return null;
    if (later && value !== null && later.value !== null && settle(value) !== settle(later.value)) {
      return { ratio: value ? later.value / value : Infinity, was: value, now: later.value, date: later.entry.from };
    }
    later = { entry, value };
  }
  return null;
}
/** The last day anybody sold a model that is gone. */
export function lastDay(model) {
  const ends = model.offers.map((offer) => offer.history?.at(-1)).filter(Boolean).map((entry) => entry.to ?? today());
  return ends.length ? addDays(ends.reduce((a, b) => (a > b ? a : b)), -1) : today();
}
export const soldOn = (model, date) => model.offers.some((offer) => entryOn(offer, date));

/** The largest value of a fact any live offer states; every offer's once the model is gone. */
export function factOf(model, name) {
  const from = isLive(model) ? model.offers.filter((offer) => !offer.gone) : model.offers;
  const values = from.map((offer) => offer.facts?.[name]).filter((value) => typeof value === 'number');
  return values.length ? Math.max(...values) : undefined;
}

/* ---------- the scale ---------- */

const STEPS = [1, 2, 5];
const scales = new Map();

/** A scale of one kind and workload: the same ends for every model, every day and every view. */
export function scaleOf(kind, ask) {
  const key = `${kind} ${ask.workload ? [ask.workload.input, ask.workload.cached, ask.workload.output] : ''}`;
  if (scales.has(key)) return scales.get(key);
  let [low, high] = [Infinity, 0];
  for (const { model, offer } of offers) {
    if (model.kind !== kind) continue;
    for (const entry of offer.history ?? []) {
      for (const one of [entry, ...(entry.conditions ?? [])]) {
        if (one.no_price) continue;
        const prices = { ...entry.prices };
        for (const [name, price] of Object.entries(one.prices ?? {})) {
          if (price === null) delete prices[name];
          else prices[name] = price;
        }
        if (one.factor !== undefined) {
          for (const name of Object.keys(prices)) prices[name] *= typeof one.factor === 'object' ? (one.factor[name] ?? 1) : one.factor;
        }
        const value = ask.workload ? cost(prices, ask.workload, ask.units) : prices[ask.main];
        if (value > 0) [low, high] = [Math.min(low, value), Math.max(high, value)];
      }
    }
  }
  const scale = high ? makeScale(low, high) : null;
  scales.set(key, scale);
  return scale;
}

function makeScale(low, high) {
  const ticks = [];
  for (let power = Math.floor(Math.log10(low)); ticks.length < 200; power += 1) {
    for (const step of STEPS) ticks.push({ value: Number((step * 10 ** power).toPrecision(1)), major: step === 1 });
    if (ticks.at(-1).value >= high * 1.0001) break;
  }
  while (ticks[1].value <= low) ticks.shift();
  while (ticks.length > 2 && ticks.at(-2).value >= high) ticks.pop();
  // One decade is the least a reader can learn a scale on.
  const [from, to] = [Math.log10(ticks[0].value), Math.max(Math.log10(ticks.at(-1).value), Math.log10(ticks[0].value) + 1)];
  return {
    ticks: ticks.map((tick) => ({ ...tick, label: tickDollars(tick.value) })),
    /** Where a price stands, 0 to 1; a free one has no place on a logarithmic scale and stands before it. */
    at: (value) => Math.max(0, Math.min(1, (Math.log10(value) - from) / (to - from))),
    value: (at) => 10 ** (from + at * (to - from)),
  };
}
