"""scrape per-token serverless pricing from the digitalocean docs page.

same per-model tables as detection. a Serverless Inference cell is a
span.gen-ai-pricing-matrix (role=table): a header row naming the columns
(Processing mode, Prompt length, Input, Output, Cache write (5m), Cache
write (1h), Cache read) and one data row per processing mode. a
discounted model prints as two rows of one matrix: a list price row
with struck-through rates ("Standard, list price") and a discounted
price row with the rate charged ("Standard, discounted price"), or the
same pair beside any other mode label. the discounted price row is read:
the list price row is never priced (the row schema stores no list price),
and a list price row whose mode and prompt length have no discounted
price row beside it is a shape break (FetchError naming the model). a
struck-through rate cell on a row not labelled as a list price is a
shape break too, so no struck amount is ever priced. a Processing mode
cell with any other comma suffix, or a mode text still naming a price
kind without an ASCII comma, is a shape break (FetchError) too. a
discounted row follows the same base and long-context tier rules as a
plain row, at its discounted rates; list rows never emit window_rates.
the standard rate is the first Standard row carrying both an input and an
output amount (tiered models price the "<= 272K tokens" row first);
later Standard rows reading "> N tokens"/"> N" (N with a K/M scale
suffix) are long-context tiers and emit one window_rates override each:
min_tokens N plus the row's per-1M input/output and, when its Cache read
cell is priced, cache read (an N/A cell omits cache_read_mtok, so it
inherits the base rate); mode rows never emit one. when no Standard row
carries both, the first
Standard row with a priced input and an explicit rate-less output cell
(N/A, "-", empty) prices output 0.0: an input-only model bills input
tokens only, so its free output is a real zero (the litellm convention,
google's embedding rows); a matrix without an Output column at all is a
shape break, never an input-only model, and a matrix whose Standard rows
carry no priced input stays one too. the
cache-read rate is the chosen row's Cache read cell; a matrix without
the column (or with an N/A cell) carries no cache rate. the Cache write
columns are write rates the index skips (owner ruling 2026-09-18; todo
46). a mode row prices its own stored id, the base id with the mode's
slug appended, so "claude-opus-5-fast-mode" reads the Fast Mode row and
"claude-opus-5" the Standard row. a matrix whose columns lack the pinned
labels, whose chosen row carries no input amount, or whose rate cells
hold unparseable text is a page-shape break (FetchError), so a silent
misread cannot ship.

None = the model id is not among the in-scope rows (image models are out
of scope, and a mode row the page no longer carries reads absent).
FetchError = the fetch failed, the page has no per-model serverless
table, or a matched matrix carries an unexpected shape.
"""

from __future__ import annotations

import math
import re

from ai_pricelog.config import ProviderCfg
from ai_pricelog.detectors.digitalocean_page import (
    _MODE_LABEL,
    _PRICE_KIND_DISCOUNTED,
    _PRICE_KIND_LIST,
    _PROMPT_LENGTH_LABEL,
    _check_list_price_pairs,
    _column_index,
    _matrix_rows,
    _MatrixRow,
    _mode_rows,
    _normalize_id,
    _priced_rows,
    _prompt_key,
)
from ai_pricelog.pricing import Pricing
from ai_pricelog.web import FetchError, fetch_soup

_AMOUNT_RE = re.compile(r"^\$(\d+(?:\.\d+)?)$")
_NONE_CELLS = frozenset({"n/a", "-", ""})
_LONG_PROMPT_RE = re.compile(r">\s*(\d[\d,]*)\s*([KkMm])(?:\s*tokens?)?\s*")


