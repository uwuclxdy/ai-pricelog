"""scrape per-token pricing for novita models.

reads the provider pricing tables detection walks and matches the model
cell's ``data-model-id`` against the requested id. a model prices only from a
single row whose Tier cell reads ``-``; a model spanning tier rows, a row with
another tier, or a row beside tier rows whose model cell is blank returns
None, and a model listed in two separate rows raises FetchError naming it.
its continuation rows belong to the spanning model cell, never to another
model. columns bind to the header text: Input(/Mt) -> input_cost,
Output(/Mt) -> output_cost, Cache Read(/Mt) -> cache_read_cost_per_token,
all USD per 1M tokens -> /1e6; the context cell's span title is the exact
token count -> max_tokens_in (0 when absent or unreadable, the entry builder
omits it). a price cell prints one dollar amount, a ``-`` marker for no rate,
or a charged amount beside a struck list amount inside a ``<del>`` element:
the amount outside ``<del>`` is the rate in force. a price cell inside a
``<del>`` that wraps the cell, its row or its table, two charged amounts with
no ``<del>`` mark, a struck amount with no charged partner, more than one
struck amount, or any cell text the amount grammar cannot read raises
FetchError naming the model. a ``$0`` amount prices as 0.0. the Cache
Write(/Mt) column is not emitted. mode is chat.

None = the model id is not on the page, spans tier rows, has a tier other
than ``-``, or has no input or output rate.
FetchError = the fetch failed, the page has no provider sections, a section
table lacks a required header, a model is listed in separate rows, or a
price cell cannot be read.
"""

from __future__ import annotations

from bs4 import Tag

from ai_pricelog.config import ProviderCfg
from ai_pricelog.detectors.novita_page import (
    PricingTable,
    _model_id,
    _page,
    _section_tables,
)
from ai_pricelog.pricing import Pricing
from ai_pricelog.web import FetchError, amount_scan, unreadable_rate_error

# deepseek dated snapshots: the store holds the base ids
# (deepseek/deepseek-r1, and deepseek_v3 with an underscore), measured
# 2026-08-24.
_DEDUP: dict[str, tuple[str, ...]] = {
    "deepseek/deepseek-r1-0528": ("deepseek/deepseek-r1",),
    "deepseek/deepseek-v3-0324": ("deepseek/deepseek_v3",),
}


def dedup_keys(model_id: str) -> tuple[str, ...]:
    """The stored spelling this page id is tracked under, or () when unchanged."""
    return _DEDUP.get(model_id, ())


def _outside_text(cell: Tag) -> str:
    """the cell's text outside its <del> struck list amounts."""
    return " ".join(text for text in cell.strings if text.find_parent("del") is None)


def _part_amounts(text: str, model_id: str, url: str) -> list[float]:
    """the dollar amounts in one text part; empty for a dash or blank.

    the part must spell nothing but its ``$`` amounts, so a cell carrying
    prose, a unit suffix or an amount the grammar cannot read raises instead
    of pricing a guess.
    """
    probe = " ".join(text.split())
    if probe in ("", "-"):
        return []
    amounts, malformed = amount_scan(probe, before="$")
    if malformed or not amounts or probe != " ".join(f"${amount}" for amount in amounts):
        raise unreadable_rate_error(probe, model_id, url)
    return [float(amount.replace(",", "")) for amount in amounts]


def _cell_rate(cell: Tag, model_id: str, url: str) -> float | None:
    """the rate in force printed in one price cell, or None for a ``-`` cell.

    a struck list amount sits inside a ``<del>`` element; the amount outside
    it is the charged rate. a cell wrapped in a ``<del>`` or whose markup
    names no single charged rate raises.
    """
    if cell.find_parent("del") is not None:
        raise FetchError(f"price cell inside <del> for {model_id} on {url}")
    struck: list[float] = []
    for tag in cell.find_all("del"):
        struck.extend(_part_amounts(tag.get_text(" ", strip=True), model_id, url))
    charged = _part_amounts(_outside_text(cell), model_id, url)
    if not struck and len(charged) <= 1:
        return charged[0] if charged else None
    if len(struck) == 1 and len(charged) == 1:
        return charged[0]
    raise FetchError(
        f"price cell {cell.get_text(' ', strip=True)!r} for {model_id} on {url} names"
        f" {len(charged)} charged and {len(struck)} struck amount(s)"
    )


def _tier(cell: Tag) -> str:
    """the Tier cell's text, whitespace collapsed."""
    return " ".join(cell.get_text(" ", strip=True).split())


def _context_tokens(cell: Tag) -> int:
    span = cell.find("span", title=True)
    if span is None:
        return 0
    try:
        value = int(span["title"].strip())
    except ValueError:
        return 0
    return value if value > 0 else 0


def scrape(cfg: ProviderCfg, model_id: str) -> Pricing | None:
    """Pricing for model_id, or None when the page carries no usable rates for it."""
    soup = _page(cfg.scraper_url)
    url = cfg.scraper_url
    matches: list[tuple[PricingTable, list[Tag]]] = []
    for table in _section_tables(soup, url):
        model_col = table.columns["model"]
        for row in table.rows:
            if _model_id(row[model_col]) == model_id:
                matches.append((table, row))
    if not matches:
        return None
    model_cells = {id(row[table.columns["model"]]) for table, row in matches}
    if len(model_cells) > 1:
        raise FetchError(f"model {model_id} listed in separate rows on {url}")
    if len(matches) > 1:
        return None
    table, row = matches[0]
    columns = table.columns
    input_amount = _cell_rate(row[columns["input"]], model_id, url)
    output_amount = _cell_rate(row[columns["output"]], model_id, url)
    cache_amount = _cell_rate(row[columns["cache_read"]], model_id, url)
    if _tier(row[columns["tier"]]) != "-":
        return None
    group = row[columns["model"]].find_parent(["tbody", "tfoot", "table"])
    for other in table.rows:
        if other[columns["model"]].find_parent(["tbody", "tfoot", "table"]) is not group:
            continue
        if _model_id(other[columns["model"]]) is None and _tier(other[columns["tier"]]) != "-":
            return None
    if input_amount is None or output_amount is None:
        return None
    return Pricing(
        input_cost_per_token=input_amount / 1e6,
        output_cost_per_token=output_amount / 1e6,
        mode="chat",
        max_tokens_in=_context_tokens(row[columns["context"]]),
        cache_read_cost_per_token=cache_amount / 1e6 if cache_amount is not None else None,
    )
