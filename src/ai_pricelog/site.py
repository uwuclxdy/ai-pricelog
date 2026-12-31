"""Render the static pricing page onto the dist tree.

`render_site` writes `index.html` beside the json surface `build_dist` already
publishes, plus the `site/` assets the page links. The page carries its data in
a script island and draws itself in the browser, so a reader needs no build step
and the page makes no further request. The table inside `<noscript>` is what a
reader without javascript gets: every offer on sale with its prices.

The asset tree is committed beside this module rather than vendored at build
time: the publish job runs on a bare checkout.
"""

from __future__ import annotations

import html
import json
import shutil
from collections.abc import Iterator, Mapping
from pathlib import Path
from string import Template
from typing import Any

from ai_pricelog.store import _atomic_write

SITE_DIR = "site"
REPOSITORY = "https://github.com/uwuclxdy/ai-pricelog"

_ASSETS = Path(__file__).with_name("site_assets")
_WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]

# a price that steps down twice and ends in a dot
_MARK = '<path d="M3 5.5h6v6h6v6h3"/><circle cx="20" cy="17.5" r="1.6"/>'

_PAGE = Template("""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ai-pricelog</title>
<meta name="description" content="$about">
<script>
document.documentElement.classList.add('js');
try { document.documentElement.dataset.theme = localStorage.theme === 'light' ? 'light' : 'dark'; }
catch { /* no storage: dark stays */ }
</script>
<link rel="icon" type="image/svg+xml" href="$site/favicon.svg">
<link rel="stylesheet" href="$site/tokens.css">
<link rel="stylesheet" href="$site/pro.css">
<link rel="stylesheet" href="$site/read.css">
<link rel="stylesheet" href="$site/page.css">
<link rel="stylesheet" href="$site/extra.css">
<script type="module" src="$site/pro.js"></script>
<script type="module" src="$site/app.js"></script>
</head>
<body>
$sprite
<button class="btn skip js-only" type="button">Skip to the content</button>
<div class="site">
<header class="bar">
<a class="brand" href="#/"><svg viewBox="0 0 24 24" aria-hidden="true">$mark</svg>
<span class="cut">ai-pricelog</span></a>
<nav class="tabs js-only" id="nav" aria-label="Pages"></nav>
<button class="search js-only" type="button" data-opens="find" aria-label="Search"
 aria-keyshortcuts="/ Control+K"><svg class="icon"><use href="#i-search"/></svg>
<span>Search</span><kbd class="key">/</kbd></button>
<a class="btn btn-icon" href="$repository" aria-label="Source on GitHub"
 data-tip="Source on GitHub"><svg class="icon"><use href="#i-folder-git-2"/></svg></a>
<button class="btn btn-icon js-only" type="button" data-theme-switch aria-label="Light theme"
 data-tip="Light or dark">$eye</button>
</header>
<div class="site-body">
<aside class="site-side" id="side" aria-label="Settings" hidden></aside>
<main id="main">
<div class="not-started" id="not-started" hidden>
<p>This page did not start. Reload it, or <a href="flat-v3.json">read the data as a file</a>.</p>
</div>
<noscript>
<div class="plain">
<h1>AI model prices</h1>
<p>Every offer on sale, as of $updated. Filters, history and comparison need JavaScript;
<a href="flat-v3.json">the data is a file as well</a>.</p>
<table class="table" id="plain">
<thead><tr><th>Model</th><th>Seller</th>
<th>Price in USD, per 1M tokens unless it says otherwise</th><th>Since</th></tr></thead>
<tbody>
$rows
</tbody>
</table>
</div>
</noscript>
</main>
</div>
</div>
<dialog class="palette" id="find" aria-label="Search">
<label class="search"><svg class="icon"><use href="#i-search"/></svg><input role="combobox"
 aria-expanded="true" aria-controls="hits" aria-label="Search models, sellers and pages"
 placeholder="Models, sellers, pages" autocomplete="off" spellcheck="false">
<kbd class="key">Esc</kbd></label>
<div class="hits" id="hits" role="listbox" aria-label="Hits"></div>
<p class="hits-none" hidden></p>
</dialog>
<script type="application/json" id="page-data">$island</script>
<script>
addEventListener('load', () => {
  if (document.documentElement.dataset.page === 'ready') return;
  const said = document.getElementById('not-started');
  if (said) said.hidden = false;
});
</script>
</body>
</html>
""")

