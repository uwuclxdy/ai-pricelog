// The field: every model of a kind as a dot on the ruler. Pointing names one, a press opens it, a drag picks a price range.
import { h, s } from './dom.js';
import { dollars } from './format.js';
import { axis, legend, onWidth, placer } from './ruler.js';

const PLOT = 122;
const HEIGHT = PLOT + 30;
const SLOT = 54;
const STEP = 1 / 80;

/** A number for an id, scattered but the same at every visit. */
const turnOf = (id) => [...id].reduce((sum, letter) => (Math.imul(sum, 31) + letter.charCodeAt(0)) >>> 0, 7) % 9973;

/** Lets each dot down at its price until it rests on the line or on another dot. Returns heights, the line being 0. */
function settleDots(items, x, radius) {
  const size = radius * 2 + 0.6;
  const heights = new Map();
  const placed = [];
  const perRow = Math.max(1, Math.floor((SLOT - 12) / size));
  let free = 0;
  for (const item of items) {
    if (!(item.value > 0)) {
      heights.set(item.id, [6 + radius + (free % perRow) * size, radius + 1 + Math.floor(free / perRow) * size]);
      free += 1;
      continue;
    }
    const at = x(item.value);
    const near = [];
    for (const dot of placed) if (Math.abs(dot[0] - at) < size) near.push(dot);
    const rests = [radius + 1, ...near.map((dot) => dot[1] + Math.sqrt(size * size - (dot[0] - at) ** 2))].sort((a, b) => a - b);
    const y = rests.find((rest) => near.every((dot) => (dot[0] - at) ** 2 + (dot[1] - rest) ** 2 >= size * size - 0.01));
    placed.push([at, y]);
    heights.set(item.id, [at, y]);
  }
  return heights;
}

/**
 * `show({items, scale, title, from, to})` draws it. An item is `{id, value, own, on, name, maker, note}`: `own` paints it in
 * the accent, `on: false` leaves it faint. `onRange(from, to, moving)` hears a picked range, 0 being an open end.
 */
