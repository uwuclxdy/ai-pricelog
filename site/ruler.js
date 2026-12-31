// The one ruler: position means price. The field, a row of a table and a model's page all place a price through `placer`.
import { h, s } from './dom.js';

/** x for a price inside `width`. Free models stand in a slot of their own before the scale begins. */
export function placer(scale, width, { slot = 0, pad = 0 } = {}) {
  const [from, to] = [slot + pad, width - pad];
  const x = (value) => (value > 0 ? from + scale.at(value) * (to - from) : slot / 2);
  return Object.assign(x, { from, to, slot, value: (at) => scale.value(Math.max(0, Math.min(1, (at - from) / (to - from)))) });
}

/** The line with its ticks at 1, 2 and 5 and the labels of the decades, drawn at height `y`. */
export function axis(scale, x, y, { labels = true, free = false } = {}) {
  const room = (x.to - x.from) / scale.ticks.length;
  const majors = scale.ticks.filter((tick) => tick.major);
  const labelled = majors.length > 1 ? majors : scale.ticks;
  return s('g', { class: 'axis' },
    s('path', { class: 'axis-line', d: `M${x.from} ${y}H${x.to}` }),
    scale.ticks.map((tick) => s('path', { class: tick.major ? 'axis-tick major' : 'axis-tick', d: `M${x(tick.value).toFixed(1)} ${y}v${tick.major ? 7 : 4}` })),
    labels && (room > 14 ? labelled : labelled.filter((_, turn) => turn % 2 === 0)).map((tick) => {
      const isLast = x(tick.value) > x.to - 12;
      return s('text', { x: (x(tick.value) + (isLast ? 6 : 0)).toFixed(1), y: y + 21, 'text-anchor': isLast ? 'end' : 'middle' }, tick.label);
    }),
    free && [s('path', { class: 'axis-line', d: `M4 ${y}H${x.slot - 8}` }), s('text', { x: (x.slot - 4) / 2, y: y + 21, 'text-anchor': 'middle' }, 'Free')]);
}

/**
 * A table row's ruler: a line from the cheapest to the dearest seller, a tick for each, the maker's in the accent.
 * The decades run through every row as one faint line, `height` being the row's.
 */
export function rowRuler(scale, priced, width, height = 34) {
  const x = placer(scale, width, ROW);
  const middle = height / 2;
  const at = priced.map((one) => ({ x: x(one.value).toFixed(1), isMaker: one.isMaker }));
  const marks = (own) => at.filter((one) => one.isMaker === own).map((one) => (own ? `M${one.x} ${middle - 7}v14` : `M${one.x} ${middle - 5}v10`)).join('');
  return s('svg', { class: 'row-ruler', width, height, viewBox: `0 0 ${width} ${height}`, 'aria-hidden': 'true' },
    s('path', { class: 'guide', d: scale.ticks.filter((tick) => tick.major).map((tick) => `M${x(tick.value).toFixed(1)} 0v${height}`).join('') }),
    at.length > 1 && s('path', { class: 'spread', d: `M${at[0].x} ${middle}H${at.at(-1).x}` }),
    s('path', { class: 'mark', d: marks(false) }),
    s('path', { class: 'mark own', d: marks(true) }));
}
export const ROW = { slot: 12, pad: 3 };

/* ---------- labels that never overlap ---------- */

const GAP = 12;

/** Rows for labels that hang on their poles like flags, or null when two of them would need to stand above each other. */
function stack(marks, ways) {
  const spans = marks.map((mark, i) => (ways[i] > 0 ? [mark.x, mark.x + mark.width + GAP] : [mark.x - mark.width - GAP, mark.x]));
  // A label covers the poles inside its span, so it stands above every flag that hangs on one of them.
  const under = marks.map((_, i) => marks.flatMap((other, j) => {
    if (i === j || other.x < spans[i][0] || other.x > spans[i][1]) return [];
    if (other.x === marks[i].x) return ways[i] === ways[j] && (ways[i] > 0 ? j > i : j < i) ? [j] : [];
    return [j];
  }));
  const rows = [];
  const placing = new Set();
  const place = (i) => {
    if (rows[i] !== undefined) return true;
    if (placing.has(i)) return false;
    placing.add(i);
    if (!under[i].every(place)) return false;
    let row = Math.max(-1, ...under[i].map((j) => rows[j])) + 1;
    const meets = (j) => rows[j] === row && spans[j][0] < spans[i][1] && spans[i][0] < spans[j][1];
    while (marks.some((_, j) => j !== i && meets(j))) row += 1;
    rows[i] = row;
    return true;
  };
  return marks.every((_, i) => place(i)) ? rows : null;
}

