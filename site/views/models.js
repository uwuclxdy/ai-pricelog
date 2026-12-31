// All models: the field, the filters and the table.
import { askOf, data, factOf, firstSeen, isLive, kindName, makerName, measureWords, offers, scaleOf, sellerName, soldOn, today } from '../book.js';
import { changesOf } from '../changes.js';
import { h, icon } from '../dom.js';
import { addDays, dollars, exactDollars, longDate, plural, tokens } from '../format.js';
import { field } from '../field.js';
import { modelsTable, newestFirst, rowOf } from '../models-table.js';
import { entryOn } from '../price.js';
import { dayNotice, settingsSide } from '../settings.js';
import { address, modelAddress, reset, set, settings } from '../state.js';

const picked = new Set();
let pickedKind = '';

const kindCounts = () => {
  const count = new Map(Object.keys(data.kinds ?? {}).map((kind) => [kind, 0]));
  for (const model of data.models) if (isLive(model)) count.set(model.kind, (count.get(model.kind) ?? 0) + 1);
  return [...count].filter(([, models]) => models).sort((a, b) => b[1] - a[1]);
};
const tally = (rows, keysOf, name) => {
  const count = new Map();
  for (const row of rows) for (const key of keysOf(row)) count.set(key, (count.get(key) ?? 0) + 1);
  return [...count].sort((a, b) => name(a[0]).localeCompare(name(b[0])));
};
const haystack = new Map();
const textOf = (model) => {
  if (!haystack.has(model.id)) {
    haystack.set(model.id, [model.name, model.id, makerName(model.maker), ...(model.aliases ?? []).map((alias) => alias.id), ...model.offers.map((offer) => offer.model_id)].join('\n').toLowerCase());
  }
  return haystack.get(model.id);
};

