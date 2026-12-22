"""mistral pricing from the inference pricing page.

the page is static; each pricing group has a heading, an optional unit line
reading ``Prices /M Tokens`` (generalist, embedding groups) or ``Prices as
marked`` (OCR, audio groups: per-page/per-minute/per-char units, not
token-priced), then its table; a table walks its preceding elements in
reverse document order: a heading element (``h1``-``h6``) met stops the walk
with no unit; otherwise the first element whose text names a unit line
decides it; the walk includes the table's ancestors, whose text also covers
later content, so a wrapper holding another group's unit line can bind the
table to it, and an element naming both lines decides ``Prices /M Tokens``;
``_table_unit`` states the exact rule. rows link their model cell to the
model slug and are matched by slug or stored spelling (see ``dedup_keys``:
the detector emits raw page slugs, and ``scrape`` accepts the stored
spellings as well).
cells are USD per 1M tokens in the default static html (the EUR tab is
client-side; the fixture pins the USD variant) -> /1e6. the dollar sign and
number sit in separate nodes (``$`` then ``0.15``), which the joined cell text
reads as ``$ 0.15``; a dollar sign and following number separated only by
whitespace price as the joined amount, while a second amount, a second dollar
sign or a number split across nodes raises or stays unpriced, never pricing
one part. a glued-markup sale cell is looser: its text outside the sale
markup, and its ``<ins>`` text before the separator, are ignored when they
name no dollar amount. a ``Free`` cell is a zero rate (free is a price); non-dollar cells
(``$ 4 /1000 Pages``, ``$ 0.0035 /Min``, ``-``) have no token pricing -> None,
and a cell whose rate text the grammar cannot read raises. a cell written as
sale markup (an ``<ins>`` beside a ``<del>``) prices the ``<ins>`` text after
its first run of ``:``/U+200B separators, or the whole text when neither
appears; it raises when its text outside the sale markup (outside its
``<del>`` texts and outermost ``<ins>`` texts) names any dollar amount,
readable or not, and when its ``<ins>`` text carries a split dollar sign
while any text stands outside the sale markup or a text other than ``Sale``
or ``Sale price`` stands before the separator; ``_price`` states the exact
rule.
the ``Cached input`` cell emits as cache-read cost when it carries a bare
dollar amount (zai-glm-5-3: $0.14); other cached cells leave it None. the
page carries no context window -> the max_tokens fields 0. mode is chat.
"""

from __future__ import annotations

import re

from bs4 import Tag

from ai_pricelog.config import ProviderCfg
from ai_pricelog.detectors.mistral_page import _GENERATION_SEGMENT, SLUG_RE, _compact
from ai_pricelog.pricing import Pricing
from ai_pricelog.web import (
    FetchError,
    amount_scan,
    fetch_soup,
    own_cells,
    own_table_rows,
    unreadable_rate_error,
)

_HEADER = ["Model", "Input", "Cached input", "Output"]
_TOKEN_UNIT_LINE = "Prices /M Tokens"
_AS_MARKED_LINE = "Prices as marked"
_HEADINGS = frozenset({"h1", "h2", "h3", "h4", "h5", "h6"})
_SPLIT_DOLLAR_RE = re.compile(r"\$\s+(?=\d)")
_SALE_LABEL_END_RE = re.compile("[\N{ZERO WIDTH SPACE}:]+")
# the texts a split-dollar sale may carry before that separator: any other
# one can name a unit or a second number
_SALE_LABELS = frozenset({"", "Sale", "Sale price"})


def _table_unit(table: Tag) -> str | None:
    """the unit line the table's preceding elements name, or None when none does.

    walks the table's previous elements in reverse document order: a heading
    element (``h1``-``h6``) met stops the walk with no unit; otherwise the
    first element whose text names ``Prices /M Tokens`` (checked first) or
    ``Prices as marked`` decides it. the walk includes the table's ancestors,
    whose text covers content after the table as well, so a wrapper holding
    another group's unit line can bind the table to it.
    """
    for element in table.find_all_previous(True):
        if element.name in _HEADINGS:
            return None
        text = element.get_text(" ", strip=True)
        if _TOKEN_UNIT_LINE in text:
            return _TOKEN_UNIT_LINE
        if _AS_MARKED_LINE in text:
            return _AS_MARKED_LINE
    return None


def _join_split_dollar(text: str) -> str:
    """join a dollar sign and its number separated only by whitespace.

    the live cells put the dollar sign and the number in separate nodes, so
    their joined text reads ``$ 0.15``.
    """
    return _SPLIT_DOLLAR_RE.sub("$", text)


def dedup_keys(model_id: str) -> list[str]:
    """The stored spellings of this page slug, or [] when unchanged.

    most slugs compact a dated tail (codestral-25-08 -> codestral-2508).
    ministral slugs also carry a generation segment the store drops
    (ministral-3-14b-25-12 -> ministral-3-14b-2512 AND ministral-14b-2512).
    the pipeline settles only when a returned spelling has a stored row,
    so an unknown candidate spelling is harmless.
    """
    compacted = _compact(model_id)
    keys = []
    if compacted != model_id:
        keys.append(compacted)
    match = _GENERATION_SEGMENT.match(compacted)
    if match:
        keys.append(f"{match.group(1)}-{match.group(3)}")
    return keys


