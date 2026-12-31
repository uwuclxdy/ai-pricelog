// What an offer costs: pure functions over the page's data, without a document.
// A name this file has never seen never changes a price in silence: the result says `exact: false` and names it.

export const DAYS = ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'];

const ENTRY_FIELDS = new Set(['from', 'to', 'prices', 'list', 'conditions', 'no_price']);
const CONDITION_FIELDS = new Set(['when', 'prices', 'factor', 'no_price', 'quota_multiplier', 'list', 'via']);
// A condition on one of these does not apply to somebody who asked for none of it, and the price stays exact.
const PLAIN = new Set(['offer', 'region', 'plan', 'platform', 'quantization']);

const isObject = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);
/** Minutes since midnight as the clock reading a window is written in: 90 is 130, 01:30. */
export const clockReading = (minute) => Math.floor(minute / 60) * 100 + (minute % 60);
/** The other way round: 1630 is minute 990. */
export const minuteOf = (reading) => Math.floor(reading / 100) * 60 + (reading % 100);
export const weekdayOf = (date) => DAYS[new Date(`${date}T00:00:00Z`).getUTCDay()];

function inRange(range, value) {
  const tests = { min: value >= range.min, max: value <= range.max, above: value > range.above, below: value < range.below };
  const keys = Object.keys(range);
  if (!keys.length || !keys.every((key) => key in tests && typeof range[key] === 'number')) return undefined;
  return keys.every((key) => tests[key]);
}

/** Whether one test holds: true, false, or undefined when this file cannot read it. */
function holds(key, test, asked) {
  if (key === 'days') {
    const days = [test].flat();
    return days.every((day) => DAYS.includes(day)) ? days.includes(asked.weekday) : undefined;
  }
  if (key === 'window') {
    if (!Array.isArray(test) || test.length !== 2 || !test.every(Number.isFinite)) return undefined;
    const now = clockReading(asked.minute);
    return test[0] <= now && now < test[1];
  }
  if (key === 'input_tokens') {
    if (typeof test === 'number') return test === asked.promptTokens;
    return isObject(test) ? inRange(test, asked.promptTokens) : undefined;
  }
  if (PLAIN.has(key)) return isObject(test) ? undefined : [test].flat().includes(asked[key]);
  return undefined;
}

/** Whether a `when` applies: true, false, or the names of what kept it from being read. */
export function applies(when, asked) {
  if (when === undefined) return true;
  if (Array.isArray(when)) {
    const results = when.map((one) => applies(one, asked));
    if (results.includes(true)) return true;
    const unread = results.filter(Array.isArray).flat();
    return unread.length ? unread : false;
  }
  if (!isObject(when)) return ['when'];
  const unread = [];
  for (const [key, test] of Object.entries(when)) {
    if (key === 'except') {
      const others = [test].flat().map((one) => applies(one, asked));
      if (others.includes(true)) return false;
      unread.push(...others.filter(Array.isArray).flat());
      continue;
    }
    const held = holds(key, test, asked);
    if (held === false) return false;
    if (held === undefined) unread.push(key);
  }
  return unread.length ? unread : true;
}

const speaksOf = (when, key) => (Array.isArray(when) ? when : [when]).some((one) => isObject(one) && key in one);

/** The history entry in force on a day; undefined on a day the offer did not exist. */
export const entryOn = (offer, date) => offer.history?.findLast((entry) => entry.from <= date && (!entry.to || date < entry.to));

/**
 * The prices of an offer for one request: `{prices, exact, unknown}`, with `no_price`, `quota` and `list` where the data says so.
 * null when the offer has no price that day or does not sell at the asked speed.
 */
export function offerPrice(offer, { date, minute = 0, weekday = weekdayOf(date), promptTokens = 0, offer: speed = 'standard' }) {
  const own = offer.terms?.offer;
  if (own !== undefined && own !== speed) return null;
  const entry = entryOn(offer, date);
  if (!entry) return null;
  const asked = { weekday, minute, promptTokens, offer: speed === 'standard' ? undefined : speed };
  const unknown = Object.keys(entry).filter((key) => !ENTRY_FIELDS.has(key));
  const prices = { ...entry.prices };
  const factors = [];
  const result = { prices, list: { ...entry.list } };
  let sells = own !== undefined || speed === 'standard';
  if (entry.no_price) result.no_price = entry.no_price;
  for (const condition of entry.conditions ?? []) {
    const odd = Object.keys(condition).filter((key) => !CONDITION_FIELDS.has(key));
    const applied = applies(condition.when, asked);
    if (applied === false) continue;
    if (odd.length || applied !== true) {
      unknown.push(...odd, ...(applied === true ? [] : applied));
      continue;
    }
    if (speaksOf(condition.when, 'offer')) sells = true;
    if (condition.no_price) result.no_price = condition.no_price;
    if (condition.quota_multiplier !== undefined) result.quota = condition.quota_multiplier;
    if (condition.factor !== undefined) factors.push(condition.factor);
    if (condition.prices || condition.list) result.list = { ...result.list, ...condition.list };
    for (const [unit, price] of Object.entries(condition.prices ?? {})) {
      if (price === null) delete prices[unit];
      else prices[unit] = price;
    }
  }
  if (!sells) return null;
  for (const factor of factors) {
    for (const unit of Object.keys(prices)) prices[unit] *= isObject(factor) ? (factor[unit] ?? 1) : factor;
  }
  if (result.no_price) result.prices = {};
  return { ...result, exact: !unknown.length, unknown: [...new Set(unknown)] };
}

