// The hours of a week at which a model costs more, in the reader's own time zone.
import { sellerName } from './book.js';
import { h, s } from './dom.js';
import { clock, list, percent, words } from './format.js';
import { entryOn, moments, quote, settle } from './price.js';
import { onWidth } from './ruler.js';

const WEEK = 7 * 1440;
const NAMES = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
const START = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];
const wrap = (minute) => ((minute % WEEK) + WEEK) % WEEK;

/** `[{sellers, spans, ratio}]`: the peak spans of a week in UTC minutes from Monday, one entry for each distinct schedule. */
export function schedules(model, ask) {
  const found = new Map();
  for (const offer of model.offers) {
    const entry = entryOn(offer, ask.date);
    if (!entry || offer.terms?.offer) continue;
    const points = moments(entry).map((at) => ({ start: START.indexOf(at.weekday) * 1440 + at.minute, value: quote(offer, { ...ask, moment: at, hour: 'now' })?.value ?? null }))
      .filter((point) => point.value !== null).sort((a, b) => a.start - b.start);
    if (points.length < 2) continue;
    const low = Math.min(...points.map((point) => point.value));
    const high = Math.max(...points.map((point) => point.value));
    if (settle(low) === settle(high)) continue;
    const spans = [];
    for (const [turn, point] of points.entries()) {
      if (settle(point.value) === settle(low)) continue;
      const end = points[turn + 1]?.start ?? WEEK;
      if (spans.at(-1)?.[1] === point.start) spans.at(-1)[1] = end;
      else spans.push([point.start, end]);
    }
    const key = JSON.stringify([spans, low === 0 ? 'free' : settle(high / low)]);
    if (!found.has(key)) found.set(key, { sellers: new Set(), spans, ratio: high / low });
    found.get(key).sellers.add(sellerName(offer.seller));
  }
  return [...found.values()].map((one) => ({ ...one, sellers: [...one.sellers] }));
}

const duration = (minutes) => [Math.floor(minutes / 60) && `${Math.floor(minutes / 60)} h`, minutes % 60 && `${minutes % 60} min`].filter(Boolean).join(' ') || '0 min';

/** One schedule as a grid of a week with the sentence that says what holds now. */
export function hoursGrid({ sellers, spans, ratio }) {
  const now = new Date();
  const offset = -now.getTimezoneOffset();
  const utc = ((now.getUTCDay() + 6) % 7) * 1440 + now.getUTCHours() * 60 + now.getUTCMinutes();
  const isPeak = spans.some(([from, to]) => from <= utc && utc < to);
  const turns = spans.flat().map((minute) => ({ minute, away: wrap(minute - utc) || WEEK })).filter(({ minute }) => {
    const [before, after] = [wrap(minute - 1), wrap(minute)].map((at) => spans.some(([from, to]) => from <= at && at < to));
    return before !== after;
  }).sort((a, b) => a.away - b.away);
  const next = turns[0];
  const when = next && `${next.away >= 1440 ? `${NAMES[Math.floor(wrap(next.minute + offset) / 1440)]} ` : ''}${clock(wrap(next.minute + offset) % 1440)} (in ${duration(next.away)})`;
  const who = list(sellers);
  const zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
  const sentence = h('p', { class: 'hours-now' }, h('span', { class: isPeak ? 'dot is-warning' : 'dot is-success' }), isPeak ? `Peak now at ${who}` : `Cheap now at ${who}`, when && (isPeak ? `, until ${when}.` : `, until ${when}.`));
  const key = h('p', { class: 'hours-key' }, h('i'), `Peak hours, ${ratio === Infinity ? 'free' : percent(ratio)}`, h('span', null, `Times in ${words(zone.split('/').at(-1))}, UTC${offset < 0 ? '−' : '+'}${duration(Math.abs(offset)).replace(/ (h|min)/g, '').replace(' ', ':')}`));

  const paper = h('div', { class: 'hours-paper' });
  const [left, row, gap, top] = [40, 18, 4, 18];
  const height = top + 7 * (row + gap);
  onWidth(paper, (width) => {
    const x = (minute) => left + ((width - left - 1) * minute) / 1440;
    const y = (day) => top + day * (row + gap);
    const parts = spans.flatMap(([from, to]) => {
      const cut = [];
      for (let at = from + offset, end = to + offset; at < end;) {
        const stop = Math.min(end, (Math.floor(at / 1440) + 1) * 1440);
        cut.push([Math.floor(wrap(at) / 1440), wrap(at) % 1440, stop - at]);
        at = stop;
      }
      return cut;
    });
    const local = wrap(utc + offset);
    const step = width < 480 ? 6 : 3;
    paper.replaceChildren(s('svg', { width, height, viewBox: `0 0 ${width} ${height}`, role: 'img', 'aria-label': `Peak hours of a week at ${who}` },
      Array.from({ length: 24 / step }, (_, turn) => s('text', { x: x(turn * step * 60), y: 10 }, clock(turn * step * 60))),
      NAMES.map((name, day) => [s('text', { x: 0, y: y(day) + 13 }, name), s('rect', { class: 'hours-day', x: left, y: y(day), width: width - left - 1, height: row, rx: 3 })]),
      parts.map(([day, from, long]) => s('rect', { class: 'hours-peak', x: x(from), y: y(day), width: x(from + long) - x(from), height: row, rx: 3 })),
      Array.from({ length: 23 }, (_, turn) => s('path', { class: 'hours-cut', d: `M${x((turn + 1) * 60).toFixed(1)} ${top}V${height - gap}` })),
      s('rect', { class: 'hours-here', x: x(Math.floor((local % 1440) / 60) * 60), y: y(Math.floor(local / 1440)) - 1, width: x(60) - x(0), height: row + 2, rx: 4 })));
  });
  return h('div', { class: 'hours' }, sentence, paper, key);
}
