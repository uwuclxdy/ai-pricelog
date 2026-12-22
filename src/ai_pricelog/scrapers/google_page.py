"""scrape per-token pricing for google models from the AI Studio pricing
markdown twin.

same markdown surface and sections as detection (the detector module owns
the parsing; see its docstring). the watched table is the Standard tier: the
table labelled `Standard`, the section's single table when no table carries a
label. any other labelled table, and a section with two or more token tables
and no `Standard` label, raises FetchError naming the model. Batch, Flex,
Priority and Contributor tables are ignored.

rows are keyed by their first cell: "Input price*" -> input, "Output price*"
-> output, "Context caching price" -> cache read; the paid column is the
header cell holding "Paid Tier". every cell's first dollar amount is the base
rate: dated-step cells list the in-force rate first ($0.75 through December
31, 2026. $1.50 starting January 1, 2027.), tiered cells list the <= Nk base
first, and cache cells list the read rate before the storage price. a cell
carrying a `> N` tier marker (a `>` before a number) is read only when its
whole whitespace-folded text is the page's tier shape: `$A, prompts <= Nk
tokens $B, prompts > Nk`, the same N twice and `tokens` optional after the
second, plus in the cache row an optional trailing `$C / 1,000,000 tokens per
hour (storage price)`. any other text in such a cell raises FetchError naming
the model and the cell. a matching cell emits `$B` as the long-context tier:
one window_rates entry `{"min_tokens": N * 1000, "<axis>_mtok": B}` per
model, the amount per-1M verbatim (no /1e6); a cell without the marker
contributes nothing, and a model whose cells carry none emits no window_rates.
dollars per 1M tokens -> divided by 1e6. a first amount directly followed by
"per " is a per-image/per-unit rate, not a per-token one (2.5 Flash Image
output reads $0.039 per image) -> the model has no usable output rate. a cell
carrying a malformed "$" amount (a comma-decimal, a glued digit) raises
FetchError naming the model and cell. cells without a dollar amount (Not
available, Not applicable (0 output tokens)) are unpriced -> None. sections
without an output row (embedding models) price with output 0: embeddings bill
input tokens only (the litellm convention); their input label is "Input
price" or "Text input price". max_tokens_in comes from a "1M token context
window" or "1M-token context window" mention in the section's prose, the body
outside its table blocks (Gemini 4 Neon, Helium and Hydrogen carry one), else
0. mode is chat.

dedup_keys maps page spellings the store holds under a different id:
- gemini-3.1-flash-image / gemini-3-pro-image -> the stored -preview
  entries
- gemini-2.5-flash-native-audio-preview-<date> -> gemini-live-2.5-flash
- gemini-2.5-flash-lite-preview-<date> -> gemini-2.5-flash-lite
"""

from __future__ import annotations

import re

from ai_pricelog.config import ProviderCfg
from ai_pricelog.detectors.google_page import (
    _PAID_HEADER,
    _is_token_table,
    _Section,
    _section_prose,
    _section_tables,
    _sections,
    _slugs,
    _Table,
)
from ai_pricelog.pricing import Pricing
from ai_pricelog.web import (
    FetchError,
    amount_scan,
    fetch_text,
    unreadable_rate_error,
)

_CONTEXT_WINDOW_RE = re.compile(r"(\d[\d,]*)\s*([KkMm])(?:-|\s+)token context window")
_LONG_TIER_RE = re.compile(r">\s*\d")
_AMOUNT_RE = r"\d[\d,]*(?:\.\d+)?"
_TIERED_CELL_PREFIX = (
    rf"\$(?P<first>{_AMOUNT_RE}), prompts <= (?P<n1>\d+)k tokens "
    rf"\$(?P<long>{_AMOUNT_RE}), prompts > (?P<n2>\d+)k(?: tokens)?"
)
_TIERED_CELL_RE = re.compile(_TIERED_CELL_PREFIX)
_TIERED_CACHE_CELL_RE = re.compile(
    _TIERED_CELL_PREFIX
    + rf"(?: \$(?P<storage>{_AMOUNT_RE}) / 1,000,000 tokens per hour \(storage price\))?"
)