def scrape(cfg: ProviderCfg, model_id: str) -> Pricing | None:
    requested = _normalize_id(model_id)
    for name, matrix in _priced_rows(fetch_soup(cfg.scraper_url), cfg.scraper_url):
        labels, data_rows = _matrix_rows(matrix, cfg.scraper_url)
        mode_col = _column_index(labels, _MODE_LABEL, cfg.scraper_url)
        rows = _requested_rows(data_rows, mode_col, name, requested, cfg.scraper_url)
        _check_list_price_pairs(labels, rows, name, cfg.scraper_url)
        discounted_keys = {
            (slug, _prompt_key(labels, row))
            for slug, kind, row in rows
            if kind == _PRICE_KIND_DISCOUNTED
        }
        base: tuple[float, float, float | None] | None = None
        input_only: tuple[float, float | None] | None = None
        long_tiers: list[tuple[int, float, float, float | None]] = []
        for slug, kind, row in rows:
            if kind == _PRICE_KIND_LIST:
                continue
            if kind is None and (slug, _prompt_key(labels, row)) in discounted_keys:
                continue
            input_cost, output_cost, cache_read = _row_rates(
                labels, row, requested, cfg.scraper_url
            )
            if input_cost is not None and output_cost is not None:
                if base is None:
                    base = (input_cost, output_cost, cache_read)
                elif slug == "standard":
                    threshold = _long_tier_threshold(_prompt_length(labels, row))
                    if threshold is not None:
                        long_tiers.append((threshold, input_cost, output_cost, cache_read))
                continue
            if slug != "standard":
                raise FetchError(
                    f"no per-1M input/output rates for {requested} on {cfg.scraper_url}"
                )
            if input_cost is not None and input_only is None:
                # an input-only Standard row: the page prices no output
                # (free output); a later row carrying both still wins
                input_only = (input_cost, cache_read)
        if base is not None:
            input_cost, output_cost, cache_read = base
            return Pricing(
                input_cost_per_token=input_cost / 1e6,
                output_cost_per_token=output_cost / 1e6,
                mode="chat",
                cache_read_cost_per_token=cache_read / 1e6 if cache_read is not None else None,
                window_rates=_window_rates(long_tiers),
            )
        if input_only is not None:
            input_cost, cache_read = input_only
            return Pricing(
                input_cost_per_token=input_cost / 1e6,
                output_cost_per_token=0.0,
                mode="chat",
                cache_read_cost_per_token=cache_read / 1e6 if cache_read is not None else None,
            )
        if name == requested:
            raise FetchError(f"no per-1M input/output rates for {requested} on {cfg.scraper_url}")
    return None


def _requested_rows(
    data_rows: list[_MatrixRow],
    mode_col: int,
    name: str,
    requested: str,
    url: str,
) -> list[tuple[str, str | None, tuple[str, ...]]]:
    """the matrix rows whose id is the requested model, as (mode slug, price kind, cells)."""
    rows: list[tuple[str, str | None, tuple[str, ...]]] = []
    for slug, kind, row in _mode_rows(data_rows, mode_col, name, url):
        candidate = name if slug == "standard" else f"{name}-{slug}"
        if candidate == requested:
            rows.append((slug, kind, row))
    return rows


def _row_rates(
    labels: tuple[str, ...], row: tuple[str, ...], model_id: str, url: str
) -> tuple[float | None, float | None, float | None]:
    """(input, output, cache_read) per-1M dollars from one matrix data row.

    a matrix without an Output column is a shape break, never an input-only
    model: only an explicit N/A (or blank) output cell prices output 0.0.
    """
    if "output" not in labels:
        raise FetchError(f"pricing matrix without an 'output' column on {url}")
    return (
        _cell_amount(labels, row, "input", model_id, url),
        _cell_amount(labels, row, "output", model_id, url),
        _cell_amount(labels, row, "cache read", model_id, url),
    )


def _cell_amount(
    labels: tuple[str, ...], row: tuple[str, ...], label: str, model_id: str, url: str
) -> float | None:
    """one rate cell's per-1M dollars; a missing column or an N/A cell is None.

    a cell outside the "$X" shape, or one whose amount floats to a
    non-finite value (an over-long digit run the grammar never bounds), is
    a page-shape break naming the cell."""
    try:
        text = row[labels.index(label)]
    except ValueError:
        return None
    if text.casefold() in _NONE_CELLS:
        return None
    match = _AMOUNT_RE.fullmatch(text)
    if match is None:
        raise FetchError(f"unparseable rate cell {text!r} for {model_id} on {url}")
    amount = float(match.group(1))
    if not math.isfinite(amount):
        raise FetchError(f"unparseable rate cell {text!r} for {model_id} on {url}")
    return amount


def _prompt_length(labels: tuple[str, ...], row: tuple[str, ...]) -> str | None:
    try:
        return row[labels.index(_PROMPT_LENGTH_LABEL)]
    except ValueError:
        return None


def _long_tier_threshold(cell: str | None) -> int | None:
    """the `> N` threshold of a Prompt length cell, or None when it is a base row."""
    if cell is None:
        return None
    match = _LONG_PROMPT_RE.fullmatch(cell.strip())
    if match is None:
        return None
    scale = 1_000 if match.group(2) in ("k", "K") else 1_000_000
    return int(match.group(1).replace(",", "")) * scale


def _window_rates(
    tiers: list[tuple[int, float, float, float | None]],
) -> tuple[dict[str, object], ...]:
    """window_rates overrides for the model's long-context tiers.

    one entry per tier, distinct thresholds included (the overrides list
    carries every tier); a tier whose Cache read cell is N/A omits
    cache_read_mtok (it inherits the base rate).
    """
    overrides: list[dict[str, object]] = []
    for threshold, input_cost, output_cost, cache_read in tiers:
        entry: dict[str, object] = {
            "min_tokens": threshold,
            "input_mtok": input_cost,
            "output_mtok": output_cost,
        }
        if cache_read is not None:
            entry["cache_read_mtok"] = cache_read
        overrides.append(entry)
    return tuple(overrides)