/** What a workload `{input, cached, output}` in tokens costs, or null when a price it needs is missing. */
export function cost(prices, workload, units = {}) {
  const needs = { input: workload.input, cache_read: workload.cached, output: workload.output };
  let total = 0;
  for (const [unit, tokens] of Object.entries(needs)) {
    if (!tokens) continue;
    const price = prices[unit] ?? prices[units[unit]?.falls_back];
    if (typeof price !== 'number') return null;
    total += (tokens * price) / 1e6;
  }
  return total;
}

export function edgesOf(when, edges) {
  for (const one of [when].flat()) {
    if (!isObject(one)) continue;
    if (Array.isArray(one.window)) for (const reading of one.window) edges.minutes.add(minuteOf(reading) % 1440);
    if (one.window || one.days) edges.timed = true;
    if (one.except) edgesOf(one.except, edges);
  }
}

/** Every moment of a week at which the prices of a history entry, or of any of several, can change, with the minutes it `lasts`; one moment when no clock matters. */
export function moments(entries) {
  const edges = { minutes: new Set([0]), timed: false };
  for (const condition of [entries].flat().flatMap((entry) => entry?.conditions ?? [])) edgesOf(condition.when, edges);
  if (!edges.timed) return [{ weekday: 'monday', minute: 0, lasts: 1440 }];
  const minutes = [...edges.minutes].sort((a, b) => a - b);
  return DAYS.flatMap((weekday) => minutes.map((minute, turn) => ({ weekday, minute, lasts: (minutes[turn + 1] ?? 1440) - minute })));
}

/** The cheapest and the dearest hour of a week for `measure(price)`: `{low, high}`, each `{value, price, weekday, minute}`. */
export function priceRange(offer, asked, measure) {
  let low = null;
  let high = null;
  for (const moment of moments(entryOn(offer, asked.date))) {
    const price = offerPrice(offer, { ...asked, ...moment });
    if (!price) return null;
    const value = measure(price.prices);
    const found = { value, price, ...moment };
    if (!low || (value !== null && (low.value === null || value < low.value))) low = found;
    if (!high || (value !== null && (high.value === null || value > high.value))) high = found;
  }
  return low && { low, high };
}

export const costRange = (offer, asked, units, workload) => {
  const range = priceRange(offer, asked, (prices) => cost(prices, workload, units));
  return range && { low: range.low.value, high: range.high.value };
};

/** Of the numbers `read` finds in a week of quotes the one that lasts longest, the lower on a tie, with both ends: `{value, low, high}`. */
export function mostly(week, read = (one) => one.value) {
  const lasts = new Map();
  for (const one of week) {
    const value = read(one);
    if (typeof value === 'number') lasts.set(value, (lasts.get(value) ?? 0) + one.lasts);
  }
  if (!lasts.size) return null;
  const [[value]] = [...lasts].sort((a, b) => b[1] - a[1] || a[0] - b[0]);
  return { value, low: Math.min(...lasts.keys()), high: Math.max(...lasts.keys()) };
}
/** The question for a price through time, which must not depend on the minute the page is opened. */
export const lasting = (ask) => (ask.hour === 'now' ? { ...ask, hour: 'most' } : ask);

/**
 * One offer as the settings ask for it: its prices and the one number it is placed and compared by.
 * That number is the workload's cost for a kind of model with a workload, else the price of the kind's main unit.
 * The hour `most` of `lasting` gives the price of most hours, and `week` with all of them.
 */
export function quote(offer, ask) {
  if (ask.hour === 'most') {
    const week = moments(entryOn(offer, ask.date)).map((at) => ({ ...quote(offer, { ...ask, hour: 'now', moment: at }), lasts: at.lasts })).filter((one) => one.price);
    const usual = mostly(week)?.value;
    const at = week.find((one) => one.value === usual) ?? week[0];
    return at ? { offer, price: at.price, value: at.value, week } : null;
  }
  const measure = (prices) => (ask.workload ? cost(prices, ask.workload, ask.units) : (prices[ask.main] ?? null));
  const asked = {
    date: ask.date,
    weekday: ask.moment ? ask.moment.weekday : weekdayOf(ask.date),
    minute: ask.moment ? ask.moment.minute : ask.minute,
    promptTokens: ask.promptTokens,
    offer: ask.speed,
  };
  let price;
  if (ask.hour === 'now') price = offerPrice(offer, asked);
  else price = priceRange(offer, asked, measure)?.[ask.hour === 'peak' ? 'high' : 'low'].price;
  return price ? { offer, price, value: measure(price.prices) } : null;
}

/** Two prices that differ only by an exchange rate's last digits are one price. */
export const settle = (value) => (value === null ? Infinity : Number(value.toPrecision(4)));

/**
 * What a model costs at each seller, cheapest first, one quote per seller. Terms nobody asked for never compete: a free
 * offer, or one that needs a plan, counts only where nothing else is for sale.
 */
export function sellersOf(model, ask) {
  const best = new Map();
  const isMaker = (seller) => ask.sellers[seller]?.maker !== undefined && ask.sellers[seller].maker === model.maker;
  const take = (offers, speed) => {
    for (const offer of offers) {
      const found = quote(offer, speed ? { ...ask, speed } : ask);
      if (!found) continue;
      const old = best.get(offer.seller);
      if (!old || settle(found.value) < settle(old.value)) best.set(offer.seller, { ...found, seller: offer.seller, isMaker: isMaker(offer.seller) });
    }
  };
  take(model.offers.filter((offer) => !offer.terms?.plan));
  if (!best.size) take(model.offers.filter((offer) => offer.terms?.plan), 'standard');
  if (!best.size && ask.speed === 'standard') take(model.offers.filter((offer) => offer.terms?.offer === 'free'), 'free');
  return [...best.values()].sort((a, b) => settle(a.value) - settle(b.value) || b.isMaker - a.isMaker || (a.seller < b.seller ? -1 : 1));
}