_GA_IMAGE_IDS = {
    "gemini-3.1-flash-image": "gemini-3.1-flash-image-preview",
    "gemini-3-pro-image": "gemini-3-pro-image-preview",
}
_DATED_PREVIEW_IDS = {
    r"^gemini-2\.5-flash-native-audio-preview(-\d{2}-\d{4})?$": "gemini-live-2.5-flash",
    r"^gemini-2.5-flash-lite-preview(-\d{2}-\d{4})?$": "gemini-2.5-flash-lite",
}


def dedup_keys(model_id: str) -> list[str]:
    """The stored spelling of a divergent page id, or [] when unchanged."""
    if model_id in _GA_IMAGE_IDS:
        return [_GA_IMAGE_IDS[model_id]]
    for pattern, tracked in _DATED_PREVIEW_IDS.items():
        if re.fullmatch(pattern, model_id):
            return [tracked]
    return []


def _find_section(sections: list[_Section], model_id: str) -> _Section | None:
    """the section spelling `model_id`, by link text or heading anchor."""
    return next((section for section in sections if model_id in _slugs(section)), None)


def _standard_table(section: _Section, model_id: str, url: str) -> _Table:
    """the section's Standard-tier table: the table labelled `Standard` when
    the section labels its tables, its single table otherwise. raises when a
    label names another tier with no Standard, or when two or more token
    tables stand unlabelled."""
    tables = list(_section_tables(section))
    if not tables:
        raise FetchError(f"no pricing table for {model_id} on {url}")
    labelled = [(tier, table) for tier, table in tables if tier is not None]
    if labelled:
        standard = next((table for tier, table in labelled if tier == "Standard"), None)
        if standard is None:
            raise FetchError(f"no Standard tier table for {model_id} on {url}")
        return standard
    if sum(_is_token_table(table) for _, table in tables) > 1:
        raise FetchError(f"no Standard tier table for {model_id} on {url}")
    return tables[0][1]


def _rows(table: _Table, model_id: str, url: str) -> dict[str, str]:
    """label -> paid-cell text, keyed by the row's first cell."""
    if not table.header:
        raise FetchError(f"malformed pricing table for {model_id} on {url}: no header row")
    paid_index = next(
        (index for index, cell in enumerate(table.header) if _PAID_HEADER in cell), None
    )
    if paid_index is None:
        raise FetchError(f"malformed pricing table for {model_id} on {url}: no Paid Tier column")
    priced: dict[str, str] = {}
    for row in table.rows:
        if row and row[0] and len(row) > paid_index:
            priced[row[0]] = row[paid_index]
    return priced


def _cell_value(rows: dict[str, str], prefix: str) -> str | None:
    return next((value for label, value in rows.items() if label.startswith(prefix)), None)


def _per_token(cell: str | None, model_id: str, url: str) -> float | None:
    if cell is None:
        return None
    readable, malformed = amount_scan(cell, before="$")
    if malformed:
        raise unreadable_rate_error(cell, model_id, url)
    if not readable:
        return None
    first = readable[0]
    # `index` finds the exact "$<amount>" run, so a stray "$" earlier in the
    # cell cannot skew where the first amount ends
    end = cell.index("$" + first) + 1 + len(first)
    if cell[end:].lstrip().startswith("per "):
        return None  # a per-image/per-unit rate, not a per-token one
    return float(first.replace(",", ""))


def _long_tier(cell: str | None, axis: str, model_id: str, url: str) -> tuple[int, float] | None:
    """(threshold, per-1M amount) of the cell's `> N` long tier, or None.

    a cell holding a `> N` marker prices only when its whole whitespace-folded
    text is the page's tier shape: `$A, prompts <= Nk tokens $B, prompts >
    Nk`, the same N twice and `tokens` optional after the second, plus in the
    cache row an optional trailing `$C / 1,000,000 tokens per hour (storage
    price)`. any other text in such a cell raises: pairing an unmodeled amount
    with the tier would price the wrong tier. a cell without the marker
    contributes nothing.
    """
    if cell is None:
        return None
    if _LONG_TIER_RE.search(cell) is None:
        return None
    folded = " ".join(cell.split())
    shape = _TIERED_CACHE_CELL_RE if axis == "cache_read" else _TIERED_CELL_RE
    match = shape.fullmatch(folded)
    if match is None or int(match.group("n1")) != int(match.group("n2")):
        raise FetchError(
            f"model {model_id!r}: tiered cell does not match the page's tier shape"
            f" on {url}: {cell!r}"
        )
    readable, malformed = amount_scan(cell, before="$")
    if malformed or not readable:
        raise unreadable_rate_error(cell, model_id, url)
    return int(match.group("n2")) * 1_000, float(match.group("long").replace(",", ""))