export function field({ onOpen, onRange, onPoint, href }) {
  const dots = new Map();
  let shown = null;
  let x = null;
  let places = new Map();
  let radius = { of: null, value: 4 };
  const ground = s('g');
  const cloud = s('g', { class: 'dots' });
  const band = s('rect', { class: 'band', y: 0, height: PLOT });
  const handle = (label, end) => s('g', { class: 'handle', role: 'slider', tabindex: 0, 'aria-label': label, 'data-end': end },
    s('path', { d: `M0 6V${PLOT}` }), s('rect', { x: -4, y: PLOT / 2 - 11, width: 8, height: 22, rx: 4 }), s('rect', { class: 'reach', x: -12, y: 0, width: 24, height: PLOT }));
  const handles = [handle('Cheapest price shown', 'from'), handle('Dearest price shown', 'to')];
  const svg = s('svg', { height: HEIGHT, role: 'group', 'aria-label': 'Prices of these models on one scale' }, ground, band, cloud, handles);
  const plate = h('a', { class: 'plate', hidden: true, tabindex: -1 });
  const title = h('span', { class: 'axis-name' });
  const range = h('span', { class: 'range-words' });
  const clear = h('button', { class: 'btn btn-quiet', type: 'button', onclick: () => { onRange(0, 0); handles[0].focus({ focusVisible: false }); } }, 'Clear');
  const box = h('div', { class: 'field-box' }, svg, plate);
  const element = h('section', { class: 'price-field', 'aria-label': 'Prices' }, h('div', { class: 'field-head' }, title, h('span', { class: 'picked' }, range, clear), legend()), box);

  const ends = () => [shown.from ? x(shown.from) : x.from, shown.to ? x(shown.to) : x.to];

  const draw = (width) => {
    if (!shown?.scale) return;
    const { items, scale } = shown;
    x = placer(scale, width, { slot: SLOT, pad: 8 });
    svg.setAttribute('width', width);
    svg.setAttribute('viewBox', `0 0 ${width} ${HEIGHT}`);
    ground.replaceChildren(axis(scale, x, PLOT, { free: true }));
    // Let down from left to right, dots of nearly one price would lean like a pile of coins; in this sequence they heap.
    const sorted = [...items].sort((a, b) => b.on - a.on || turnOf(a.id) - turnOf(b.id));
    const of = `${items.length} ${width} ${items[0]?.id}`;
    if (radius.of !== of) {
      for (radius = { of, value: 5 }; radius.value > 1.6; radius.value -= 0.35) {
        if (Math.max(...[...settleDots(sorted, x, radius.value).values()].map(([, y]) => y)) <= PLOT - 8) break;
      }
    }
    places = settleDots(sorted, x, radius.value);
    const wanted = new Set(items.map((item) => item.id));
    for (const [id, dot] of dots) if (!wanted.has(id)) { dot.remove(); dots.delete(id); }
    for (const item of items) {
      const [at, y] = places.get(item.id);
      let dot = dots.get(item.id);
      if (!dot) {
        dot = s('circle', { 'data-id': item.id });
        dots.set(item.id, dot);
        cloud.append(dot);
      }
      dot.setAttribute('r', radius.value);
      dot.setAttribute('class', `${item.own ? 'own' : ''}${item.on ? '' : ' off'}`);
      dot.style.transform = `translate(${at.toFixed(1)}px, ${(PLOT - y).toFixed(1)}px)`;
    }
    const [left, right] = ends();
    const isPicked = Boolean(shown.from || shown.to);
    element.classList.toggle('has-range', isPicked);
    band.setAttribute('x', left);
    band.setAttribute('width', Math.max(0, right - left));
    for (const [turn, one] of handles.entries()) {
      const value = turn ? shown.to : shown.from;
      one.style.transform = `translate(${(turn ? right : left).toFixed(1)}px, 0)`;
      one.setAttribute('aria-valuemin', 0);
      one.setAttribute('aria-valuemax', 100);
      one.setAttribute('aria-valuenow', Math.round(((turn ? right : left) - x.from) / (x.to - x.from) * 100));
      one.setAttribute('aria-valuetext', value ? dollars(value) : 'no limit');
    }
    range.textContent = shown.from && shown.to ? `${dollars(shown.from)} to ${dollars(shown.to)}` : shown.from ? `${dollars(shown.from)} and more` : `up to ${dollars(shown.to)}`;
  };
  const redraw = onWidth(box, draw);

  /* ---------- pointing ---------- */

  let pointed = null;
  const point = (id, { plated = true } = {}) => {
    dots.get(pointed)?.classList.remove('pointed');
    pointed = id;
    const dot = dots.get(id);
    dot?.classList.add('pointed');
    const item = plated && dot && shown.items.find((one) => one.id === id);
    plate.hidden = !item;
    if (!item) return;
    const [at, y] = places.get(id);
    plate.href = href(id);
    plate.replaceChildren(h('b', null, item.name), h('span', null, item.maker), h('span', { class: 'plate-price' }, h('strong', null, item.price), item.note));
    plate.style.left = `${Math.max(plate.offsetWidth / 2, Math.min(svg.clientWidth - plate.offsetWidth / 2, at))}px`;
    plate.style.top = `${PLOT - y - radius.value - 8}px`;
  };
  const nearest = (event, reach) => {
    const at = svg.getBoundingClientRect();
    const [px, py] = [event.clientX - at.left, PLOT - (event.clientY - at.top)];
    let best = null;
    for (const [id, [dx, dy]] of places) {
      const far = Math.hypot(dx - px, dy - py);
      if (far < reach && (!best || far < best.far)) best = { id, far };
    }
    return best?.id ?? null;
  };

  let drag = null;
  const setEnd = (end, px, moving) => {
    const at = Math.max(x.from, Math.min(x.to, px));
    if (end === 'from') {
      const hi = shown.to ? x(shown.to) : x.to;
      const spot = Math.min(at, hi);
      const value = shown.to && spot >= hi ? shown.to : spot <= x.from + 0.5 ? 0 : Number(x.value(spot).toPrecision(3));
      onRange(value, shown.to, moving);
    } else {
      const lo = shown.from ? x(shown.from) : x.from;
      const spot = Math.max(at, lo);
      const value = shown.from && spot <= lo ? shown.from : spot >= x.to - 0.5 ? 0 : Number(x.value(spot).toPrecision(3));
      onRange(shown.from, value, moving);
    }
  };
  svg.addEventListener('pointerdown', (event) => {
    if (event.button || !x) return;
    const px = event.clientX - svg.getBoundingClientRect().left;
    drag = { px, end: event.target.closest('.handle')?.dataset.end, moved: false, id: nearest(event, event.pointerType === 'touch' ? 26 : 12) };
    svg.setPointerCapture(event.pointerId);
  });
  svg.addEventListener('pointermove', (event) => {
    if (!x) return;
    const px = event.clientX - svg.getBoundingClientRect().left;
    if (!drag) {
      const id = event.target.closest('.handle:not(.has-none)') && shown.from + shown.to > 0 ? null : nearest(event, 12);
      svg.classList.toggle('on-dot', id !== null);
      if (id !== pointed) { point(id); onPoint?.(id); }
      return;
    }
    if (!drag.moved && Math.abs(px - drag.px) < 5) return;
    drag.moved = true;
    point(null);
    if (drag.end) return setEnd(drag.end, px, true);
    const [low, high] = [Math.min(px, drag.px), Math.max(px, drag.px)];
    onRange(low <= x.from ? 0 : Number(x.value(low).toPrecision(3)), high >= x.to ? 0 : Number(x.value(high).toPrecision(3)), true);
  });
  const lift = (event) => {
    const was = drag;
    drag = null;
    if (!was || event.type === 'pointercancel') return;
    if (was.moved) return onRange(shown.from, shown.to);
    // A finger covers the dot it means, so it gets the name first and opens the model from there.
    if (event.pointerType === 'touch') return point(was.id);
    if (was.id) onOpen(was.id);
  };
  for (const type of ['pointerup', 'pointercancel']) svg.addEventListener(type, lift);
  svg.addEventListener('pointerleave', (event) => { if (event.pointerType !== 'touch') { point(null); onPoint?.(null); } });
  svg.addEventListener('keydown', (event) => {
    const end = event.target.closest?.('.handle')?.dataset.end;
    const way = { ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1, PageDown: -10, PageUp: 10, Home: -1000, End: 1000 }[event.key];
    if (!end || !way) return;
    event.preventDefault();
    const [left, right] = ends();
    setEnd(end, (end === 'from' ? left : right) + way * STEP * (x.to - x.from));
  });

  return {
    element,
    point,
    show(next) {
      shown = next;
      title.textContent = next.title;
      element.hidden = !next.scale || !next.items.length;
      point(null);
      redraw();
    },
  };
}
