// Elements from plain values. Text only ever becomes a text node and a link only an https address, so nothing a
// seller's page says can turn into markup.

const SVG = 'http://www.w3.org/2000/svg';

function fill(element, props, children) {
  for (const [key, value] of Object.entries(props ?? {})) {
    if (value === undefined || value === null || value === false) continue;
    if (key.startsWith('on')) element.addEventListener(key.slice(2), value);
    else if (key === 'style') for (const [name, one] of Object.entries(value)) element.style.setProperty(name, one);
    else if (key === 'value') element.value = value;
    else element.setAttribute(key, value === true ? '' : value);
  }
  element.append(...children.flat(3).filter((child) => child !== null && child !== undefined && child !== false && child !== ''));
  return element;
}

export const h = (tag, props, ...children) => fill(document.createElement(tag), props, children);
export const s = (tag, props, ...children) => fill(document.createElementNS(SVG, tag), props, children);
export const icon = (name) => s('svg', { class: 'icon', 'aria-hidden': 'true' }, s('use', { href: `#i-${name}` }));

/** A link to a page of the web that came with the data; its words alone when the address is not https. */
export function away(url, ...children) {
  const safe = typeof url === 'string' && url.startsWith('https://');
  return safe ? h('a', { class: 'away', href: url, rel: 'noreferrer' }, children) : h('span', null, children);
}

let count = 0;
export const newId = (name) => `${name}-${(count += 1)}`;
