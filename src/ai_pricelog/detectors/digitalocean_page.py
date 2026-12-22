"""detect digitalocean serverless model ids on the docs pricing page.

the page (https://docs.digitalocean.com/products/inference/details/pricing/)
serves the per-model tables statically, one per provider group. the
token-priced tables carry the header Model | Serverless Inference, or
Provider | Model | Serverless Inference for provider-hosted models,
matched by folded-cell prefix (case, whitespace, &/and folded): the live
header appends "USD per 1M tokens unless noted" since 2026-09-15. a row
is in scope when its Serverless Inference cell holds a
span.gen-ai-pricing-matrix (role=table): a header row naming the columns
(Processing mode, Prompt length, Input, Output, Cache write (5m), Cache
write (1h), Cache read) plus one data row per processing mode. the fal
and digitalocean-hosted image/audio/video rows (per megapixel, per
compute second, per video, per image, per character) carry no matrix and
are skipped; matrix-carrying image models (the gpt-image rows) are
skipped by name. ids are the model name taken from its link when present
("MiniMax M2.5 (Public Preview)" -> "minimax-m2.5"), normalized to the
index spelling: lowercase, runs of non-alphanumerics (dots kept) ->
dashes; a name or mode that does not fit the stored id charset (a mode
label normalizing to nothing included) is skipped with a warning
(additive drift, plan #22). a non-Standard processing mode row prices
its own stored id, the base id with the mode's slug appended ("Fast
Mode" -> "claude-opus-5-fast-mode", "Flex Mode" -> "gpt-5-flex-mode").
a discounted model prints as two rows of one matrix: a list price row
with struck-through rates (Processing mode "Standard, list price") and
a discounted price row with the rate charged ("Standard, discounted
price"). both rows name the mode's own id, the base id for Standard and
the slugged id for any other mode ("Fast Mode, list price" ->
"claude-opus-5-fast-mode"), emitted once. a list price row without a
discounted price row of the same mode and prompt length beside it is a
shape break (FetchError) naming the model. a rate cell struck through
on a row not labelled as a list price is a shape break naming the
model, never a price. a Processing mode cell with any other comma
suffix, or a mode text still naming a price kind after the split
because the separator is not an ASCII comma, is a shape break
(FetchError) naming the model and the cell, never an id. page order
across tables, deduped. a page with no such table, or with no ids, is a
parse failure (FetchError).
"""

from __future__ import annotations

import logging
import re
from typing import NamedTuple

from bs4 import BeautifulSoup, Tag

from ai_pricelog.config import ProviderCfg
from ai_pricelog.web import FetchError, fetch_soup, fold_heading, header_labels, own_rows

log = logging.getLogger(__name__)

_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9._/-]*$")
_IMAGE_MODEL_RE = re.compile(r"\bimage\b", re.IGNORECASE)
_MODEL_HEADERS = (
    ("model", "serverless inference"),
    ("provider", "model", "serverless inference"),
)
_FOLDED_MODEL_HEADERS = tuple(
    tuple(fold_heading(cell) for cell in headers) for headers in _MODEL_HEADERS
)
_MATRIX_CLASS = "gen-ai-pricing-matrix"
_MODE_LABEL = "processing mode"
_PROMPT_LENGTH_LABEL = "prompt length"
_PRICE_KIND_LIST = "list price"
_PRICE_KIND_DISCOUNTED = "discounted price"
_PRICE_KINDS = frozenset({_PRICE_KIND_LIST, _PRICE_KIND_DISCOUNTED})
_STRUCK_TAGS = ("del", "s", "strike")


class _MatrixRow(NamedTuple):
    """one matrix data row: folded cell texts and its struck rate-cell texts."""

    cells: tuple[str, ...]
    struck: tuple[str, ...]


