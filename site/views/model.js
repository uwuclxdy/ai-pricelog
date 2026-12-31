// One model: the answer in a sentence, the ruler, its sellers, its history.
import {
  askOf, data, evaluate, factOf, firstSeen, forWords, hasWorkload, isLive, kindName, lastDay, makerName, measureWords, models, perWords, scaleOf, sellerLines,
  sellerName, soldOn, today, unit, unitsOf,
} from '../book.js';
import { changeRow } from '../change-list.js';
import { changesOf } from '../changes.js';
import { priceChart } from '../chart.js';
import { away, h, icon } from '../dom.js';
import { addDays, capital, costDigits, digits, exactDollars, dollars, longDate, noPriceWords, shortDate, termWords, tokens, words } from '../format.js';
import { hoursGrid, schedules } from '../hours.js';
import { offersTable } from '../offers-table.js';
import { entryOn, lasting, quote, settle } from '../price.js';
import { bigRuler } from '../ruler.js';
import { dayNotice, settingsLine } from '../settings.js';
import { address, settings } from '../state.js';

const RANGES = [['All', 0], ['1 year', 365], ['90 days', 90]];
const FOLDED = 6;

/** A list that shows its first rows and opens the rest by a button. */
function folded(items, most, className, noun) {
  const box = h('ul', { class: className }, items.slice(0, most));
  if (items.length <= most) return [box];
  const button = h('button', { class: 'btn btn-quiet more', type: 'button', onclick: () => { const next = box.children.length; box.append(...items.slice(most)); button.remove(); box.children[next].querySelector('a, button')?.focus(); } },
    `Show ${items.length - most} more ${noun}`);
  return [box, button];
}

/** The text of a note, its first lines when it is long. */
function ruleText(text) {
  const long = text.length > 260;
  const words = h('p', { class: long ? 'rule-text cut-off' : 'rule-text' }, text);
  const button = long && h('button', { class: 'more-button', type: 'button', onclick: () => { words.classList.remove('cut-off'); button.remove(); } }, 'Read it all');
  return [words, button];
}

function copyButton(text) {
  const button = h('button', { class: 'btn btn-icon copy', type: 'button', 'aria-label': 'Copy the id', 'data-tip': 'Copy the id' }, icon('copy'));
  button.addEventListener('click', async () => {
    let done = true;
    try { await navigator.clipboard.writeText(text); } catch { done = false; getSelection().selectAllChildren(button.previousElementSibling); }
    button.replaceChildren(icon(done ? 'check' : 'copy'));
    button.classList.toggle('is-success', done);
    setTimeout(() => { button.replaceChildren(icon('copy')); button.classList.remove('is-success'); }, 1600);
  });
  return button;
}

const factWords = (value) => (typeof value === 'boolean' ? (value ? 'yes' : 'no') : typeof value === 'number' ? value.toLocaleString('en') : [value].flat().map(String).join(', '));
function factsLine(model) {
  const known = { context: 'context', output: 'output' };
  const others = new Map(model.offers.flatMap((offer) => Object.entries(offer.facts ?? {})).filter(([key]) => !(key in known)));
  const first = firstSeen(model);
  return h('ul', { class: 'facts' },
    model.maker && h('li', null, h('a', { href: address('/', { maker: model.maker, kind: model.kind === Object.keys(data.kinds ?? {})[0] ? '' : model.kind }) }, makerName(model.maker))), h('li', null, kindName(model.kind)),
    Object.entries(known).map(([key, name]) => { const size = factOf(model, key); return size && h('li', { 'data-tip': `${size.toLocaleString('en')} tokens` }, `${tokens(size)} ${name}`); }),
    first && h('li', null, `First seen ${longDate(first)}`),
    [...others].map(([key, value]) => h('li', null, `${words(key)}: ${factWords(value)}`)));
}

/** Offers with terms of their own that are for sale on the asked day, cheapest first. */
function ownTerms(model, ask) {
  return model.offers
    .filter((offer) => offer.terms?.offer && entryOn(offer, ask.date))
    .map((offer) => ({ offer, found: quote(offer, { ...ask, speed: offer.terms.offer }) }))
    .filter((one) => one.found)
    .sort((a, b) => settle(a.found.value) - settle(b.found.value));
}

