"""detect text-generation model ids from Alibaba's Model Studio CN page.

reads https://help.aliyun.com/zh/model-studio/text-generation-model/ (static
html). every table has a header row whose first cell is the `模型 ID` column
label; each data row's first cell carries one or more model ids. the
detector takes the whitespace tokens of the first cell matching
`^[a-z0-9][a-z0-9.-]*$` case-insensitively and returns them case-preserved
(third-party names like `MiniMax-M3` keep their page spelling). the page
mixes recommended and third-party models; litellm's dashscope namespace
tracks them all. resold first-party ids (models dashscope carries that
another watched source owns) are excluded here, so a dashscope copy never
shadows the owning source's row in a first-match-wins consumer. dedupe
preserves page order.

the CN page lists one official version per model, never its preview names
or dated snapshots, so it seeds candidates but cannot settle absence:
`detect_priced` reads the scraper's international pricing page instead and
returns every id whose International-scope row the scraper prices or
refuses (see `international_rows` for the table shape, and `read_row_price`
for the shared cell rule).
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from decimal import Decimal
from typing import NamedTuple

from bs4 import BeautifulSoup, Tag

from ai_pricelog.config import ProviderCfg
from ai_pricelog.web import (
    FetchError,
    amount_scan,
    extract_tables,
    fetch_soup,
    header_grid,
    own_cells,
    own_table_rows,
    unreadable_rate_error,
)

_ID_RE = re.compile(r"^[a-z0-9][a-z0-9.-]*$", re.IGNORECASE)

# dashscope resells these ids; the owning source (deepseek / zai / moonshot)
# is the authoritative price, so the resold copy stays out of the store.
_RESOLD_IDS = frozenset(
    {
        "deepseek-v3.2",
        "deepseek-v4-flash",
        "deepseek-v4-pro",
        "glm-5.1",
        "glm-5.2",
        "kimi-k2.7-code",
    }
)

# the price columns carry one of these labels (the page renamed `Input price`
# to `Input unit price` by 2026-11-18); a label matches by prefix, so the
# `(per 1 million tokens)` tail may change freely
_INPUT_LABELS = ("Input price", "Input unit price")
_OUTPUT_LABELS = ("Output price", "Output unit price")
_RANGE_LABEL = "Input token"
# the forms a token-range cell takes: `0<Token≤256K`, `256K<Token≤1M`,
# `No tiered pricing`, `flat-rate pricing`
_RANGE_CELL_RE = re.compile(r"Token\s*[<≤]|^No tiered pricing$|^flat-rate pricing$")


class InternationalRow(NamedTuple):
    """one International-scope data row of a pricing table, cells aligned.

    `table` is the pricing table element the row sits in, so a caller can read
    that table's own section note.
    """

    model_id: str
    input_cell: str
    output_cell: str
    table: Tag


def _column(header: list[str], labels: tuple[str, ...]) -> int | None:
    for index, cell in enumerate(header):
        if cell.startswith(labels):
            return index
    return None


def _offset(cells: list[str], range_idx: int | None) -> int:
    """how far a row's cells sit from the header grid.

    some rows omit a grid cell (measured 2026-11-18: the International
    `qwen3.5-flash-2026-02-23` row has no `Pattern` cell and pads an empty
    cell at its end instead), so every later cell sits one position early.
    the token-range cell has a form no other column carries, so its position
    anchors the row.
    """
    if range_idx is None:
        return 0
    for index, cell in enumerate(cells[2:], start=2):
        if _RANGE_CELL_RE.search(cell):
            return index - range_idx
    return 0


def international_rows(soup: BeautifulSoup, url: str) -> Iterator[InternationalRow]:
    """every International-scope data row of the page's pricing tables.

    a pricing table starts with a `Model ID` header cell; its price columns
    are the header cells whose label starts with an `_INPUT_LABELS` /
    `_OUTPUT_LABELS` entry. a multi-column span (the header cell carries a
    colspan, the omni tables split input into text/audio/image and output
    into three modes) expands into one grid position per sub-column; the
    first input position is the text-input rate and the first output
    position the text-output rate (the base rates). a sub-header row names
    the sub-columns and carries no scope cell, so the scope test skips it.
    the row's model id is the first whitespace token of its first cell (the
    rest is a note, and may name another id: `qwen3.7-plus Current
    capabilities are equivalent to qwen3.7-plus-2026-05-26`); tiered
    continuation rows (`256K<Token<=1M`) carry no scope cell and are skipped.
    the `Deployment scope` cell must contain `International`: rows scoped to
    Chinese mainland / Global / Japan / US are skipped. a row too short for
    its aligned price cells is skipped: a later table may carry the same id
    with full columns. a page with no pricing table is a page-shape break.
    """
    tables = [table for table in soup.find_all("table") if table.find_parent("table") is None]
    found_pricing_table = False
    for table in tables:
        rows = list(own_table_rows(table))
        if not rows:
            continue
        grid = header_grid(rows[0])
        if not grid or not grid[0].startswith("Model ID"):
            continue
        found_pricing_table = True
        input_idx = _column(grid, _INPUT_LABELS)
        output_idx = _column(grid, _OUTPUT_LABELS)
        if input_idx is None or output_idx is None:
            continue
        range_idx = _column(grid, (_RANGE_LABEL,))
        for row in rows[1:]:
            cells = [cell.get_text(" ", strip=True) for cell in own_cells(row)]
            if not cells or not cells[0]:
                continue
            if len(cells) <= 1 or "International" not in cells[1]:
                continue
            shift = _offset(cells, range_idx)
            input_at, output_at = input_idx + shift, output_idx + shift
            if min(input_at, output_at) < 2 or len(cells) <= max(input_at, output_at):
                continue
            yield InternationalRow(cells[0].split()[0], cells[input_at], cells[output_at], table)
    if not found_pricing_table:
        raise FetchError(f"no pricing tables found on {url}")


def detect(cfg: ProviderCfg) -> list[str]:
    tables = extract_tables(fetch_soup(cfg.detector_url))
    if not tables:
        raise FetchError(f"no tables found on {cfg.detector_url}")
    ids: list[str] = []
    seen: set[str] = set()
    for table in tables:
        for row in table[1:]:
            if not row or not row[0]:
                continue
            for token in row[0].split():
                if _ID_RE.fullmatch(token) and token not in _RESOLD_IDS and token not in seen:
                    seen.add(token)
                    ids.append(token)
    if not ids:
        raise FetchError(f"no model ids matched on {cfg.detector_url}")
    return ids


def cell_amounts(cell: str) -> tuple[list[str], bool]:
    """the cell's amount numbers in either currency form the page prints.

    the chat rows print `$0.15` and the audio rows `0.15 USD/million tokens`;
    both scans run on every cell, so a cell carrying both forms reads every
    amount, the same value printed in both included. the second result is
    True when either scan meets an amount-shaped token it cannot read.
    """
    amounts, malformed = amount_scan(cell, before="$")
    suffix, suffix_malformed = amount_scan(cell, after=" USD")
    return amounts + suffix, malformed or suffix_malformed


# a percent token is an `NN% off` or `NN% discount` marker: every `%` in a
# priced cell starts such a token, and the token starts behind neither an
# amount's digit, separator or `$`, nor a number one space back. `discount`
# is a whole word in ascii letters (a case-insensitive match would take a
# dotless i too), while `off` keeps the earlier prefix reading so a word
# starting with `off` (`20% offer`) stays a marker
_DISCOUNT_TOKEN = r"(\d[\d,]*(?:\.\d+)?)\s*%\s*(off|(?a:discount)\b)"
_DISCOUNT_RE = re.compile(r"(?<![\d.,$])(?<![\d.,]\s)" + _DISCOUNT_TOKEN, re.IGNORECASE)
# the marker token without the start look-behind: the cache-axis guard
# matches this form, so a marker behind a number one space back
# (`Tier 2 20% off cache hit`) still raises
_DISCOUNT_MARKER_RE = re.compile(_DISCOUNT_TOKEN, re.IGNORECASE)
# the `NN% discount` marker reads only the shape the page prints: one list
# label, one `$` amount, one percent with no comma and no other word than the
# time-limit phrase (`limited-time`, `for a limited time`)
_DISCOUNT_CELL_RE = re.compile(
    r"(?:Original|List price)\s*\$[0-9][0-9,]*(?:\.[0-9]+)?\s*"
    r"(?:\(\s*(?:limited-time\s+)?\d+(?:\.\d+)?\s*%\s*discount"
    r"(?:\s+for a limited time)?\s*\)"
    r"|(?:limited-time\s+)?\d+(?:\.\d+)?\s*%\s*discount"
    r"(?:\s+for a limited time)?)",
    re.IGNORECASE | re.ASCII,
)
_LIST_LABEL_RE = re.compile(r"Original|List price", re.IGNORECASE)
_LIST_AMOUNT_RE = re.compile(
    r"(?:Original|List price)\s*\$([0-9][0-9,]*(?:\.[0-9]+)?)", re.IGNORECASE
)
# a non-peak cell carrying a discount marker is checked for the cache axis
# before its amounts are read, whatever its amount count: the axis counts
# wherever its `cach` stem appears, in any case and inside a longer word, and
# leaves the charged rate unknown; a peak cell takes the schedule path
# first, which reads its amounts, and never reaches this grammar from
# `scrape`, since `_scheduled_amounts` raises unless it is the exact pair
_SECOND_AXIS_RE = re.compile(r"cach", re.IGNORECASE)
# a peak cell labels its two `$` amounts; the look-behind keeps `Off-peak` from
# reading as a `Peak` label
_PEAK_AMOUNT_RE = re.compile(r"(?<![-\w])Peak\s*\$([0-9][0-9,]*(?:\.[0-9]+)?)", re.IGNORECASE)
_OFF_PEAK_AMOUNT_RE = re.compile(r"\bOff-peak\s*\$([0-9][0-9,]*(?:\.[0-9]+)?)", re.IGNORECASE)
# any `peak` in a cell starts the schedule check, so a cell spelling the pair
# any other way (`Peaks`, `Offpeak`, a glued label) raises instead of reading
# one amount as the all-day rate
_SCHEDULE_LABEL_RE = re.compile(r"peak", re.IGNORECASE)


def _rate_in_force(cell: str, model_id: str, url: str) -> float | None:
    """the cell's charged per-1M amount, or None when the cell carries no
    amount and no refusal: a marked cache cell without an amount raises."""
    # a cell may print runs of whitespace; the marker's look-behind measures
    # one space, so fold them before counting the tokens
    probe = " ".join(cell.split())
    # a non-peak cell carrying an `NN% off` or `NN% discount` marker is
    # checked for the cache axis before its amounts are read: the `cach` stem,
    # in any case and inside any word, leaves the charged rate unknown
    # whatever the cell's amount count; a peak cell takes the schedule path
    # first, which reads its amounts
    if _DISCOUNT_MARKER_RE.search(probe) and _SECOND_AXIS_RE.search(cell):
        raise unreadable_rate_error(cell, model_id, url)
    amounts, malformed = cell_amounts(cell)
    if malformed:
        raise unreadable_rate_error(cell, model_id, url)
    if not amounts:
        return None
    values = [Decimal(amount.replace(",", "")) for amount in amounts]
    list_values = [Decimal(text.replace(",", "")) for text in _LIST_AMOUNT_RE.findall(cell)]
    labelled = _LIST_LABEL_RE.search(cell) is not None
    markers = _DISCOUNT_RE.findall(probe)
    if probe.count("%") != len(markers):
        raise unreadable_rate_error(cell, model_id, url)
    discount_marked = any(word.lower() == "discount" for _, word in markers)
    if discount_marked and _DISCOUNT_CELL_RE.fullmatch(probe) is None:
        raise unreadable_rate_error(cell, model_id, url)
    discounts = {percent for percent, _ in markers}
    if not discounts:
        # the label says the amount is not what the page charges, and no
        # marker gives the discount
        if labelled:
            raise unreadable_rate_error(cell, model_id, url)
        return float(values[0])
    if len(discounts) > 1:
        raise FetchError(f"promo cell {cell!r} names more than one rate for {model_id} on {url}")
    if len(values) == 2:
        if not list_values:
            # no list label or a label that places no amount: neither amount
            # is known to be the charged one
            raise unreadable_rate_error(cell, model_id, url)
        if len(set(list_values)) > 1 or list_values[0] not in values:
            raise unreadable_rate_error(cell, model_id, url)
        others = [value for value in values if value != list_values[0]]
        if not others:
            raise unreadable_rate_error(cell, model_id, url)
        return float(others[-1])
    percent = Decimal(discounts.pop().replace(",", ""))
    if len(values) == 1 and list_values == values and percent <= 100:
        return float(values[0] * (100 - percent) / 100)
    raise unreadable_rate_error(cell, model_id, url)


def _scheduled_amounts(cell: str, model_id: str, url: str) -> tuple[float, float] | None:
    """the cell's (off-peak, peak) per-1M amounts; None when it names no peak rate.

    any cell containing `peak` starts the check; one that does not spell the
    exact pair is a page-shape break rather than a plain or promo price. one
    labelled amount without the other, a discount or list marker, a third
    amount, or an amount the grammar cannot read is a page-shape break too.
    """
    if _SCHEDULE_LABEL_RE.search(cell) is None:
        return None
    peak_amounts = _PEAK_AMOUNT_RE.findall(cell)
    off_peak_amounts = _OFF_PEAK_AMOUNT_RE.findall(cell)
    amounts, malformed = cell_amounts(cell)
    if (
        malformed
        or "%" in cell
        or _LIST_LABEL_RE.search(cell) is not None
        or len(peak_amounts) != 1
        or len(off_peak_amounts) != 1
        or len(amounts) != 2
    ):
        raise unreadable_rate_error(cell, model_id, url)
    return float(Decimal(off_peak_amounts[0].replace(",", ""))), float(
        Decimal(peak_amounts[0].replace(",", ""))
    )


class PriceRow(NamedTuple):
    """the scraper's reading of one International row's two price cells.

    `input_schedule` and `output_schedule` hold a peak cell's (off-peak,
    peak) pair; `input_amount` and `output_amount` hold a plain cell's
    per-1M rate, or None when the cell carries no price. the schedule fields
    are both set or both None, as `read_row_price` raises on a row mixing a
    peak cell with a plain one.
    """

    input_schedule: tuple[float, float] | None
    output_schedule: tuple[float, float] | None
    input_amount: float | None
    output_amount: float | None

    @property
    def listed(self) -> bool:
        """whether the row counts as priced: both peak cells count, else
        both plain cells must carry a rate."""
        if self.input_schedule is not None:
            return True
        return self.input_amount is not None and self.output_amount is not None


def read_row_price(row: InternationalRow, url: str) -> PriceRow:
    """the scraper's reading of the row's two price cells: its peak pairs or
    its plain rates.

    raises FetchError on a cell the grammar refuses and on a row that mixes
    a peak cell with a plain one, the same refusals `scrape` raises. the
    detector counts every row this call refuses as listed, so the detector
    and the scraper share one cell rule.
    """
    input_schedule = _scheduled_amounts(row.input_cell, row.model_id, url)
    output_schedule = _scheduled_amounts(row.output_cell, row.model_id, url)
    if (input_schedule is None) != (output_schedule is None):
        raise FetchError(
            f"mixed peak and off-peak cells for {row.model_id} on {url}:"
            f" input {row.input_cell!r}, output {row.output_cell!r};"
            " fix: re-verify the pricing table"
        )
    if input_schedule is not None and output_schedule is not None:
        return PriceRow(input_schedule, output_schedule, None, None)
    return PriceRow(
        None,
        None,
        _rate_in_force(row.input_cell, row.model_id, url),
        _rate_in_force(row.output_cell, row.model_id, url),
    )


def detect_priced(cfg: ProviderCfg) -> list[str]:
    """ids the international pricing page prices: the priced set.

    absence keys on this set. a row counts when the scraper refuses it (a
    cell whose price or marker the grammar rejects raises, and a row mixing
    a peak cell with a plain one raises the same way), when both cells name
    a peak rate, or when both cells carry a plain amount in either currency
    form. a row whose cells both hold no price and no refusal does not
    count, and neither does one plain amount beside an empty cell. the
    detector and the scraper read the row through `read_row_price`, so a
    refused cell is never counted absent. a page that prices no id raises,
    so a page redesign skips the absence counters instead of counting every
    stored id absent.
    """
    ids: list[str] = []
    seen: set[str] = set()
    for row in international_rows(fetch_soup(cfg.scraper_url), cfg.scraper_url):
        if (
            not _ID_RE.fullmatch(row.model_id)
            or row.model_id in _RESOLD_IDS
            or row.model_id in seen
        ):
            continue
        try:
            row_price = read_row_price(row, cfg.scraper_url)
        except FetchError:
            listed = True
        else:
            listed = row_price.listed
        if listed:
            seen.add(row.model_id)
            ids.append(row.model_id)
    if not ids:
        raise FetchError(f"no priced International rows on {cfg.scraper_url}")
    return ids