def _model_tables(soup: BeautifulSoup) -> list[tuple[Tag, int]]:
    """top-level per-model serverless tables as (table, model column)."""
    tables: list[tuple[Tag, int]] = []
    for table in soup.find_all("table"):
        if table.find_parent("table") is not None:
            continue
        headers = header_labels(table)
        for pinned in _FOLDED_MODEL_HEADERS:
            if len(headers) == len(pinned) and all(
                cell.startswith(pin) for cell, pin in zip(headers, pinned, strict=True)
            ):
                tables.append((table, len(pinned) - 2))
                break
    return tables


def _table_rows(table: Tag) -> list[list[Tag]]:
    """the table's own body rows as td cell lists (web.own_rows)."""
    return [row.find_all("td", recursive=False) for row in own_rows(table)]


def _model_name(cell: Tag) -> str:
    link = cell.find("a")
    return link.get_text(" ", strip=True) if link else cell.get_text(" ", strip=True)


def _normalize_id(name: str) -> str:
    return re.sub(r"[^a-z0-9.]+", "-", name.lower()).strip("-")


def _split_mode(cell: str, model: str, url: str) -> tuple[str, str | None]:
    """split a Processing mode cell into (mode text, price kind).

    a discounted model prints as two rows of one matrix: "Standard, list
    price" carries the struck-through rates and "Standard, discounted
    price" the rate charged, or the same pair beside any other mode label.
    a cell without a comma is a plain mode row (kind None); any other
    comma suffix is a shape break, never an id or a price. a mode text
    that still names a price kind after the split (a separator that is
    not an ASCII comma) is a shape break naming the model and the cell.
    """
    mode, sep, suffix = cell.partition(",")
    if sep:
        kind = fold_heading(suffix)
        if kind not in _PRICE_KINDS:
            raise FetchError(f"unknown price kind in processing mode {cell!r} for {model} on {url}")
        mode = mode.strip()
    else:
        kind = None
    folded = fold_heading(mode)
    if any(price_kind in folded for price_kind in _PRICE_KINDS):
        raise FetchError(
            f"price kind in processing mode {cell!r} without a comma for {model} on {url}"
        )
    return mode, kind


def _mode_rows(
    data_rows: list[_MatrixRow],
    mode_col: int,
    model: str,
    url: str,
) -> list[tuple[str, str | None, tuple[str, ...]]]:
    """matrix rows as (mode slug, price kind, cells), page order.

    a struck-through rate cell on a row not labelled as a list price is a
    shape break: the price in force there is unknown, never the struck
    amount.
    """
    rows: list[tuple[str, str | None, tuple[str, ...]]] = []
    for row in data_rows:
        mode, kind = _split_mode(row.cells[mode_col], model, url)
        if kind != _PRICE_KIND_LIST and row.struck:
            raise FetchError(
                f"struck-through rate cell {row.struck[0]!r} in processing mode "
                f"{row.cells[mode_col]!r} for {model} on {url}"
            )
        rows.append((_normalize_id(mode), kind, row.cells))
    return rows


def _prompt_key(labels: tuple[str, ...], row: tuple[str, ...]) -> str:
    """the row's prompt length folded for list/discounted row pairing."""
    try:
        prompt = row[labels.index(_PROMPT_LENGTH_LABEL)]
    except ValueError:
        return ""
    return fold_heading(prompt)


def _check_list_price_pairs(
    labels: tuple[str, ...],
    rows: list[tuple[str, str | None, tuple[str, ...]]],
    model: str,
    url: str,
) -> None:
    """every list price row pairs with a discounted price row of the same mode and prompt length.

    a struck-through list price without a discounted row beside it leaves
    the price in force unknown: a shape break naming the model.
    """
    discounted = {
        (slug, _prompt_key(labels, row))
        for slug, kind, row in rows
        if kind == _PRICE_KIND_DISCOUNTED
    }
    for slug, kind, row in rows:
        if kind != _PRICE_KIND_LIST:
            continue
        prompt = _prompt_key(labels, row)
        if (slug, prompt) not in discounted:
            model_id = model if slug in ("", "standard") else f"{model}-{slug}"
            raise FetchError(
                f"list price row for {slug} at {prompt!r} of {model_id} "
                f"has no discounted price row on {url}"
            )