/** Where it is cheapest and what its maker asks, in one or two sentences. */
function answer(model, ask) {
  const { sellers, priced } = evaluate(model, ask);
  const maker = sellers.find((one) => one.isMaker);
  const name = makerName(model.maker);
  const money = (one) => h('strong', null, `${one.price.exact ? '' : '≈'}${ask.workload ? dollars(one.value) : exactDollars(one.value)}`);
  const isPast = ask.date !== today();
  /** The prices of an offer that has no number to compare it by, each with its unit; null without any. */
  const named = (one) => {
    const own = Object.entries(one.price.prices).slice(0, 3);
    return own.length ? own.map(([key, value], turn) => [turn > 0 && ', ', h('strong', null, exactDollars(value)), ` ${unit(key).tokens ? unit(key).label.toLowerCase() : perWords(key)}`]) : null;
  };
  /** What follows a price that holds for a few hours only. */
  const usual = (one) => {
    const most = isPast || ask.hour !== 'now' ? null : quote(one.offer, lasting(ask));
    return typeof most?.value === 'number' && settle(most.value) !== settle(one.value) ? [' right now and ', money(most), ' in most hours'] : '';
  };
  if (!sellers.length) {
    if (ask.speed === 'standard') {
      const terms = ownTerms(model, ask);
      if (terms.length) {
        const [first] = terms;
        const [offerName, day, seller] = [termWords(first.offer.terms).toLowerCase(), longDate(ask.date), sellerName(first.offer.seller)];
        const only = terms.length === 1 ? `Only a ${offerName} offer is for sale on ${day}` : `Only ${offerName} offers are for sale on ${day}`;
        const price = first.found.value === null ? named(first.found) : money(first.found);
        if (!price) return [`${only}, at ${seller}. This index has no price for it yet.`];
        return [terms.length === 1 || first.found.value === null ? `${only}: ${seller} charges ` : `${only}; cheapest at ${seller}: `, price, '.'];
      }
    }
    if (ask.speed !== 'standard' && soldOn(model, ask.date)) return [`No seller has a ${words(ask.speed)} price for it.`];
    if (isLive(model)) return [`Nobody sold it on ${longDate(ask.date)}.`];
    if (isPast) return [`Nobody sold it on ${longDate(ask.date)}. It is gone since ${longDate(addDays(lastDay(model), 1))}.`];
    const last = evaluate(model, { ...ask, date: lastDay(model) }).priced[0];
    return [`Gone since ${longDate(addDays(lastDay(model), 1))}.`, last && [' The last price was ', money(last), ` ${forWords(ask)}, at ${sellerName(last.seller)}.`]];
  }
  if (!priced.length) {
    const reason = sellers.find((one) => one.price.no_price && one.price.no_price !== 'not_stated');
    if (reason) return [`${sellerName(reason.seller)} sells it, price ${noPriceWords(reason.price.no_price)}.`];
    const own = named(sellers[0]);
    if (own) return [`${sellerName(sellers[0].seller)} charges `, own, '.'];
    return [`${sellerName(sellers[0].seller)} sells it. This index has no price for it yet.`];
  }
  const [best, second] = priced;
  const isFree = best.value === 0;
  const cost = isFree ? h('strong', null, 'Free') : [money(best), usual(best), ` ${forWords(ask)}`];
  if (sellers.length === 1) {
    if (ask.speed !== 'standard') {
      const speed = words(ask.speed);
      if (isFree) return [cost, ` at ${sellerName(best.seller)}, the only seller with a ${speed} price.`];
      return best.isMaker ? [`Only ${sellerName(best.seller)}, who makes it, has a ${speed} price: `, cost, '.'] : [`Only ${sellerName(best.seller)} has a ${speed} price: `, cost, '.'];
    }
    if (isFree) return [cost, ` at ${sellerName(best.seller)}, the only seller.`];
    return best.isMaker ? [`Only ${sellerName(best.seller)}, who makes it, sells it: `, cost, '.'] : [`Only ${sellerName(best.seller)} sells it: `, cost, '.'];
  }
  const equal = priced.filter((one) => settle(one.value) === settle(best.value)).length - 1;
  const others = equal > 0 ? ` and ${equal === 1 ? `at ${sellerName(second.seller)}` : `${equal} others`}` : '';
  const where = best.isMaker ? `its maker, ${sellerName(best.seller)}${others && ','}` : sellerName(best.seller);
  const lead = isFree ? [cost, ` at ${sellerName(best.seller)}${others}.`] : [`Cheapest at ${where}${others}: `, cost, '.'];
  if (best.isMaker) {
    const next = priced[equal + 1];
    return [...lead, next && [` The next, ${sellerName(next.seller)}, charges `, money(next), '.']];
  }
  if (maker?.value > 0 && settle(maker.value) !== settle(best.value)) return [...lead, ` ${sellerName(maker.seller)}, who makes it, charges `, money(maker), usual(maker), '.'];
  return maker || !name || ask.speed !== 'standard' ? lead : [...lead, ` ${name}, who makes it, is not among its sellers here.`];
}