def _window_rates(
    input_cell: str | None,
    output_cell: str | None,
    cache_cell: str | None,
    model_id: str,
    url: str,
) -> tuple[dict[str, object], ...]:
    """the model's long-context tier as window_rates, () when no cell has one.

    each cell's `> N` tier contributes its per-1M amount under its axis key;
    the cells of one model describe one tier, so they must agree on the
    threshold (a single override carries one min_tokens). a cell without the
    marker contributes no key.
    """
    tiers: dict[str, tuple[int, float]] = {}
    for axis, cell in (
        ("input", input_cell),
        ("output", output_cell),
        ("cache_read", cache_cell),
    ):
        tier = _long_tier(cell, axis, model_id, url)
        if tier is not None:
            tiers[axis] = tier
    if not tiers:
        return ()
    thresholds = {threshold for threshold, _ in tiers.values()}
    if len(thresholds) > 1:
        raise FetchError(
            f"model {model_id!r}: long-context tiers disagree on threshold:"
            f" {sorted(thresholds)} on {url}"
        )
    entry: dict[str, object] = {"min_tokens": next(iter(thresholds))}
    for axis in ("input", "output", "cache_read"):
        if axis in tiers:
            entry[f"{axis}_mtok"] = tiers[axis][1]
    return (entry,)


def _context_window(section: _Section) -> int:
    """the context window the section's prose names, 0 when none."""
    match = _CONTEXT_WINDOW_RE.search(_section_prose(section))
    if match is None:
        return 0
    value = float(match.group(1).replace(",", ""))
    scale = 1_000 if match.group(2) in ("k", "K") else 1_000_000
    return int(value * scale)


def scrape(cfg: ProviderCfg, model_id: str) -> Pricing | None:
    sections = _sections(fetch_text(cfg.scraper_url))
    section = _find_section(sections, model_id)
    if section is None:
        return None
    rows = _rows(_standard_table(section, model_id, cfg.scraper_url), model_id, cfg.scraper_url)
    # an unpriced cell returns early below, so every tiered cell is read first
    for axis, prefix in (
        ("input", "Input price"),
        ("input", "Text input price"),
        ("output", "Output price"),
        ("cache_read", "Context caching price"),
    ):
        _long_tier(_cell_value(rows, prefix), axis, model_id, cfg.scraper_url)
    input_cell = _cell_value(rows, "Input price")
    input_cost = _per_token(input_cell, model_id, cfg.scraper_url)
    if input_cost is None:
        input_cell = _cell_value(rows, "Text input price")
        input_cost = _per_token(input_cell, model_id, cfg.scraper_url)
    if input_cost is None:
        return None
    output_cell = _cell_value(rows, "Output price")
    output_cost = _per_token(output_cell, model_id, cfg.scraper_url)
    if output_cost is None and not any(label.startswith("Output price") for label in rows):
        output_cost = 0.0
    if output_cost is None:
        return None
    cache_cell = rows.get("Context caching price")
    cache_read = _per_token(cache_cell, model_id, cfg.scraper_url)
    return Pricing(
        input_cost_per_token=input_cost / 1e6,
        output_cost_per_token=output_cost / 1e6,
        mode="chat",
        max_tokens_in=_context_window(section),
        cache_read_cost_per_token=cache_read / 1e6 if cache_read is not None else None,
        window_rates=_window_rates(input_cell, output_cell, cache_cell, model_id, cfg.scraper_url),
    )