def _price(cell: Tag, model_id: str, url: str) -> float | None:
    """the cell's per-token rate.

    a cell written as sale markup (an `<ins>` beside a `<del>`) joins the
    cell's outermost `<ins>` texts as the rate in force: the rate is the
    text after the first run of `:`/U+200B separators, or the whole joined
    text when none appears. the rate follows the bare-cell rule: a
    non-token unit stays unpriced, `Free` is 0.0 only when no dollar
    amount is named, and exactly one bare dollar amount prices. every
    other cell keeps the bare-cell rule. a dollar sign and following number
    separated only by whitespace price as the joined amount: the live page
    puts them in separate nodes, so the joined cell text reads `$ 0.15`; a
    second amount, a second dollar sign or a number split across nodes
    raises or stays unpriced, never pricing one part. a cell whose rate
    text (the whole cell text, or the joined `<ins>` texts on a sale) the
    grammar cannot read raises, as does a sale cell naming more than one
    amount in its `<ins>` texts or whose text outside the sale markup (its
    `<del>` texts and outermost `<ins>` texts) names any amount the grammar
    can read or any malformed amount, or whose `<ins>` texts carry a split
    dollar sign while any text stands outside the sale markup or a text
    other than `_SALE_LABELS` stands before the separator. a sale cell in
    glued markup ignores both texts when they name no dollar amount and
    keeps the bare-cell rule for the rest. a `<del>` text never reaches the
    grammar check, so a malformed amount there stays priced.
    """
    outer = cell.find_parent("ins")
    ins_tags = [tag for tag in cell.find_all("ins") if tag.find_parent("ins") is outer]
    sale = bool(ins_tags) and cell.find("del") is not None
    cell_text = cell.get_text(" ", strip=True)
    text = " ".join(tag.get_text(" ", strip=True) for tag in ins_tags) if sale else cell_text
    scanned = _join_split_dollar(text)
    split_dollar = scanned != text
    amounts, malformed = amount_scan(scanned, before="$")
    if malformed or (sale and len(amounts) > 1):
        raise unreadable_rate_error(text, model_id, url)
    if sale:
        outside = _outside_sale_text(cell)
        outside_amounts, outside_malformed = amount_scan(outside, before="$")
        if outside_amounts or outside_malformed or (split_dollar and outside):
            raise unreadable_rate_error(cell_text, model_id, url)
    rate = scanned
    if sale:
        *label, rate = (part.strip() for part in _SALE_LABEL_END_RE.split(scanned, maxsplit=1))
        if split_dollar and label and label[0] not in _SALE_LABELS:
            raise unreadable_rate_error(cell_text, model_id, url)
    if rate == "Free" and not amounts:
        return 0.0
    if len(amounts) == 1 and rate == "$" + amounts[0]:
        return float(amounts[0].replace(",", "")) / 1e6
    return None


def _outside_sale_text(cell: Tag) -> str:
    """the cell's text outside the sale markup.

    every text node whose nearest `<del>`/`<ins>` ancestor is the cell's
    parent-level bound, the same bound the rate-carrying `<ins>` side
    already uses: markup text drops out, and a wrapper around the whole
    cell is not the cell's markup and drops nothing.
    """
    del_bound = cell.find_parent("del")
    ins_bound = cell.find_parent("ins")
    return " ".join(
        text
        for text in cell.strings
        if text.find_parent("del") is del_bound and text.find_parent("ins") is ins_bound
    ).strip()


def scrape(cfg: ProviderCfg, model_id: str) -> Pricing | None:
    """Pricing for model_id, or None when the page carries no pricing for it."""
    soup = fetch_soup(cfg.scraper_url)
    found_token_table = False
    for table in soup.find_all("table"):
        if table.find_parent("table") is not None:
            continue
        if _table_unit(table) != _TOKEN_UNIT_LINE:
            continue
        rows = list(own_table_rows(table))
        if not rows:
            continue
        header = [cell.get_text(" ", strip=True) for cell in own_cells(rows[0])]
        if header != _HEADER:
            continue
        found_token_table = True
        for row in rows[1:]:
            cells = own_cells(row)
            if len(cells) < 4:
                continue
            link = cells[0].find("a", href=True)
            if link is None:
                continue
            match = SLUG_RE.fullmatch(link["href"])
            if match is None or (
                match.group(1) != model_id and model_id not in dedup_keys(match.group(1))
            ):
                continue
            input_cost = _price(cells[1], model_id, cfg.scraper_url)
            cache_read_cost = _price(cells[2], model_id, cfg.scraper_url)
            output_cost = _price(cells[3], model_id, cfg.scraper_url)
            if input_cost is None or output_cost is None:
                return None
            return Pricing(
                input_cost_per_token=input_cost,
                output_cost_per_token=output_cost,
                mode="chat",
                cache_read_cost_per_token=cache_read_cost,
            )
    if not found_token_table:
        raise FetchError(f"no per-token pricing tables found on {cfg.scraper_url}")
    return None
