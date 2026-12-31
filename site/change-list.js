// Changes as rows: what moved, from what to what, and the way it went on the ruler.
import { makerName, perWords, sellerName, unit } from './book.js';
import { h, icon, s } from './dom.js';
import { digits, NONE, noPriceWords, termWords, whenWords } from './format.js';
import { moveWords } from './models-table.js';
import { lasting, quote } from './price.js';
import { placer, ROW } from './ruler.js';
import { modelAddress } from './state.js';

const dollar = (value) => (value === undefined ? NONE : value === 0 ? 'free' : `$${digits(value)}`);

/** An arrow from the old price to the new one, both at the number every ruler places them by. */
export function moveRuler(scale, row, ask, width) {
  const before = new Date(Date.parse(row.date) - 86400000).toISOString().slice(0, 10);
  const [was, now] = [before, row.date].map((date) => quote(row.offer, { ...lasting(ask), date, speed: row.offer.terms?.offer ?? 'standard' })?.value ?? null);
  if (!scale || was === null || now === null || was === now) return null;
  const x = placer(scale, width, ROW);
  const [a, b] = [x(was), x(now)];
  const tip = b < a ? 4 : -4;
  // A way shorter than its own head is the head alone, or nobody could tell which way it points.
  const isLong = Math.abs(a - b) > 7;
  return s('svg', { class: `move-ruler ${now < was ? 'is-down' : 'is-up'}`, width, height: 20, viewBox: `0 0 ${width} 20`, 'aria-hidden': 'true' },
    s('path', { class: 'spread', d: `M${x.from} 10H${x.to}` }),
    isLong && s('path', { class: 'was', d: `M${a.toFixed(1)} 6v8` }),
    s('path', { class: isLong ? 'way' : 'way head', d: isLong ? `M${a.toFixed(1)} 10H${b.toFixed(1)}m${tip} -4l${-tip} 4l${tip} 4` : `M${b.toFixed(1)} 10l${tip * 1.25} -4v8z` }));
}

const timed = (whens) => whens.some((when) => [when].flat().some((one) => one?.window || one?.days));

function conditionWords(row) {
  const added = (row.added ?? []).filter(Boolean);
  const lost = (row.lost ?? []).filter(Boolean);
  const said = [];
  if (added.some((when) => timed([when]))) said.push('peak hours added');
  for (const when of added.filter((one) => !timed([one]))) said.push(`${whenWords(when)}: own price added`);
  if (lost.some((when) => timed([when]))) said.push('peak hours removed');
  for (const when of lost.filter((one) => !timed([one]))) said.push(`${whenWords(when)}: own price dropped`);
  for (const one of row.noPrice ?? []) said.push(`${one.when ? `${whenWords(one.when)}: ` : ''}price now ${one.now ? noPriceWords(one.now) : 'stated'}`);
  for (const one of row.list ?? []) said.push(`${one.when ? `${whenWords(one.when)}: ` : ''}list price changed`);
  if (row.stated) said.push(row.stated.now ? `Price now ${noPriceWords(row.stated.now) === NONE ? 'not stated' : noPriceWords(row.stated.now)}` : 'Price stated');
  return said;
}

const moveLine = (move, quiet) => [
  h('span', { class: 'what' }, move.when ? `${unit(move.unit).label}, ${whenWords(move.when)}` : unit(move.unit).label, quiet && h('span', { class: 'quiet also' }, ' · ', quiet)),
  h('span', { class: 'from-to' }, h('span', { class: 'was' }, dollar(move.was)), icon('arrow-right'), h('b', null, dollar(move.now))),
  h('span', { class: 'by' }, move.ratio === undefined ? (move.was === undefined ? 'added' : 'no longer stated') : moveWords(move.ratio)),
];

function plainWords(row) {
  // "$0.13 per image" says what "images $0.13" leaves open; a price per 1M tokens or per 1,000 needs its name.
  const say = ([name, value]) => (value && !unit(name).tokens && /[a-z]/.test(unit(name).per) ? `${dollar(value)} ${perWords(name)}` : `${unit(name).label.toLowerCase()} ${dollar(value)}`);
  const sold = Object.entries(row.prices ?? {}).slice(0, 3).map(say).join(', ');
  const simple = { new: 'New', seller: 'Now for sale', back: 'Back for sale', gone: 'No longer for sale' }[row.type];
  if (simple) return row.type === 'gone' ? [simple, ''] : [`${simple}:`, sold || 'no price yet'];
  const said = conditionWords(row);
  return [said[0] ?? '', said.slice(1).join('; ')];
}

/**
 * One change of `changesOf` as a list item. `withModel` and `withSeller` name them, `scale` and `ask` draw the way it went.
 * Further prices that moved on the same day are folded behind "and 2 more prices".
 */
export function changeRow(row, { withModel = true, withSeller = true, scale = null, ask = null, width = 150 } = {}) {
  const [first, ...others] = row.moves.filter(() => ['cheaper', 'dearer', 'terms'].includes(row.type));
  const quiet = first && conditionWords(row).join('; ');
  const [head, tail] = first ? [] : plainWords(row);
  const terms = row.offer.terms && termWords(row.offer.terms);
  const who = h('span', { class: 'who' }, withModel && h('a', { href: modelAddress(row.model.id), 'data-tip': [row.model.name, makerName(row.model.maker)].filter(Boolean).join(' · ') }, row.model.name),
    withSeller && h('span', { class: withModel ? 'at' : 'lead-word', 'data-tip': sellerName(row.seller) }, sellerName(row.seller)), terms && h('span', { class: 'at', 'data-tip': terms }, terms));
  const more = others.length > 0 && h('ul', { class: 'more-moves', hidden: true }, others.map((move) => h('li', null, moveLine(move))));
  const opener = more && h('button', {
    class: 'more-button', type: 'button', 'aria-expanded': 'false',
    onclick: () => { more.hidden = !more.hidden; opener.setAttribute('aria-expanded', !more.hidden); },
  }, `and ${others.length} more ${others.length === 1 ? 'price' : 'prices'}`);
  const item = h('li', { class: `change is-${row.type}` }, who,
    first ? moveLine(first, quiet) : h('span', { class: 'what alone' }, h('b', null, head), tail && ` ${tail}`),
    first && h('span', { class: 'way-cell' }, ask && moveRuler(scale, row, ask, width)), more);
  if (opener) item.querySelector('.what').append(' ', opener);
  return item;
}