export function show(main, _side, id) {
  const model = models.get(id);
  if (!model) {
    main.replaceChildren(h('div', { class: 'empty lost', role: 'alert' }, icon('search'), h('b', null, `No model called ${id} here`), h('span', null, 'It may have another name, or this index never read it.'), h('a', { class: 'btn', href: address('/') }, 'Show all models')));
    return { title: 'No such model', update() {} };
  }
  const crumbs = h('ol', { class: 'crumbs', 'aria-label': 'Where this is' });
  const line = settingsLine();
  const said = h('p', { class: 'answer' });
  const notice = h('div', { class: 'notice-slot' });
  const table = offersTable({ onPoint: (seller) => { ruler.point(seller); chart.point(seller); } });
  const ruler = bigRuler({ onPoint: (seller) => { table.point(seller); ruler.point(seller); chart.point(seller); } });
  const axisName = h('p', { class: 'axis-name' });
  const rulerPart = h('section', { class: 'part', 'aria-label': 'Prices on the scale' }, axisName, ruler.element);
  const chart = priceChart();
  const quiet = h('p', { class: 'still' });
  let shownUnit = 'cost';
  let days = 0;
  const unitTabs = h('div', { class: 'tabs', role: 'tablist', 'aria-label': 'Which price' });
  unitTabs.addEventListener('pro:open', (event) => { shownUnit = event.target.dataset.unit; drawChart(); });
  const ranges = h('div', { class: 'ranges', role: 'group', 'aria-label': 'Time shown' }, RANGES.map(([name, count]) =>
    h('button', { class: 'btn btn-quiet', type: 'button', 'aria-pressed': String(count === days), onclick(event) { days = count; for (const one of ranges.children) one.setAttribute('aria-pressed', one === event.currentTarget); drawChart(); } }, name)));
  const chartHead = h('div', { class: 'chart-head' }, unitTabs, ranges);
  const chartPart = h('section', { class: 'part' }, h('h2', null, 'Price over time'), chartHead, chart.element, quiet);
  const hoursPart = h('section', { class: 'part', hidden: true });
  const happened = h('section', { class: 'part' });
  const rules = h('section', { class: 'part' });

  main.replaceChildren(h('article', { class: 'model-page' },
    crumbs,
    h('header', { class: 'model-head' }, h('h1', { tabindex: -1 }, model.name), h('a', { class: 'btn', href: address(`/compare/${encodeURIComponent(id)}`) }, h('span', null, 'Compare', h('span', { class: 'wide' }, ' with others')))),
    factsLine(model),
    h('p', { class: 'ids' }, h('code', null, model.id), copyButton(model.id),
      model.aliases?.map((alias) => h('span', { class: 'alias' }, 'also ', h('code', null, alias.id), alias.from && ` ${alias.to ? 'from' : 'since'} ${longDate(alias.from)}`, alias.to && ` to ${longDate(alias.to)}`))),
    notice, said, line.element, rulerPart, h('section', { class: 'part sellers-part' }, h('h2', null, 'Sellers'), table.element), chartPart, hoursPart, happened, rules));

  // Without a price on any day there is nothing to set and nothing to draw.
  line.element.hidden = chartPart.hidden = !model.offers.some((offer) => offer.history?.some((entry) => Object.keys(entry.prices ?? {}).length));

  let ask = null;
  let scale = null;

  const drawChart = () => {
    const isCost = shownUnit === 'cost';
    const lines = sellerLines(model, ask, isCost ? (found) => found.value : (found) => found.price.prices[shownUnit]);
    const starts = lines.flatMap((one) => one.spans.map((span) => span.from)).sort();
    const end = today();
    const moved = lines.some((one) => one.spans.length > 1 || (one.spans[0].to && one.spans[0].to <= end));
    chart.element.hidden = !moved;
    quiet.hidden = moved;
    ranges.hidden = !moved;
    if (!lines.length) quiet.textContent = 'There is no price to draw yet.';
    else if (!moved) quiet.textContent = `${lines.length > 1 ? 'No seller has changed this price' : 'The price has not changed'} since ${longDate(starts.at(-1))}.`;
    if (!moved) return;
    const open = lines.filter((one) => !one.spans.at(-1).to);
    const least = Math.min(...open.map((one) => settle(one.spans.at(-1).value)));
    const from = days && addDays(end, -days) > starts[0] ? addDays(end, -days) : starts[0];
    chart.show({
      lines: lines.map((one) => ({ ...one, best: open.includes(one) && settle(one.spans.at(-1).value) === least })),
      from, to: end, title: isCost ? measureWords(ask) : `${unit(shownUnit).label} price`, write: (value) => (value === 0 ? '$0' : `$${isCost ? costDigits(value) : digits(value)}`),
    });
  };

  const update = () => {
    ask = askOf(settings, model.kind);
    scale = scaleOf(model.kind, ask);
    crumbs.replaceChildren(...[h('li', null, h('a', { href: address('/') }, 'Models')),
      model.maker && h('li', null, h('a', { href: address('/', { maker: model.maker, kind: model.kind === Object.keys(data.kinds ?? {})[0] ? '' : model.kind }) }, makerName(model.maker))),
      h('li', { 'aria-current': 'page' }, model.name)].filter(Boolean));
    line.sync(model.kind);
    notice.replaceChildren(...[dayNotice(longDate)].filter(Boolean));
    said.replaceChildren(...answer(model, ask).flat(3).filter(Boolean));

    const { priced } = evaluate(model, ask);
    rulerPart.hidden = !scale || !priced.length;
    axisName.textContent = ask.main || ask.workload ? measureWords(ask) : '';
    if (!rulerPart.hidden) {
      ruler.show({
        scale, title: `${measureWords(ask)}: ${priced.map((one) => `${sellerName(one.seller)} ${dollars(one.value)}`).join(', ')}`,
        marks: priced.map((one) => ({ id: one.seller, label: sellerName(one.seller), own: one.isMaker, value: one.value, text: `${one.price.exact ? '' : '≈'}${ask.workload ? dollars(one.value) : exactDollars(one.value)}` })),
      });
    }
    table.show(model, ask);

    const here = new Set(model.offers.flatMap((offer) => (offer.history ?? []).flatMap((entry) => [entry, ...(entry.conditions ?? [])].flatMap((one) => Object.keys(one.prices ?? {})))));
    const units = unitsOf(model.kind).filter((name) => here.has(name)).concat([...here].filter((name) => !unitsOf(model.kind).includes(name)));
    const choices = [...(hasWorkload(model.kind) ? [['cost', 'Cost']] : []), ...units.map((name) => [name, unit(name).label])];
    if (!choices.some(([key]) => key === shownUnit)) shownUnit = choices[0]?.[0] ?? 'cost';
    unitTabs.hidden = choices.length < 2;
    if (unitTabs.children.length !== choices.length) {
      unitTabs.replaceChildren(...choices.map(([key, name]) => h('button', { class: 'tab', role: 'tab', type: 'button', 'data-unit': key, 'aria-selected': String(key === shownUnit), tabindex: key === shownUnit ? 0 : -1 }, name)));
    }
    drawChart();
    drawHours();
    drawPast();
  };

  const drawHours = () => {
    const found = schedules(model, ask);
    hoursPart.hidden = !found.length;
    if (found.length) hoursPart.replaceChildren(h('h2', null, 'Cheap hours'), h('div', { class: 'hours-list' }, found.map(hoursGrid)));
  };

  const drawPast = () => {
    const rows = changesOf(data, { model: id, often: true, until: today() });
    let day = '';
    const items = rows.map((row) => {
      const item = changeRow(row, { withModel: false, scale, ask });
      item.prepend(h('time', { datetime: row.date }, row.date === day ? '' : shortDate(row.date)));
      day = row.date;
      return item;
    });
    happened.hidden = !items.length;
    happened.replaceChildren(h('h2', null, 'What happened'), ...folded(items, FOLDED, 'changes', 'changes'));

    const sellers = new Set(model.offers.filter((offer) => !offer.gone).map((offer) => offer.seller));
    const named = (data.rules ?? []).filter((rule) => rule.models?.includes(id));
    const general = (data.rules ?? []).filter((rule) => !rule.models?.length && sellers.has(rule.seller));
    rules.hidden = !named.length && !general.length;
    rules.replaceChildren(h('h2', null, 'Billing notes'), ...folded([...named, ...general].map((rule) => h('li', null,
      h('p', { class: 'rule-head' }, h('b', null, sellerName(rule.seller)), h('span', null, `effective ${longDate(rule.effective)}`), (rule.links ?? []).filter((url) => url.startsWith('https://')).map((url, turn, all) => away(url, all.length > 1 ? `Source ${turn + 1}` : 'Source', icon('external-link')))),
      ruleText(capital(String(rule.text)).replace(/([^.])$/, '$1.')))), 3, 'rules', 'notes'));
  };

  return { title: model.name, update, tick: drawHours };
}
