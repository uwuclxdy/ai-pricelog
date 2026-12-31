// Prices over time: one step line for each seller or model, a line that follows the pointer, a plate that lists the day.
import { h, s } from './dom.js';
import { addDays, dayNumber, longDate, monthDay } from './format.js';
import { onWidth, textWidth } from './ruler.js';

const HEIGHT = 292;
const TOP = 14;
const BOTTOM = 30;
const LABEL = 16;
const MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ');

function valueTicks(high) {
  const rough = high / 4;
  const power = 10 ** Math.floor(Math.log10(rough));
  const step = [1, 2, 2.5, 5, 10].find((one) => one * power >= rough) * power;
  return Array.from({ length: Math.floor((high * 1.0001) / step) + 1 }, (_, turn) => Number((turn * step).toPrecision(6)));
}

/** Days to name on the axis, first days of months where the time is long enough. */
function dayTicks(from, to, room) {
  const days = dayNumber(to) - dayNumber(from);
  const most = Math.max(2, Math.floor(room / 52));
  if (days < 75) {
    const step = Math.max(1, Math.ceil(days / most));
    return Array.from({ length: Math.floor(days / step) + 1 }, (_, turn) => addDays(to, -turn * step)).filter((day) => day >= from).map((day) => [day, monthDay(day)]);
  }
  const firsts = [];
  for (let [year, month] = from.split('-').map(Number); ;) {
    month += 1;
    if (month > 12) [year, month] = [year + 1, 1];
    const day = `${year}-${String(month).padStart(2, '0')}-01`;
    if (day > to) break;
    firsts.push([day, month === 1 ? String(year) : MONTHS[month - 1], month]);
  }
  const step = [1, 2, 3, 6, 12].find((one) => firsts.length / one <= most) ?? 24;
  return firsts.filter(([, , month]) => (month - 1) % Math.min(step, 12) === 0);
}

/**
 * `show({lines, from, to, title, write})` draws it. A line is `{id, label, own, best, spans: [{from, to, value, low, high}]}`; `own`
 * is the maker's in the accent, `best` the cheapest one, a span without `to` goes on. Where the price depends on the hour, a band
 * reaches from `low` to `high`. `write(value)` puts a price into words.
 */
