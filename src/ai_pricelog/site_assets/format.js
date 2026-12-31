// Numbers, dates and conditions in words. Every view writes them through here, so one price reads the same everywhere.

import { minuteOf } from './price.js';

const NARROW = '\u00A0';
const MONTHS = 'January February March April May June July August September October November December'.split(' ');
export const NONE = '–';

export const capital = (text) => text.charAt(0).toUpperCase() + text.slice(1);
export const words = (key) => capital(String(key).replace(/[-_]+/g, ' ').trim());

/** A price with four significant digits and at least two decimals: 1.20001 is 1.20, 0.003625 stays whole. */
export function digits(value) {
  if (value === 0) return '0.00';
  const places = Math.min(12, Math.max(2, 3 - Math.floor(Math.log10(Math.abs(value)))));
  return value.toFixed(places).replace(/(\.\d\d\d*?)0+$/, '$1');
}

/** A computed cost: two decimals, below ten cents two digits that count. */
export const costDigits = (value) => (value === 0 ? '0.00' : value.toFixed(value >= 0.0995 ? 2 : Math.min(12, 1 - Math.floor(Math.log10(value)))));
export const dollars = (value) => (value === 0 ? 'Free' : `$${costDigits(value)}`);
export const exactDollars = (value) => (value === 0 ? 'Free' : `$${digits(value)}`);
/** The label of a tick of the scale: $0.01, $1, $100. */
export const tickDollars = (value) => `$${Number(value.toPrecision(1))}`;

export function percent(ratio) {
  const value = (ratio - 1) * 100;
  const size = Math.abs(value);
  const text = size >= 9.95 || size === 0 ? size.toFixed(0) : size.toFixed(1).replace(/\.0$/, '');
  return `${value < 0 ? '−' : '+'}${text}${NARROW}%`;
}

export const plural = (count, one, many = `${one}s`) => `${count.toLocaleString('en')} ${count === 1 ? one : many}`;
export const list = (parts) => new Intl.ListFormat('en', { type: 'conjunction' }).format(parts);

/** 131072 is 128K, 393216 is 384K and 1048576 is 1M, as their makers say it; 262000 is 262K. */
export function tokens(count) {
  const isBinary = count >= 1024 && [count, count / 3].some((one) => Number.isInteger(Math.log2(one)));
  const round = isBinary ? (count / 1024) * 1000 / (count >= 1048576 ? 1.024 : 1) : count;
  if (round >= 999500) return `${Number((round / 1e6).toPrecision(3))}M`;
  return round >= 1000 ? `${Number((round / 1000).toPrecision(3))}K` : String(round);
}

/** 1.5M, 200k and 1,000,000 as numbers; null for anything else. */
export function readTokens(text) {
  const match = /^(\d+(?:\.\d+)?)([km]?)$/i.exec(text.replace(/[,\s]/g, ''));
  if (!match) return null;
  const value = Math.round(Number(match[1]) * { '': 1, k: 1e3, m: 1e6 }[match[2].toLowerCase()]);
  return value <= 1e12 ? value : null;
}
export function shortTokens(count) {
  for (const [size, sign] of [[1e6, 'M'], [1e3, 'K']]) {
    if (count >= size && Number.isInteger((count / size) * 100)) return `${count / size}${sign}`;
  }
  return count.toLocaleString('en');
}

/* ---------- days ---------- */

const DAY = 86400000;
const parts = (date) => date.split('-').map(Number);
export const dayNumber = (date) => Date.parse(`${date}T00:00:00Z`) / DAY;
export const addDays = (date, count) => new Date((dayNumber(date) + count) * DAY).toISOString().slice(0, 10);
export const longDate = (date) => { const [y, m, d] = parts(date); return `${d} ${MONTHS[m - 1]} ${y}`; };
export const shortDate = (date) => { const [y, m, d] = parts(date); return `${d} ${MONTHS[m - 1].slice(0, 3)} ${y}`; };
export const monthDay = (date) => { const [, m, d] = parts(date); return `${d} ${MONTHS[m - 1].slice(0, 3)}`; };
export function ago(date, today) {
  const days = dayNumber(today) - dayNumber(date);
  const size = Math.abs(days);
  const text = size < 1 ? 'today' : size < 45 ? `${size} d` : size < 700 ? `${Math.round(size / 30.4)} mo` : `${Math.round(size / 365)} y`;
  return days < 0 ? `in ${text}` : text;
}

/* ---------- conditions ---------- */

const pad = (value) => String(value).padStart(2, '0');
export const clock = (minute) => `${pad(Math.floor(minute / 60) % 24)}:${pad(minute % 60)}`;
const reading = (value) => (value === 2400 ? '24:00' : clock(minuteOf(value)));
const WEEK = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];
const short = (day) => (WEEK.includes(day) ? words(day).slice(0, 3) : String(day));

function dayWords(days) {
  const known = [days].flat().sort((a, b) => WEEK.indexOf(a) - WEEK.indexOf(b));
  const at = known.map((day) => WEEK.indexOf(day));
  const inRow = at.length > 2 && at.every((index, turn) => index >= 0 && index === at[0] + turn);
  return inRow ? `${short(known[0])}-${short(known.at(-1))}` : known.map(short).join(', ');
}

const rangeWords = { min: 'from', max: 'up to', above: 'over', below: 'under' };
function testWords(test, write = String) {
  if (Array.isArray(test)) return test.map((one) => testWords(one, write)).join(' or ');
  if (test === null || typeof test !== 'object') return typeof test === 'number' ? write(test) : String(test);
  return Object.entries(test).map(([key, value]) => `${rangeWords[key] ?? key} ${testWords(value, write)}`).join(', ');
}

/**
 * A `when` in words: "Mon-Fri 01:00-04:00 UTC", "Over 200K tokens per request", "Fast"; any other key as `key: value`.
 * `window` may also be a list of windows that share the rest.
 */
export function whenWords(when) {
  if (when === undefined) return 'Always';
  if (Array.isArray(when)) return when.map(whenWords).join(' or ');
  if (typeof when !== 'object' || !when) return String(when);
  const { days, window, input_tokens: size, offer, except, ...others } = when;
  const said = [];
  if (offer !== undefined) said.push([offer].flat().map(words).join(' or '));
  if (size !== undefined) said.push(words(`${testWords(size, shortTokens)} tokens per request`));
  const hours = (Array.isArray(window?.[0]) ? window : [window]).filter((one) => one?.length === 2).map(([from, to]) => `${reading(from)}-${reading(to)}`).join(' and ');
  if (days !== undefined || window !== undefined) said.push([days && dayWords(days), hours, 'UTC'].filter(Boolean).join(' '));
  for (const [key, test] of Object.entries(others)) said.push(`${key}: ${testWords(test)}`);
  if (except !== undefined) said.push(`except ${[except].flat().map(whenWords).join(' or ')}`);
  return said.join(', ') || 'Always';
}

/** The terms of an offer in a word or two: "Batch", "TEE", or `key: value` for a key without a name of its own. */
export const termWords = (terms) => Object.entries(terms).map(([key, value]) => {
  const said = String(value).length < 4 ? String(value).toUpperCase() : words(value);
  return key === 'offer' || key === 'plan' ? said : `${key}: ${value}`;
}).join(', ');

const NO_PRICE = { not_stated: NONE, on_request: 'on request', varies: 'varies', not_offered: 'not offered' };
export const noPriceWords = (reason) => NO_PRICE[reason] ?? words(reason).toLowerCase();
export const NO_PRICE_TIP = 'This index has no price for it yet';