/** Hangs every label left or right of its pole so that the whole stays as low as it can. `marks` come sorted by `x`. */
export function hang(marks, width) {
  let best = null;
  for (let split = 0; split <= marks.length; split += 1) {
    const ways = marks.map((mark, i) => {
      const wanted = i < split ? -1 : 1;
      const fits = wanted > 0 ? mark.x + mark.width <= width : mark.x - mark.width >= 0;
      const other = wanted > 0 ? mark.x - mark.width >= 0 : mark.x + mark.width <= width;
      return fits || !other ? wanted : -wanted;
    });
    const rows = stack(marks, ways);
    if (!rows) continue;
    const height = Math.max(...rows);
    const sum = rows.reduce((a, b) => a + b, 0);
    if (!best || height < best.height || (height === best.height && sum < best.sum)) best = { rows, ways, height, sum };
  }
  // On a screen too narrow for that, one label a row: a pole may then pass behind a label, never a label behind another.
  return best ?? { rows: marks.map((_, i) => marks.length - 1 - i), ways: marks.map((mark) => (mark.x + mark.width <= width ? 1 : -1)), height: marks.length - 1 };
}

const pen = document.createElement('canvas').getContext('2d');
export function textWidth(text, font) {
  pen.font = font;
  return pen.measureText(text).width;
}

/** Calls `draw(width)` whenever the element gets another width; the returned function draws at once with the one it has. */
export function onWidth(element, draw) {
  let width = 0;
  const run = (now) => { if (now > 0 && now !== width) { width = now; draw(now); } };
  new ResizeObserver(([entry]) => run(Math.floor(entry.contentRect.width))).observe(element);
  document.fonts.ready.then(() => { if (width) draw(width); });
  return () => { width ||= Math.floor(element.getBoundingClientRect().width); if (width) draw(width); };
}

/** What the two colours of every ruler mean. */
export const legend = () => h('span', { class: 'legend' }, h('i', { class: 'own' }), 'the maker’s own price', h('i'), 'another seller’s');

const ROW_HEIGHT = 21;

/**
 * The large ruler: one labelled tick per mark. `show({scale, marks, title})` draws it, a mark being
 * `{label, text, value, own, id, tip}`: `text` is the price in words, `own` paints it in the accent, a label too
 * wide for a side of the ruler ends in an ellipsis and `tip` says it whole.
 */
export function bigRuler({ onPoint } = {}) {
  let shown = null;
  const box = h('div', { class: 'big-ruler' });
  const draw = (width) => {
    if (!shown) return;
    const { scale, title } = shown;
    const slot = shown.marks.some((mark) => mark.value === 0) ? 46 : 0;
    const x = placer(scale, width, { slot, pad: 6 });
    const marks = shown.marks.map((mark) => {
      // A flag hangs on the side with room, so half the ruler is the most a label may take.
      const room = Math.max(0, width / 2 - 24 - textWidth(mark.text, '500 12px "JetBrains Mono"'));
      let label = mark.label;
      if (textWidth(label, '500 13px Onest') > room) {
        let cut = label;
        while (cut.length > 1 && textWidth(`${cut}…`, '500 13px Onest') > room) cut = cut.slice(0, -1).trimEnd();
        label = `${cut}…`;
      }
      return { ...mark, label, x: Math.round(x(mark.value) * 10) / 10, width: 14 + textWidth(label, '500 13px Onest') + textWidth(mark.text, '500 12px "JetBrains Mono"') };
    }).sort((a, b) => a.x - b.x);
    const { rows, ways, height } = hang(marks, width);
    const base = (height + 1) * ROW_HEIGHT + 14;
    box.replaceChildren(s('svg', { width, height: base + 28, viewBox: `0 0 ${width} ${base + 28}`, role: 'img', 'aria-label': title },
      axis(scale, x, base, { free: slot > 0 }),
      marks.length > 1 && s('path', { class: 'spread', d: `M${marks[0].x} ${base}H${marks.at(-1).x}` }),
      // Of several at one price the maker's is drawn last, or its tick would lie under the others'.
      marks.map((mark, i) => [mark, i]).sort(([a], [b]) => Boolean(a.own) - Boolean(b.own)).map(([mark, i]) => {
        const top = base - 14 - (rows[i] + 1) * ROW_HEIGHT + 3;
        const text = s('text', { x: mark.x + ways[i] * 7, y: top + 13, 'text-anchor': ways[i] > 0 ? 'start' : 'end' },
          s('tspan', { class: 'who' }, mark.label), s('tspan', { class: 'much', dx: 7 }, mark.text));
        return s('g', { class: mark.own ? 'flag own' : 'flag', 'data-id': mark.id },
          mark.tip && s('title', null, mark.tip), s('path', { class: 'pole', d: `M${mark.x} ${top}V${base}` }), s('path', { class: 'mark', d: `M${mark.x} ${base - 9}v18` }), text);
      })));
  };
  const redraw = onWidth(box, draw);
  if (onPoint) {
    box.addEventListener('pointerover', (event) => onPoint(event.target.closest('.flag')?.dataset.id ?? null));
    box.addEventListener('pointerleave', () => onPoint(null));
  }
  return {
    element: box,
    show(next) { shown = next; redraw(); },
    /** Brings one mark forward while its row or its line is pointed at. */
    point(id) { for (const flag of box.querySelectorAll('.flag')) flag.classList.toggle('pointed', flag.dataset.id === id); },
  };
}
