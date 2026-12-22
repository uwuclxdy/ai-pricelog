"""detect model ids on the novita pricing page.

reads https://novita.ai/pricing (static server-rendered next.js html). each
provider section (``data-testid="pricing-provider-section"``) holds one
pricing table headed Model | Tier | Context | Input(/Mt) | Cache Write(/Mt) |
Cache Read(/Mt) | Output(/Mt) | Actions; the embeddings, search and crawl
tables sit in other sections and are out of scope. a priced chat model is a
data row whose model cell links to its detail page and carries
``data-model-id``, the canonical api id; a model cell carrying none skips its
row with a warning naming the row. columns bind to the header text, never a
position, and rows align to the header grid through rowspans: a tiered model's
model and actions cells span its own tier rows, while every other cell covers
one row and one column. a rowspan past the last row, a data-cell or header
span other than the tier shape, a row naming no model that holds a ``<th>``,
sits in the thead or carries a price cell with text but no amount (a second
header row), or a
``data-model-id`` anywhere on the page but alone in a model-column cell of a
provider table is a parse failure (FetchError). a page with no
provider section, a section table with a missing or renamed required header,
or no model ids is a parse failure (FetchError).
"""

from __future__ import annotations

import logging
import re
from functools import cache
from typing import NamedTuple

from bs4 import BeautifulSoup, Tag

from ai_pricelog.config import ProviderCfg
from ai_pricelog.web import (
    FetchError,
    amount_scan,
    fetch_soup,
    fold_heading,
    header_grid,
    own_cells,
    own_table_rows,
)

log = logging.getLogger(__name__)

_SECTION_TESTID = "pricing-provider-section"
_COLUMN_LABELS = {
    "model": "Model",
    "tier": "Tier",
    "context": "Context",
    "input": "Input(/Mt)",
    "cache_write": "Cache Write(/Mt)",
    "cache_read": "Cache Read(/Mt)",
    "output": "Output(/Mt)",
    "actions": "Actions",
}
_MAX_SPAN = 1000


class PricingTable(NamedTuple):
    """one pricing table: column index by key, and rowspan-aligned body rows."""

    columns: dict[str, int]
    rows: list[list[Tag]]


@cache
def _page(url: str) -> BeautifulSoup:
    """fetch and parse the page; cached per url so the scraper reuses this parse."""
    return fetch_soup(url)


def _span(cell: Tag, attr: str, url: str) -> int:
    """a rowspan or colspan attribute as a positive int, 1 when absent."""
    raw = cell.get(attr, "1")
    if not isinstance(raw, str) or re.fullmatch(r"[0-9]{1,4}", raw) is None:
        raise FetchError(f"unreadable {attr} {raw!r} on {url}")
    value = int(raw)
    if not 1 <= value <= _MAX_SPAN:
        raise FetchError(f"unreadable {attr} {raw!r} on {url}")
    return value


def _grid(rows: list[Tag], columns: dict[str, int], width: int, url: str) -> list[list[Tag]]:
    """the body rows aligned to the header grid, rowspan cells repeated into
    every row they cover; only a tiered model's own rowspan shape is accepted."""
    model_col = columns["model"]
    actions_col = columns["actions"]
    span_columns = {model_col, actions_col}
    grid: list[list[Tag]] = []
    spans: list[tuple[int, int, int]] = []
    carry: dict[int, tuple[Tag, int]] = {}
    previous_group: Tag | None = None
    for row in rows:
        row_group = row.find_parent(["tbody", "tfoot", "table"])
        if previous_group is not None and row_group is not previous_group and carry:
            raise FetchError(f"table rowspan runs past the last row on {url}")
        previous_group = row_group
        cells = iter(own_cells(row))
        line: list[Tag] = []
        col = 0
        cell = next(cells, None)
        while cell is not None or col in carry:
            if col in carry:
                spanned, left = carry[col]
                line.append(spanned)
                if left <= 1:
                    del carry[col]
                else:
                    carry[col] = (spanned, left - 1)
                col += 1
                continue
            rowspan = _span(cell, "rowspan", url)
            colspan = _span(cell, "colspan", url)
            if colspan != 1:
                raise FetchError(f"table cell with colspan {colspan} on {url}")
            if rowspan > 1 and col not in span_columns:
                raise FetchError(
                    f"table cell rowspan {rowspan} outside a model or actions column on {url}"
                )
            line.append(cell)
            if rowspan > 1:
                carry[col] = (cell, rowspan - 1)
                spans.append((len(grid), col, rowspan))
            col += 1
            cell = next(cells, None)
        if len(line) != width:
            raise FetchError(f"table row of {len(line)} cells against {width} headers on {url}")
        grid.append(line)
    if carry:
        raise FetchError(f"table rowspan runs past the last row on {url}")
    span_by_cell = {id(grid[start][col]): (start, rowspan) for start, col, rowspan in spans}
    for start, col, rowspan in spans:
        if col == model_col:
            cell_name, other_col, other_name = "model", actions_col, "actions"
        else:
            cell_name, other_col, other_name = "actions", model_col, "model"
        if span_by_cell.get(id(grid[start][other_col])) != (start, rowspan):
            raise FetchError(
                f"table {cell_name} cell rowspan {rowspan} without a matching"
                f" {other_name} rowspan on {url}"
            )
    return grid