def _priced_rows(soup: BeautifulSoup, url: str) -> list[tuple[str, Tag]]:
    """(normalized model name, pricing matrix) per in-scope row, page order.

    a row without a pricing matrix is not token-priced and is out of scope; a
    page without any per-model serverless table is a parse failure.
    """
    tables = _model_tables(soup)
    if not tables:
        raise FetchError(f"no per-model serverless pricing table on {url}")
    rows: list[tuple[str, Tag]] = []
    for table, model_col in tables:
        for cells in _table_rows(table):
            if len(cells) <= model_col + 1:
                continue
            matrix = cells[model_col + 1].find("span", class_=_MATRIX_CLASS)
            if matrix is None:
                continue
            name = _model_name(cells[model_col])
            if _IMAGE_MODEL_RE.search(name):
                continue
            rows.append((_normalize_id(name), matrix))
    return rows


def _rate_column(label: str) -> bool:
    """whether a folded column label is a rate column (input, output, cache)."""
    return label in ("input", "output") or label.startswith("cache ")


def _matrix_rows(matrix: Tag, url: str) -> tuple[tuple[str, ...], list[_MatrixRow]]:
    """a pricing matrix as (folded column labels, data rows).

    a row whose cell count does not match the header is a shape break; an
    empty matrix (header with no data rows) is a shape break too.
    """
    header = matrix.find("span", class_="gen-ai-pricing-matrix-header")
    if header is None:
        raise FetchError(f"pricing matrix without a header row on {url}")
    labels = tuple(
        fold_heading(cell.get_text(" ", strip=True))
        for cell in header.find_all("span", recursive=False)
    )
    data_rows: list[_MatrixRow] = []
    for row in matrix.find_all("span", class_="gen-ai-pricing-matrix-row"):
        if "gen-ai-pricing-matrix-header" in (row.get("class") or []):
            continue
        row_cells = row.find_all("span", recursive=False)
        cells = tuple(cell.get_text(" ", strip=True) for cell in row_cells)
        if len(cells) != len(labels):
            raise FetchError(
                f"pricing matrix row with {len(cells)} cells against {len(labels)} columns on {url}"
            )
        struck = tuple(
            text
            for label, cell, text in zip(labels, row_cells, cells, strict=True)
            if _rate_column(label) and cell.find(_STRUCK_TAGS) is not None
        )
        data_rows.append(_MatrixRow(cells, struck))
    if not data_rows:
        raise FetchError(f"pricing matrix with no data rows on {url}")
    return labels, data_rows


def _column_index(labels: tuple[str, ...], label: str, url: str) -> int:
    try:
        return labels.index(label)
    except ValueError:
        raise FetchError(f"pricing matrix without a {label!r} column on {url}") from None


def detect(cfg: ProviderCfg) -> list[str]:
    """current model ids, page order; mode rows emit `<base>-<mode>` ids."""
    ids: list[str] = []
    seen: set[str] = set()
    for name, matrix in _priced_rows(fetch_soup(cfg.detector_url), cfg.detector_url):
        labels, data_rows = _matrix_rows(matrix, cfg.detector_url)
        mode_col = _column_index(labels, _MODE_LABEL, cfg.detector_url)
        rows = _mode_rows(data_rows, mode_col, name, cfg.detector_url)
        _check_list_price_pairs(labels, rows, name, cfg.detector_url)
        for slug, _kind, row in rows:
            model_id = name if slug == "standard" else f"{name}-{slug}"
            if not slug or not _ID_PATTERN.fullmatch(model_id):
                log.warning(
                    "detect skip for %s: %r outside the id charset on %s",
                    cfg.key,
                    row[mode_col],
                    cfg.detector_url,
                )
                continue
            if model_id not in seen:
                seen.add(model_id)
                ids.append(model_id)
    if not ids:
        raise FetchError(f"no model ids on {cfg.detector_url}")
    return ids
