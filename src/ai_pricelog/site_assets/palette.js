// The palette: models, sellers and pages by a few letters of any of their names.
import { askOf, data, evaluate, isLive, makerName, ownPrice, sellerName } from './book.js';
import { h, icon } from './dom.js';
import { dollars, exactDollars, plural } from './format.js';
import { address, modelAddress, settings } from './state.js';

export const PAGES = [['Models', '/', 'layout-grid'], ['Changes', '/changes', 'text'], ['Sellers', '/sellers', 'users-round'], ['Data', '/data', 'file-code']];
const MOST = 8;

const sellersCount = (model) => new Set(model.offers.filter((offer) => !offer.gone).map((offer) => offer.seller)).size;
const known = data.models.map((model) => ({
  model,
  name: model.name.toLowerCase(),
  ids: [model.id, ...(model.aliases ?? []).map((alias) => alias.id), ...model.offers.map((offer) => offer.model_id)].map((id) => id.toLowerCase()),
  maker: makerName(model.maker).toLowerCase(),
  sellers: sellersCount(model),
}));

export function findModels(query, take = () => true) {
  const terms = query.split(/\s+/).filter(Boolean);
  const loose = (text) => text.replace(/[-_\s]+/g, ' ');
  const rank = (one) => (one.ids.includes(query) ? 0 : loose(one.name).startsWith(loose(query)) || loose(one.model.id).startsWith(loose(query)) ? 1 : 2);
  return known.filter((one) => take(one.model) && terms.every((term) => one.name.includes(term) || one.maker.includes(term) || one.ids.some((id) => id.includes(term))))
    .map((one) => ({ ...one, rank: rank(one) })).sort((a, b) => a.rank - b.rank || b.sellers - a.sellers || (a.name < b.name ? -1 : 1)).slice(0, MOST).map((one) => one.model);
}

/** The text with the typed words marked. */
function marked(text, terms) {
  const at = terms.map((term) => [text.toLowerCase().indexOf(term), term.length]).filter(([start]) => start >= 0).sort((a, b) => a[0] - b[0])[0];
  return at ? [text.slice(0, at[0]), h('mark', null, text.slice(at[0], at[0] + at[1])), text.slice(at[0] + at[1])] : [text];
}

/**
 * Fills the dialog of the page and answers its events. `onPick(id)` may take a picked model itself, and `only()` limits
 * the models to one kind, `except()` leaves out the ids it names and `prefix` keeps a second palette's ids its own; all
 * serve a view that adds models to a list.
 */
export function wirePalette(dialog, way = { onPick: null, only: () => null }) {
  const hits = dialog.querySelector('.hits');
  const prefix = way.prefix ?? 'hit';
  const option = (id, name, where, picture) => h('div', { class: 'row hit', role: 'option', id: `${prefix}-${id}`, 'aria-selected': 'false', 'data-go': id }, icon(picture), h('span', { class: 'name' }, name), h('span', { class: 'where' }, where));
  const group = (label, options) => options.length > 0 && h('div', { role: 'group', 'aria-label': label }, h('p', { class: 'label' }, label), options);
  const targets = new Map();
  dialog.addEventListener('pro:query', (event) => {
    event.preventDefault();
    const { query } = event.detail;
    const terms = query.split(/\s+/).filter(Boolean);
    targets.clear();
    const kind = way.only();
    const skip = new Set(way.except?.() ?? []);
    const fitsModel = (model) => (!kind || model.kind === kind) && !skip.has(model.id);
    const found = query ? findModels(query, fitsModel)
      : known.filter((one) => one.sellers && fitsModel(one.model)).sort((a, b) => b.sellers - a.sellers).slice(0, 6).map((one) => one.model);
    const models = found.map((model) => {
      const ask = askOf(settings, model.kind);
      const { shown } = evaluate(model, ask);
      const own = shown && !ask.workload && shown.value === null ? ownPrice(shown, model.kind) : null;
      const key = `m${targets.size}`;
      targets.set(key, { href: modelAddress(model.id), model: model.id });
      const price = own ? own.text : shown && shown.value !== null ? (ask.workload ? dollars(shown.value) : exactDollars(shown.value)) : isLive(model) ? 'no price yet' : 'gone';
      return option(key, marked(model.name, terms), [h('span', null, makerName(model.maker)), h('b', null, price)], 'text');
    });
    const plain = (rows, picture) => rows.map(([name, href, where]) => {
      const key = `p${targets.size}`;
      targets.set(key, { href });
      return option(key, marked(name, terms), where, picture ?? 'arrow-right');
    });
    const fits = (name) => terms.length && terms.every((term) => name.toLowerCase().includes(term));
    const sellers = way.onPick ? [] : Object.keys(data.sellers ?? {}).filter((key) => fits(sellerName(key))).slice(0, 4)
      .map((key) => [sellerName(key), address(`/seller/${encodeURIComponent(key)}`), plural(known.filter(({ model }) => model.offers.some((offer) => offer.seller === key && !offer.gone)).length, 'model')]);
    const pages = way.onPick ? [] : PAGES.filter(([name]) => !terms.length || fits(name)).map(([name, path]) => [name, address(path), '']);
    hits.replaceChildren(...[group('Models', models), group('Sellers', plain(sellers, 'users-round')), group('Pages', plain(pages, 'arrow-right'))].filter(Boolean));
    dialog.querySelector('.hits-none').textContent = `Nothing here is called “${query}”.`;
  });
  dialog.addEventListener('pro:pick', (event) => {
    const target = targets.get(event.target.dataset.go);
    if (target?.model && way.onPick) way.onPick(target.model);
    else if (target) location.hash = target.href;
  });
}