# the two drawings of the theme switch: an open eye by day, a shut one by night
_EYE = (
    '<svg class="when-light" viewBox="0 0 24 24" aria-hidden="true"><path d="M2.5 12c2.6-4.2 '
    "5.8-6.3 9.5-6.3s6.9 2.1 9.5 6.3c-2.6 4.2-5.8 6.3-9.5 6.3S5.1 16.2 2.5 12z"
    '"/><circle class="iris" cx="12" cy="12" r="4"/><circle class="pupil" cx="12" cy="12" r="1.7"/>'
    '</svg><svg class="when-dark" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 10.5c2.6 3.4 '
    '5.6 5.1 9 5.1s6.4-1.7 9-5.1M6.4 14.3l-1.5 2.1M12 15.6v2.5M17.6 14.3l1.5 2.1"/></svg>'
)


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def _term(value: object) -> str:
    text = str(value)
    return text.upper() if len(text) < 4 else text[:1].upper() + text[1:]


def _current(offer: Mapping[str, Any], day: str) -> Mapping[str, Any] | None:
    """The history entry in force on a day."""
    for entry in reversed(offer["history"]):
        if entry["from"] <= day and (not entry.get("to") or day < entry["to"]):
            return entry
    return None


def _prices(prices: Mapping[str, float], units: Mapping[str, Any]) -> str:
    said = []
    for name, value in prices.items():
        unit = units.get(name, {})
        per = f" per {unit['per']}" if "per" in unit and not unit.get("tokens") else ""
        said.append(f"{unit.get('label', name)} {value}{per}")
    return ", ".join(said)


def _hours(entry: Mapping[str, Any], units: Mapping[str, Any]) -> Iterator[str]:
    """The hours at which an offer costs something else, those of one price together."""
    lines: dict[tuple[str, str], list[str]] = {}
    for condition in entry.get("conditions", []):
        when, prices = condition.get("when"), condition.get("prices", {})
        if not isinstance(when, dict) or not when or not when.keys() <= {"window", "days"}:
            continue
        if any(entry.get("prices", {}).get(unit) != value for unit, value in prices.items()):
            days = [day[:3].capitalize() for day in when.get("days", [])]
            said = f"{days[0]}-{days[-1]}" if days == _WEEKDAYS else ", ".join(days)
            start, end = (f"{at // 100:02}:{at % 100:02}" for at in when.get("window", (0, 2400)))
            lines.setdefault((said, _prices(prices, units)), []).append(f"{start}-{end}")
    for (days, prices), hours in lines.items():
        yield f"{days} {' and '.join(hours)} UTC: {prices}".strip()


def _plain_rows(page: Mapping[str, Any]) -> Iterator[str]:
    """One row per offer on sale, in the sequence of the models."""
    for model in page["models"]:
        for offer in model["offers"]:
            if "gone" in offer or not offer.get("history"):
                continue
            entry = _current(offer, page["updated"])
            if entry is None:
                continue
            units = page["units"]
            prices = _prices(entry.get("prices", {}), units) or "not stated"
            terms = "".join(f" ({_term(value)})" for value in offer.get("terms", {}).values())
            cells = (
                f"{model['name']}{terms}",
                page["sellers"][offer["seller"]]["name"],
                "; ".join([prices, *_hours(entry, units)]),
                entry["from"],
            )
            yield "<tr>" + "".join(f"<td>{_esc(cell)}</td>" for cell in cells) + "</tr>"


def _island(page: Mapping[str, Any]) -> str:
    """The data as compact json; no `<` in it, so no name can close the script element."""
    text = json.dumps(page, ensure_ascii=False, separators=(",", ":"))
    return text.replace("<", "\\u003c")


def render_site(page: Mapping[str, Any], out: Path) -> None:
    """Write the page and its assets under `out`, beside the json surface.

    `page` is what `site_data.build` made of the store.
    """
    document = _PAGE.substitute(
        about="Prices of AI models at every seller, with their dated history.",
        site=SITE_DIR,
        repository=REPOSITORY,
        mark=_MARK,
        eye=_EYE,
        sprite=(_ASSETS / "icons.svg").read_text(encoding="utf-8").strip(),
        updated=_esc(page["updated"]),
        rows="\n".join(_plain_rows(page)),
        island=_island(page),
    )
    _atomic_write(document, out / "index.html")
    for source in sorted(_ASSETS.rglob("*")):
        if source.is_file():
            target = out / SITE_DIR / source.relative_to(_ASSETS)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