def _check_model_ids(table: Tag, grid: list[list[Tag]], columns: dict[str, int], url: str) -> None:
    """every data-model-id sits alone in a model-column cell."""
    model_cell_ids = {id(row[columns["model"]]) for row in grid}
    counts: dict[int, int] = {}
    for element in table.find_all(attrs={"data-model-id": True}):
        cell = element if element.name in ("td", "th") else element.find_parent(["td", "th"])
        if cell is None or id(cell) not in model_cell_ids:
            raise FetchError(f"data-model-id outside a model cell on {url}")
        counts[id(cell)] = counts.get(id(cell), 0) + 1
    if any(count > 1 for count in counts.values()):
        raise FetchError(f"model cell with more than one data-model-id on {url}")


def _read_table(table: Tag, url: str) -> PricingTable:
    rows = list(own_table_rows(table))
    if not rows or not any(cell.name == "th" for cell in own_cells(rows[0])):
        raise FetchError(f"provider table without a header row on {url}")
    for cell in own_cells(rows[0]):
        if _span(cell, "rowspan", url) != 1:
            raise FetchError(f"provider table header cell rowspan {cell.get('rowspan')!r} on {url}")
        if _span(cell, "colspan", url) != 1:
            raise FetchError(f"provider table header cell colspan {cell.get('colspan')!r} on {url}")
    header = [fold_heading(label) for label in header_grid(rows[0])]
    columns: dict[str, int] = {}
    for key, label in _COLUMN_LABELS.items():
        folded = fold_heading(label)
        positions = [index for index, name in enumerate(header) if name == folded]
        if len(positions) != 1:
            raise FetchError(
                f"provider table header {label!r} missing, renamed or duplicated on {url}:"
                f" {header!r}"
            )
        columns[key] = positions[0]
    grid = _grid(rows[1:], columns, len(header), url)
    _check_model_ids(table, grid, columns, url)
    # the columns bind to the first header row, so a second one can rename
    # them: a row naming no model is made of body <td> cells and holds an
    # amount, a dash or nothing in each price column
    for line in grid:
        if _model_id(line[columns["model"]]) is not None:
            continue
        texts = [cell.get_text(" ", strip=True) for cell in line]
        if any(cell.name == "th" or cell.find_parent("thead") is not None for cell in line):
            raise FetchError(f"provider table with a second header row {texts!r} on {url}")
        for key in ("input", "cache_write", "cache_read", "output"):
            text = texts[columns[key]]
            if text not in ("", "-") and not amount_scan(text, before="$")[0]:
                raise FetchError(f"provider table with a second header row {texts!r} on {url}")
    return PricingTable(columns, grid)


def _section_tables(soup: BeautifulSoup, url: str) -> list[PricingTable]:
    """every provider section's pricing tables, headers validated."""
    sections = soup.find_all(attrs={"data-testid": _SECTION_TESTID})
    if not sections:
        raise FetchError(f"no provider sections on {url}")
    # a model listed where no table is read would count as absent
    for element in soup.find_all(attrs={"data-model-id": True}):
        in_section = element.find_parent(attrs={"data-testid": _SECTION_TESTID}) is not None
        if not in_section or element.find_parent("table") is None:
            raise FetchError(
                f"data-model-id {element['data-model-id']!r} outside a provider table on {url}"
            )
    tables: list[PricingTable] = []
    for section in sections:
        section_tables = [
            table for table in section.find_all("table") if table.find_parent("table") is None
        ]
        if not section_tables:
            raise FetchError(f"provider section without a pricing table on {url}")
        tables.extend(_read_table(table, url) for table in section_tables)
    return tables


def _model_id(cell: Tag) -> str | None:
    """the data-model-id carried by a model cell's link, or None without one."""
    link = cell.find("a", attrs={"data-model-id": True})
    if link is None:
        return None
    model_id = link.get("data-model-id")
    if not isinstance(model_id, str):
        return None
    model_id = model_id.strip()
    return model_id or None


def detect(cfg: ProviderCfg) -> list[str]:
    """current priced-model ids, page order, deduped."""
    soup = _page(cfg.detector_url)
    ids: list[str] = []
    seen: set[str] = set()
    row_number = 0
    for table in _section_tables(soup, cfg.detector_url):
        model_col = table.columns["model"]
        for row in table.rows:
            row_number += 1
            model_id = _model_id(row[model_col])
            if model_id is None:
                row_text = " ".join(
                    " ".join(cell.get_text(" ", strip=True) for cell in row).split()
                )
                log.warning(
                    "detect skip for %s: model cell without data-model-id on row %d %r on %s",
                    cfg.key,
                    row_number,
                    row_text,
                    cfg.detector_url,
                )
                continue
            if model_id not in seen:
                seen.add(model_id)
                ids.append(model_id)
    if not ids:
        raise FetchError(f"no model ids on {cfg.detector_url}")
    return ids