export function show(main, side) {
  const kinds = kindCounts();
  const count = h('span', { class: 'count', 'aria-live': 'polite' });
  const search = h('input', { type: 'search', class: 'input', 'aria-label': 'Filter these models', placeholder: 'Filter these models', autocomplete: 'off', spellcheck: 'false' });
  search.addEventListener('input', () => set({ q: search.value }, { soon: true }));
  search.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && search.value) { event.preventDefault(); search.value = ''; set({ q: '' }); }
    if (event.key === 'ArrowDown') { event.preventDefault(); table.enter(); }
  });
  const openSide = h('button', { class: 'btn narrow', type: 'button', 'data-pane-button': true, 'aria-controls': 'side', 'aria-expanded': 'false' }, icon('settings-2'), 'Settings');
  const news = h('a', { class: 'news' });
  const title = h('h1', { tabindex: -1 });
  const tabs = h('div', { class: 'tabs kinds', role: 'tablist', 'aria-label': 'Kinds of models' }, kinds.map(([kind]) =>
    h('button', { class: 'tab', role: 'tab', type: 'button', 'data-kind': kind, 'aria-selected': 'false', 'aria-controls': 'models' }, kindName(kind), h('span', { class: 'count' }))));
  tabs.addEventListener('pro:open', (event) => {
    const kind = event.target.dataset.kind;
    // Prices and columns of one kind mean nothing in another.
    if (kind !== kindNow()) set({ kind: kind === kinds[0][0] ? '' : kind, from: 0, to: 0, sort: '', maker: '', seller: '' });
  });
  const kindNow = () => (kinds.some(([kind]) => kind === settings.kind) ? settings.kind : kinds[0]?.[0] ?? 'chat');

  const dots = field({
    href: modelAddress,
    onOpen: (id) => { location.hash = modelAddress(id); },
    onRange: (from, to, moving) => set({ from, to }, { soon: moving }),
    onPoint: (id) => table.point(id),
  });
  const table = modelsTable({
    label: 'Models',
    onSort: (sort) => set({ sort }),
    onPoint: (id) => dots.point(id, { plated: false }),
    onPick(id, isOn) {
      if (isOn) picked.add(id); else picked.delete(id);
      showPicked();
    },
  });
  const empty = h('div', { class: 'empty', hidden: true });
  const priceless = h('p', { class: 'priceless', hidden: true });
  const compare = h('a', { class: 'btn btn-main', role: 'button' });
  const words = h('span', { class: 'foot-say' });
  const foot = h('div', { class: 'pick-foot', hidden: true }, words, h('button', { class: 'btn btn-quiet', type: 'button', onclick: () => { picked.clear(); showPicked(); table.enter(); } }, 'Clear'), compare);
  const showPicked = () => {
    foot.hidden = !picked.size;
    words.textContent = `${plural(picked.size, 'model')} picked`;
    compare.textContent = picked.size > 1 ? `Compare ${picked.size} models` : 'Compare with others';
    compare.href = address(`/compare/${[...picked].map(encodeURIComponent).join(',')}`);
    table.pick(picked);
  };
  const notice = h('div', { class: 'notice-slot' });
  const panel = h('div', { class: 'models-panel', id: 'models', role: 'tabpanel', 'aria-label': 'Models' },
    dots.element, priceless, h('div', { class: 'filter-row' }, h('span', { class: 'filter' }, icon('search'), search), h('span', { class: 'counted' }, count, h('span', { class: 'wide' }, ' models')), h('span', { class: 'grow' }), openSide), table.element, empty);
  main.replaceChildren(h('div', { class: 'models-page work' }, h('div', { class: 'models-head' }, title, news), notice, tabs, panel, foot));

  const controls = settingsSide();
  side.replaceChildren(controls.element);

  let counted = null;
  /** The title and the tabs say what was for sale on the day, not what the filters leave of it. */
  const countAll = () => {
    counted = settings.on;
    const onSale = offers.filter(({ offer }) => (counted ? entryOn(offer, counted) : !offer.gone));
    const found = [...new Set(onSale.map((one) => one.model))];
    title.textContent = `${plural(found.length, 'model')} at ${plural(new Set(onSale.map((one) => one.offer.seller)).size, 'seller')}. Prices of ${longDate(counted || data.updated)}.`;
    for (const tab of tabs.children) tab.lastElementChild.textContent = found.filter((model) => model.kind === tab.dataset.kind).length;
  };
  let priced = { of: '', rows: [] };
  const update = () => {
    const kind = kindNow();
    if (kind !== pickedKind) picked.clear();
    pickedKind = kind;
    const ask = askOf(settings, kind);
    const scale = scaleOf(kind, ask);
    const limits = { seller: settings.seller, of: settings.of };
    const isPast = Boolean(settings.on);

    // Letters typed into the filter change none of this, so the prices are worked out again only for another question.
    const question = JSON.stringify([kind, { ...ask, units: 0, sellers: 0 }, limits, settings.gone]);
    if (question !== priced.of) {
      const ofKind = data.models.filter((model) => model.kind === kind);
      const sold = ofKind.filter((model) => (isPast ? soldOn(model, ask.date) : isLive(model)));
      const gone = settings.gone ? ofKind.filter((model) => !sold.includes(model) && !isLive(model) && model.offers.some((offer) => offer.history) && (!isPast || firstSeen(model) <= ask.date)) : [];
      const rows = [...sold, ...gone].map((model) => rowOf(model, ask, limits));
      priced = {
        of: question,
        rows,
        makers: tally(rows, (row) => (row.model.maker ? [row.model.maker] : []), makerName),
        sellers: tally(rows, (row) => new Set(row.sellers.map((one) => one.seller)), sellerName),
      };
    }
    const { rows, makers, sellers: sellersHere } = priced;

    const terms = settings.q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const fits = (row) => {
      const { model, shown } = row;
      if (!terms.every((term) => textOf(model).includes(term))) return false;
      if (settings.maker && model.maker !== settings.maker) return false;
      if (settings.seller && !shown) return false;
      if (settings.context && !((factOf(model, 'context') ?? 0) >= settings.context)) return false;
      if (settings.from || settings.to) {
        const value = row.gone ? null : shown?.value ?? null;
        if (value === null || value < settings.from || (settings.to && value > settings.to)) return false;
      }
      return true;
    };
    const wanted = new Set(rows.filter(fits));
    const list = [...wanted].sort(newestFirst);

    controls.sync({ kind, makers, sellers: sellersHere });
    if (search.value !== settings.q) search.value = settings.q;
    for (const tab of tabs.children) {
      const isOn = tab.dataset.kind === kind;
      if (tab.getAttribute('aria-selected') !== String(isOn)) tab.setAttribute('aria-selected', isOn);
      tab.tabIndex = isOn ? 0 : -1;
    }
    if (settings.on !== counted) countAll();
    notice.replaceChildren(...[dayNotice(longDate)].filter(Boolean));
    count.parentElement.classList.toggle('is-all', wanted.size === rows.length);
    count.textContent = wanted.size === rows.length ? rows.length.toLocaleString('en') : `${wanted.size.toLocaleString('en')} of ${rows.length.toLocaleString('en')}`;

    const items = rows.filter((row) => !row.gone && row.shown && row.shown.value !== null).map((row) => ({
      id: row.model.id, value: row.shown.value, own: row.shown.isMaker, on: wanted.has(row), name: row.model.name, maker: makerName(row.model.maker),
      price: `${row.shown.price.exact ? '' : '≈'}${ask.workload ? dollars(row.shown.value) : exactDollars(row.shown.value)}`, note: `at ${sellerName(row.shown.seller)}`,
    }));
    dots.show({ items, scale, title: ask.main || ask.workload ? measureWords(ask) : '', from: settings.from, to: settings.to });
    priceless.hidden = items.length > 0;
    priceless.textContent = `This index has no price for any ${kindName(kind).toLowerCase()} model yet.`;
    table.element.hidden = !list.length;
    empty.hidden = Boolean(list.length);
    table.show(list, { kind, ask, scale, sort: settings.sort, picked, limits });
    if (!list.length) showEmpty();
    showPicked();
  };

  const showEmpty = () => {
    const named = [
      settings.q.trim() && `the words “${settings.q.trim()}”`, settings.maker && `made by ${makerName(settings.maker)}`, settings.seller && `sold by ${sellerName(settings.seller)}`,
      settings.context && `a context of ${tokens(settings.context)} or more`, (settings.from || settings.to) && 'the price range you picked', settings.on && `sold on ${longDate(settings.on)}`,
    ].filter(Boolean);
    empty.replaceChildren(icon('search'), h('b', null, 'No model matches'), h('span', null, named.length ? `You asked for ${named.join(', ')}.` : 'There is none of this kind.'),
      h('button', { class: 'btn', type: 'button', onclick: () => reset(['q', 'maker', 'seller', 'context', 'from', 'to', 'on']) }, 'Show all models'));
  };

  const recent = changesOf(data, { from: addDays(today(), -7), until: today() }).length;
  news.append(h('span', null, `${recent ? plural(recent, 'change') : 'No change'} in the last 7 days`), icon('arrow-right'));

  return {
    title: 'Models',
    update: () => { news.href = address('/changes'); update(); },
    focusOn: (id) => table.enter(id),
    scroller: () => (matchMedia('(max-width: 899px), (max-height: 639px)').matches ? null : table.body),
  };
}