export function priceChart() {
  let shown = null;
  let at = null;
  let scene = null;
  const plate = h('div', { class: 'plate chart-plate', hidden: true });
  const paper = h('div', { class: 'chart-paper', tabindex: 0, role: 'group' });
  const said = h('p', { class: 'sr-only', 'aria-live': 'polite' });
  const key = h('p', { class: 'chart-key' }, h('i'), 'The line is the price of most hours of the week, the band reaches from the cheapest hour to the dearest.');
  const element = h('div', { class: 'chart' }, paper, plate, said, key);
  const hoursOf = ({ value, low, high }) => [low < value && `cheapest hours ${shown.write(low)}`, high > value && `peak hours ${shown.write(high)}`].filter(Boolean).map((text) => `, ${text}`).join('');

  const draw = (width) => {
    if (!shown) return;
    const { lines, from, to } = shown;
    const write = (value) => shown.write(value).replace(/\.00$/, '');
    const spansOf = (line) => line.spans.filter((span) => span.value !== null && (span.to ?? '9') > from && span.from <= to);
    const values = lines.flatMap((line) => spansOf(line).map((span) => span.high));
    const high = Math.max(...values, 0) || 1;
    const ticks = valueTicks(high);
    const left = 12 + Math.max(...ticks.map((tick) => textWidth(write(tick), '400 11.5px "JetBrains Mono"')));
    const open = lines.filter((line) => { const last = spansOf(line).at(-1); return last && (!last.to || last.to > to); });
    const right = Math.min(width * 0.4, 22 + Math.max(0, ...open.map((line) => textWidth(line.label, '500 12.5px Onest'))));
    // Room past the axis is at most 40% of the chart: a label that needs more ends in an ellipsis, the plate keeps it whole.
    const room = Math.max(0, right - 22);
    const labelOf = (line) => {
      if (textWidth(line.label, '500 12.5px Onest') <= room) return line.label;
      let cut = line.label;
      while (cut.length > 1 && textWidth(`${cut}…`, '500 12.5px Onest') > room) cut = cut.slice(0, -1).trimEnd();
      return `${cut}…`;
    };
    const [start, end] = [dayNumber(from), dayNumber(to)];
    const top = Math.max(high, ticks.at(-1)) * 1.04;
    const x = (day) => left + ((Math.min(end, Math.max(start, dayNumber(day))) - start) / Math.max(1, end - start)) * (width - left - right);
    const y = (value) => HEIGHT - BOTTOM - (value / top) * (HEIGHT - TOP - BOTTOM);
    const path = (line) => {
      let d = '';
      let last = null;
      for (const span of spansOf(line)) {
        const [a, b, level] = [x(span.from), x(span.to ?? to), y(span.value)];
        d += `${last === span.from ? `V${level.toFixed(1)}` : `M${a.toFixed(1)} ${level.toFixed(1)}`}H${b.toFixed(1)}`;
        last = span.to;
      }
      return d;
    };
    const band = (line) => spansOf(line).filter((span) => span.low < span.high).map((span) => `M${x(span.from).toFixed(1)} ${y(span.high).toFixed(1)}H${x(span.to ?? to).toFixed(1)}V${y(span.low).toFixed(1)}H${x(span.from).toFixed(1)}Z`).join('');
    key.hidden = !lines.some(band);
    const rank = (line) => (line.own ? 2 : line.best ? 1 : 0);
    const drawn = [...lines].sort((a, b) => rank(a) - rank(b));
    const tone = (line) => `line${line.own ? ' own' : line.best ? ' best' : ''}`;
    const names = open.map((line) => ({ line, label: labelOf(line), level: y(spansOf(line).at(-1).value) })).sort((a, b) => a.level - b.level);
    let floor = TOP - LABEL / 2;
    for (const name of names) floor = (name.at = Math.max(name.level, floor + LABEL));
    let ceiling = HEIGHT - BOTTOM + LABEL / 2;
    for (const name of names.toReversed()) ceiling = (name.at = Math.min(name.at, ceiling)) - LABEL;
    const edge = width - right;
    const closed = [];
    const meets = (a, b) => a[0] < b[1] && b[0] < a[1] && a[2] < b[3] && b[2] < a[3];
    const strokes = lines.flatMap((line) => spansOf(line).flatMap((span, turn, all) => {
      const [from, until, level, next] = [x(span.from), x(span.to ?? to), y(span.value), all[turn + 1]];
      return [[from, until, level - 1, level + 1], ...(next && next.from === span.to ? [[until - 1, until + 1, Math.min(level, y(next.value)), Math.max(level, y(next.value))]] : [])];
    }));
    for (const line of lines) {
      const last = spansOf(line).at(-1);
      if (open.includes(line) || !last) continue;
      const wide = textWidth(line.label, '500 12.5px Onest');
      const at = Math.min(x(last.to) + 6, edge - 4 - wide);
      // A name stands where its line ends, or as near to that as no other name and the fewest lines run through it.
      const [best] = [0, -LABEL, LABEL, -2 * LABEL, 2 * LABEL, -3 * LABEL, 3 * LABEL].map((shift) => y(last.value) + shift).filter((place) => place >= TOP && place <= HEIGHT - BOTTOM)
        .map((place) => ({ line, x: at, at: place, box: [at - 2, at + wide + 2, place - LABEL / 2, place + LABEL / 2] })).filter((one) => !closed.some((other) => meets(one.box, other.box)))
        .map((one) => ({ ...one, hits: strokes.filter((stroke) => meets(one.box, stroke)).length })).sort((a, b) => a.hits - b.hits);
      if (best && at > left) closed.push(best);
    }
    const rule = s('path', { class: 'chart-rule', d: `M0 ${TOP - 6}V${HEIGHT - BOTTOM}`, visibility: 'hidden' });
    const dots = s('g');
    paper.setAttribute('aria-label', `${shown.title}. Left and right move through the days.`);
    paper.replaceChildren(s('svg', { width, height: HEIGHT, viewBox: `0 0 ${width} ${HEIGHT}`, 'aria-hidden': 'true' },
      ticks.map((tick) => [s('path', { class: tick ? 'chart-grid' : 'chart-base', d: `M${left} ${y(tick).toFixed(1)}H${edge}` }), s('text', { class: 'chart-value', x: left - 8, y: y(tick) + 4, 'text-anchor': 'end' }, write(tick))]),
      dayTicks(from, to, width - left - right).map(([day, text]) => s('text', { x: x(day), y: HEIGHT - 8, 'text-anchor': 'middle' }, text)),
      drawn.filter(band).map((line) => s('path', { class: `${tone(line)} chart-band`, 'data-id': line.id, d: band(line) })),
      drawn.map((line) => s('path', { class: tone(line), 'data-id': line.id, d: path(line) })),
      closed.map(({ line, x: x0, at: place }) => s('text', { class: `chart-name inside${line.own ? ' own' : line.best ? ' best' : ''}`, 'data-id': line.id, x: x0.toFixed(1), y: (place + 4).toFixed(1) }, line.label)),
      names.map(({ line, label, level, at: place }) => [
        s('path', { class: 'chart-lead', d: `M${edge + 2} ${level.toFixed(1)}L${edge + 12} ${place.toFixed(1)}` }),
        s('text', { class: `chart-name${line.own ? ' own' : line.best ? ' best' : ''}`, 'data-id': line.id, x: edge + 16, y: place + 4 }, label)]),
      rule, dots));
    scene = { x, y, left, edge, start, end, rule, dots, width, spansOf };
    if (at) mark(at);
  };
  const redraw = onWidth(paper, draw);

  const mark = (day, aloud = false) => {
    at = day;
    plate.hidden = !day;
    scene?.rule.setAttribute('visibility', day ? 'visible' : 'hidden');
    scene?.dots.replaceChildren();
    if (!day || !scene) return;
    const { x, y, rule, dots, width } = scene;
    const px = x(day);
    rule.setAttribute('transform', `translate(${px.toFixed(1)} 0)`);
    const prices = shown.lines.map((line) => ({ line, span: line.spans.find((span) => span.from <= day && (!span.to || day < span.to) && span.value !== null) })).filter((one) => one.span);
    prices.sort((a, b) => a.span.value - b.span.value);
    dots.replaceChildren(...prices.map(({ line, span }) => s('circle', { class: `chart-dot${line.own ? ' own' : ''}`, cx: px, cy: y(span.value), r: 3.5 })));
    plate.replaceChildren(h('b', null, longDate(day)), prices.length
      ? h('dl', null, prices.map(({ line, span }) => h('div', { class: line.own ? 'own' : null }, h('dt', null, line.label), h('dd', null, shown.write(span.value), h('span', null, hoursOf(span))))))
      : h('span', null, 'Not for sale'));
    if (aloud) said.textContent = `${longDate(day)}: ${prices.map(({ line, span }) => `${line.label} ${shown.write(span.value)}${hoursOf(span)}`).join('; ') || 'not for sale'}`;
    const isRight = px + 16 + plate.offsetWidth < width;
    plate.style.left = `${isRight ? px + 14 : Math.max(0, px - 14 - plate.offsetWidth)}px`;
  };
  paper.addEventListener('pointermove', (event) => {
    if (!scene) return;
    const px = event.clientX - paper.getBoundingClientRect().left;
    const share = Math.max(0, Math.min(1, (px - scene.left) / (scene.edge - scene.left)));
    mark(addDays('1970-01-01', Math.round(scene.start + share * (scene.end - scene.start))));
  });
  paper.addEventListener('pointerleave', () => mark(null));
  paper.addEventListener('blur', () => mark(null));
  paper.addEventListener('keydown', (event) => {
    if (!scene) return;
    const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key] * (event.shiftKey ? 30 : 1);
    if (event.key === 'Escape' && at) return mark(null);
    const day = { Home: scene.start, End: scene.end }[event.key] ?? (at ? dayNumber(at) : scene.end) + (at || step < 0 ? step : 0);
    if (Number.isNaN(day)) return;
    event.preventDefault();
    mark(addDays('1970-01-01', Math.max(scene.start, Math.min(scene.end, day))), true);
  });

  return {
    element,
    show(next) { shown = next; at = null; plate.hidden = true; redraw(); },
    /** Brings one line forward while it is pointed at somewhere else. */
    point(id) {
      element.classList.toggle('has-pointed', Boolean(id));
      for (const one of paper.querySelectorAll('[data-id]')) one.classList.toggle('pointed', one.dataset.id === id);
    },
  };
}
