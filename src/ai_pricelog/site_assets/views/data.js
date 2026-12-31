// The files behind the page, for somebody who wants the numbers.
import { data, sellerName } from '../book.js';
import { h, icon } from '../dom.js';
import { longDate } from '../format.js';

const SITE = 'https://uwuclxdy.github.io/ai-pricelog/';
const FLAT = `${SITE}flat-v3.json`;
const REPO = 'https://github.com/uwuclxdy/ai-pricelog';
const LICENCE = `${REPO}/blob/mommy/LICENSE`;
const EXAMPLES = [
  ['curl', [
    `curl -s ${FLAT} \\`,
    '  | jq -r \'.entries[] | select(.model_id == "deepseek-v4-pro")',
    '    | "\\(.source): \\(.rates.input) in, \\(.rates.output) out"\'',
  ].join('\n')],
  ['Python', [
    'import json, urllib.request', '', `url = "${FLAT}"`,
    'data = json.load(urllib.request.urlopen(url))',
    'for entry in data["entries"]:',
    '    if entry["model_id"] == "deepseek-v4-pro":',
    '        rates = entry["rates"]',
    `        print(f'{entry["source"]}: {rates["input"]} in, {rates["output"]} out')`,
  ].join('\n')],
  ['JavaScript', [
    `const url = "${FLAT}";`,
    'const data = await fetch(url).then((response) => response.json());',
    'for (const entry of data.entries) {',
    '  if (entry.model_id === "deepseek-v4-pro") {',
    '    console.log(`${entry.source}: ${entry.rates.input} in, ${entry.rates.output} out`);',
    '  }', '}',
  ].join('\n')],
];
const TOKENS = /("(?:[^"\\]|\\.)*")(\s*:)?|(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)|\b(true|false|null)\b/g;

function sizeText(bytes) {
  if (bytes < 1000) return `${bytes} B`;
  const [unit_, size] = bytes < 1e6 ? ['KB', 1e3] : ['MB', 1e6];
  return `${Number((bytes / size).toPrecision(3))} ${unit_}`;
}

function codeBlock(text, label, props = {}) {
  return h('div', { ...props, class: props.class ?? 'code' },
    h('button', { class: 'btn btn-icon code-copy', type: 'button', 'aria-label': `Copy ${label}`, 'data-tip': 'Copy' }, icon('copy'), icon('check'), icon('x')),
    h('pre', { tabindex: 0 }, text));
}

function jsonCode(value) {
  const text = JSON.stringify(value, null, 2);
  const out = [];
  let at = 0;
  for (const match of text.matchAll(TOKENS)) {
    if (match.index > at) out.push(text.slice(at, match.index));
    const [, str, colon, num, word] = match;
    out.push(...(str ? (colon ? [h('span', { class: 'k' }, str), colon] : [h('span', { class: 's' }, str)]) : [num ? h('span', { class: 'f' }, num) : h('span', { class: 'c' }, word)]));
    at = match.index + match[0].length;
  }
  if (at < text.length) out.push(text.slice(at));
  return out;
}

function copyAddress(entry) {
  const address = h('code', { class: 'addr' }, h('span', { class: 'origin' }, SITE), h('span', { class: 'path' }, entry.path));
  const button = h('button', { class: 'btn btn-icon copy', type: 'button', 'aria-label': `Copy the address of ${entry.path}`, 'data-tip': 'Copy the address' }, icon('copy'));
  button.addEventListener('click', async () => {
    let done = true;
    try { await navigator.clipboard.writeText(`${SITE}${entry.path}`); } catch { done = false; getSelection().selectAllChildren(address); }
    button.replaceChildren(icon(done ? 'check' : 'copy'));
    button.classList.toggle('is-success', done);
    setTimeout(() => { button.replaceChildren(icon('copy')); button.classList.remove('is-success'); }, 1600);
  });
  return h('span', { class: 'addr-line' }, address, button);
}

const fileRow = (entry) => {
  const example = entry.example ? { ...entry, path: entry.example } : entry;
  return h('tr', null,
    h('td', { class: 'file' }, entry.count ? h('code', null, `${entry.path}<seller>.${entry.example.split('.').pop()}`) : h('a', { href: entry.path }, h('code', null, entry.path)), entry.count && h('span', { class: 'quiet' }, `${entry.count} files`)),
    h('td', { class: 'about' }, entry.about ?? ''),
    h('td', { class: 'num size', 'data-tip': `${entry.bytes.toLocaleString('en')} bytes` }, sizeText(entry.bytes)),
    h('td', { class: 'address' }, copyAddress(example)));
};

export function show(main) {
  const files = data.files ?? [];
  const sample = data.sample;
  const tabs = h('div', { class: 'tabs', role: 'tablist', 'aria-label': 'Language' }, EXAMPLES.map(([name], i) => {
    const slug = name.toLowerCase();
    return h('button', { class: 'tab', role: 'tab', type: 'button', id: `tab-${slug}`, 'aria-controls': `panel-${slug}`, 'aria-selected': String(i === 0), tabindex: i === 0 ? 0 : -1 }, name);
  }));
  const panels = EXAMPLES.map(([name, source], i) => {
    const slug = name.toLowerCase();
    return codeBlock(source, `the ${name} example`, { role: 'tabpanel', id: `panel-${slug}`, 'aria-labelledby': `tab-${slug}`, hidden: i > 0 });
  });
  const samplePart = h('section', { class: 'part', hidden: !sample });
  if (sample) {
    const block = codeBlock(JSON.stringify(sample, null, 2), 'the entry', { class: 'code pretty' });
    block.querySelector('pre').replaceChildren(...jsonCode(sample));
    samplePart.replaceChildren(h('h2', null, 'One entry'),
      h('p', { class: 'part-lead' }, 'One real entry of ', h('code', null, 'flat-v3.json'), `: ${sample.name} at ${sellerName(sample.source)}, with its current rates and its history.`), block);
  }
  main.replaceChildren(h('article', { class: 'page data-page' },
    h('h1', { tabindex: -1 }, 'Data'),
    h('p', { class: 'data-lead' }, 'Every price on this page is also published as plain JSON: the sellers are read every hour, and the files are rebuilt when a price changes. This copy is from ', longDate(data.updated), '.'),
    h('section', { class: 'part', hidden: !files.length }, h('h2', null, 'Files'),
      h('div', { class: 'table-box' }, h('div', { class: 'table-wrap', tabindex: 0, role: 'region', 'aria-label': 'Data files' },
        h('table', { class: 'table files-table' },
          h('colgroup', null, h('col', { class: 'c-file' }), h('col', { class: 'c-about' }), h('col', { class: 'c-size' }), h('col', { class: 'c-address' })),
          h('thead', null, h('tr', null, h('th', { scope: 'col' }, 'File'), h('th', { scope: 'col' }, 'About'), h('th', { scope: 'col', class: 'num' }, 'Size'), h('th', { scope: 'col' }, 'Address'))),
          h('tbody', null, files.map(fileRow)))))),
    h('section', { class: 'part' }, h('h2', null, 'Read it'), tabs, h('div', { class: 'panels' }, panels)),
    samplePart,
    h('footer', { class: 'data-foot' },
      h('p', null, 'The files are published under the ', h('a', { href: LICENCE, rel: 'noreferrer' }, 'MIT license'), '. The code is in ', h('a', { href: REPO, rel: 'noreferrer' }, 'uwuclxdy/ai-pricelog on GitHub'), '.'))));
  return { title: 'Data', update() {} };
}
