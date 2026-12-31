// The address is the state: a path, and every setting that differs from its default.
import { data, firstDate, speeds, today, WORKLOADS } from './book.js';

const oneOf = (...allowed) => (text) => (allowed.includes(text) ? text : undefined);
const count = (text) => (/^\d{1,12}$/.test(text) ? Number(text) : undefined);
const isDay = (text) => /^\d{4}-\d\d-\d\d$/.test(text) && !Number.isNaN(Date.parse(text)) && new Date(text).toISOString().startsWith(text);
const has = (table) => (text) => (Object.hasOwn(table ?? {}, text) ? text : undefined);

// key: [the default, how the address's text becomes a value; undefined leaves the default]
const SHARED = {
  work: ['blend', oneOf(...Object.keys(WORKLOADS), 'custom')],
  in: [0, count],
  cached: [0, count],
  out: [0, count],
  size: [10000, count],
  speed: ['standard', oneOf(...speeds)],
  hour: ['now', oneOf('cheap', 'peak')],
  on: ['', (text) => (isDay(text) && text >= firstDate && text < today() ? text : undefined)],
  of: ['cheapest', oneOf('maker')],
};
const LIST = {
  kind: ['', has(data.kinds)],
  q: ['', (text) => text.slice(0, 100)],
  maker: ['', has(data.makers)],
  seller: ['', has(data.sellers)],
  context: [0, count],
  gone: [false, (text) => (text === '1' ? true : undefined)],
  sort: ['', (text) => (/^-?[\w.:-]{1,60}$/.test(text) ? text : undefined)],
  from: [0, (text) => (Number(text) > 0 ? Number(text) : undefined)],
  to: [0, (text) => (Number(text) > 0 ? Number(text) : undefined)],
};
const ALL = { ...SHARED, ...LIST };
const defaults = () => Object.fromEntries(Object.entries(ALL).map(([key, [rest]]) => [key, rest]));

export const settings = defaults();
export const route = { view: 'models', arg: '', query: {} };
export const isDefault = (keys) => keys.every((key) => settings[key] === ALL[key][0]);
export const LIST_KEYS = Object.keys(LIST);
export const SHARED_KEYS = Object.keys(SHARED);

/** An address of the page. It keeps the settings every view shares; a view's own keys come from `extra`. */
export function address(path, extra = {}) {
  const query = new URLSearchParams();
  const wanted = { ...Object.fromEntries(SHARED_KEYS.map((key) => [key, settings[key]])), ...extra };
  for (const [key, value] of Object.entries(wanted)) {
    if (value !== '' && value !== undefined && value !== ALL[key]?.[0]) query.set(key, value === true ? '1' : value);
  }
  if (wanted.work !== 'custom') for (const key of ['in', 'cached', 'out']) query.delete(key);
  const text = query.toString();
  return `#${path}${text ? `?${text}` : ''}`;
}
export const modelAddress = (id) => address(`/model/${encodeURIComponent(id)}`);

const ownPath = () => location.hash.slice(1).split('?')[0] || '/';
const ownExtra = () => (route.view === 'models' ? Object.fromEntries(LIST_KEYS.map((key) => [key, settings[key]])) : route.query);

/** The old page's address said in the new page's words; null when it is none. */
function fromOld(hash) {
  if (hash.startsWith('#/') || !hash.includes('=')) return null;
  const old = new URLSearchParams(hash.slice(1));
  const query = { on: old.get('day'), speed: old.get('mode'), hour: old.get('peak') === '1' ? 'peak' : null };
  const text = (extra) => new URLSearchParams(Object.entries({ ...query, ...extra }).filter(([, value]) => value)).toString();
  const key = old.get('model');
  const join = (path, said) => (said ? `#${path}?${said}` : `#${path}`);
  if (!key) return join('/', text({ q: old.get('q') }));
  const [seller, ...rest] = key.split('/');
  const found = data.models.find((model) => model.offers.some((offer) => offer.seller === seller && offer.model_id === rest.join('/')));
  return join(`/model/${encodeURIComponent(found?.id ?? key)}`, text());
}

/** Reads the address into `route` and `settings`. */
export function readAddress() {
  const old = fromOld(location.hash);
  if (old) history.replaceState(history.state, '', old);
  const [path, query = ''] = location.hash.slice(1).split('?');
  const [view = '', ...rest] = path.split('/').filter(Boolean);
  let arg = rest.join('/');
  try { arg = decodeURIComponent(arg); } catch { /* A lone % stands for itself. */ }
  Object.assign(route, { view: view || 'models', arg, query: {} });
  Object.assign(settings, defaults());
  for (const [key, text] of new URLSearchParams(query)) {
    if (!Object.hasOwn(ALL, key)) route.query[key] = text;
    else if (key in SHARED || route.view === 'models') settings[key] = ALL[key][1](text) ?? ALL[key][0];
    else route.query[key] = text;
  }
}

let listener = () => {};
export const onChange = (heard) => { listener = heard; };

let pending = 0;
/** Writes the settings into the address without a step in the history. Browsers refuse a write at every letter typed. */
export function writeAddress() {
  clearTimeout(pending);
  pending = 0;
  const next = address(ownPath(), ownExtra());
  if (next !== location.hash) history.replaceState(history.state, '', next);
}
// A link has to leave from an address that is up to date, or the way back loses the last letters.
addEventListener('click', () => { if (pending) writeAddress(); }, true);

export function set(change, { soon = false } = {}) {
  Object.assign(settings, change);
  clearTimeout(pending);
  if (soon) pending = setTimeout(writeAddress, 300);
  else writeAddress();
  listener(Object.keys(change));
}
export const reset = (keys) => set(Object.fromEntries(keys.map((key) => [key, ALL[key][0]])));
