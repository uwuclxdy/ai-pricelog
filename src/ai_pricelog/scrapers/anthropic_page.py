"""scrape claude per-token pricing from the anthropic pricing markdown twin.

same model table as detection (the header is pinned in the detector).
five rate columns read as USD per 1M tokens: Base Input -> input, 5m
Cache Writes -> the default write tier, 1h Cache Writes -> the 1h write
tier, Cache Hits & Refreshes -> cache read, Output -> output, each /1e6.
a rate cell must carry exactly one dollar amount (ASCII digits, commas
only in proper three-digit groups, an optional decimal part, and nothing
numeric glued after it); no readable amount, more than one readable
amount, one readable amount beside a malformed amount, or one past a sane
length is a page-shape break (FetchError, never ValueError). the page
carries no context window, so the max_tokens fields stay 0 (the entry
builder omits them).

a prompt-length tier (Claude Haiku 5.5) prices one model in two
model-table rows, read by the detector's `split_name`; they fold into one
id and scrape as the "up to" row's base rates plus one window_rates entry
at min_tokens N carrying the "over" row's rates, placed before any
fast-mode entries. an incomplete or inconsistent set (a lone tier row, a
mismatched N, a duplicate tier row, a tier row beside an untiered row for
the id) raises FetchError naming the model, the rows found, the untiered
count and the url; so does more than one untiered row folding into the
requested id.

the fast-mode table (folded header Model | Input | Output) prices the
request-body speed:"fast" premium: input and output are read from its
row in USD per MTok. the fast cache prices are computed, not printed:
the model table's 5m Cache Writes, 1h Cache Writes and
Cache Hits & Refreshes cells are each scaled by the fast table's Input
over the model's Base Input Tokens, because the page's sentence
"Prompt caching multipliers apply on top of fast mode pricing" (the
linked form reads "Prompt caching multipliers and the data residency
multiplier apply on top of fast mode prices") says the prompt caching
multipliers apply to fast mode; no multiplier is written into
the code, since the cache read multiple differs per model (0.025x,
0.05x, 0.1x). a fast row for a model whose base input is 0 raises
FetchError, and a model with a fast row raises FetchError when that
page sentence is missing (markup and link targets ignored), naming the
model and the missing statement. first-party only, full context,
stacking with caching and data-residency multipliers, never batch. a
model cell may join two names with " / " (the row covers both), and a
row applying to the requested id attaches the rates as a window_rates
entry keyed on the request mode. the fast table absent is additive
drift: the base Pricing still ships, with no entries and a warning. a
fast-table row whose every name yields no model id (an empty slug)
raises every scrape, naming the row; a fast name whose stem holds a
non-ASCII non-space character, or whose slug is empty or names no
model-table row, is drift, skipped with a per-name warning that carries
the provider key so the health step classes it, while the row still
applies to its matching names.

a failing model-table row raises only the scrape of the model its name's
leading shape names. a row with an empty name or a letterless stem (its
tier paren dropped) raises every scrape, unless the tier it carries pairs
with exactly one model's tier row, in which case that one model's tier
check counts the nameless row and raises its pair error. a fast row whose
name carries a prompt-length tier raises for that model, as does more
than one fast row for one model.

None = no model-table row names the requested model id. FetchError = the
fetch failed, the page carries no model pricing table, or a row that
raises for the requested model fails.
"""

from __future__ import annotations

import logging
import re
from decimal import Decimal

from ai_pricelog.config import ProviderCfg
from ai_pricelog.detectors.anthropic_page import (
    _SANE_TOKEN_LENGTH,
    TABLE_HEADER,
    _fast_name_non_ascii,
    _letterless,
    _name_id,
    _name_tier,
    _own_model_id,
    _RowError,
    check_row,
    model_table,
    split_name,
)
from ai_pricelog.pricing import Pricing
from ai_pricelog.web import (
    FetchError,
    amount_scan,
    extract_markdown_tables,
    fetch_text,
    fold_heading,
    unescape,
    unreadable_rate_error,
)

log = logging.getLogger(__name__)

_FAST_HEADER = ["Model", "Input", "Output"]
_FAST_FOLDED_HEADER = [fold_heading(cell) for cell in _FAST_HEADER]
# the two covered models share one cell, split on the literal separator
_FAST_NAME_SPLIT = " / "
_FAST_MODE = "fast"
_FAST_CACHE_POLICY_RE = re.compile(
    r"prompt caching multipliers"
    r"(?: and the data residency multiplier)?"
    r" apply on top of fast mode (?:pricing|prices)\.?",
    re.IGNORECASE,
)
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
_LIST_ITEM_RE = re.compile(r"^[*+-]\s+")
_MARKDOWN_LINK_RE = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_HTML_TAG_RE = re.compile(r"<[^>]*>")
_EMPHASIS_RE = re.compile(r"[*_`~]+")
_RATE_QUANTUM = Decimal("0.000001")


def _plain_page_blocks(text: str) -> list[str]:
    """the page's paragraphs and list items, each with markdown links
    reduced to their text, tags and emphasis marks dropped, entities
    decoded, and whitespace collapsed."""
    text = _MARKDOWN_LINK_RE.sub(r"\1", text)
    text = _HTML_TAG_RE.sub(" ", text)
    text = unescape(text)
    blocks: list[list[str]] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            blocks.append([])
            continue
        bullet = _LIST_ITEM_RE.match(stripped)
        if bullet is not None:
            blocks.append([stripped[bullet.end() :]])
        elif blocks and blocks[-1]:
            blocks[-1].append(stripped)
        else:
            blocks.append([stripped])
    folded: list[str] = []
    for block in blocks:
        plain = _EMPHASIS_RE.sub("", " ".join(block))
        if plain.strip():
            folded.append(" ".join(plain.split()))
    return folded


def _has_fast_cache_policy(text: str) -> bool:
    """whether the page prints a whole sentence stating that prompt caching
    multipliers apply on top of fast mode pricing: the printed words with
    the optional data residency clause and either pricing or prices,
    ignoring markup and link targets."""
    for block in _plain_page_blocks(text):
        for sentence in _SENTENCE_SPLIT_RE.split(block):
            if _FAST_CACHE_POLICY_RE.fullmatch(sentence):
                return True
    return False


def _scaled_rate(base: float, fast_input: float, base_input: float) -> float:
    """the base cache rate scaled by fast input over base input, rounded to
    six decimals to match the stored row."""
    scaled = Decimal(str(base)) * Decimal(str(fast_input)) / Decimal(str(base_input))
    return float(scaled.quantize(_RATE_QUANTUM))


def _amount(cell: str, model_id: str, url: str) -> float:
    """the cell's single dollar amount; no readable amount, more than one
    readable amount, one readable amount beside a malformed amount (an
    amount-shaped "$" the amount grammar cannot read), or an amount past a
    sane length is a page-shape break."""
    readable, malformed = amount_scan(cell, before="$")
    if len(readable) != 1 or malformed or len(readable[0]) > _SANE_TOKEN_LENGTH:
        raise unreadable_rate_error(cell, model_id, url)
    return float(readable[0].replace(",", ""))


def _fast_table(text: str) -> list[list[str]] | None:
    """the fast-mode table among the page's tables; None when absent.

    the folded Model | Input | Output header is what tells it from every
    other two- and three-column table the page carries; a header with no
    data rows reads as absent.
    """
    for table in extract_markdown_tables(text):
        if table and [fold_heading(cell) for cell in table[0]] == _FAST_FOLDED_HEADER:
            return table if len(table) > 2 else None
    return None


def _fast_window_rates(
    text: str,
    model_id: str,
    url: str,
    main_ids: set[str],
    key: str,
    base_row: list[str],
) -> tuple[dict[str, object], ...]:
    """the model's fast-mode window_rates entries, () when none apply.

    each fast row prices input and output from its own cells and computes
    the three cache rates from `base_row`'s own cache cells scaled by the
    fast input over the base input.
    `main_ids` is every id the model table carries, so a fast-table row
    naming an unknown model is told from a row for other known models: a
    row whose every name yields no model id at all raises every scrape,
    while a name whose stem holds a non-ASCII non-space character, or
    whose slug is empty or names no model-table row, is drift, skipped
    with a per-name warning. a row whose name carries a prompt-length tier
    raises for the model(s) its name names.
    """
    table = _fast_table(text)
    if table is None:
        log.warning("fast-mode pricing table absent for %s on %s", model_id, url)
        return ()
    entries: list[dict[str, object]] = []
    applied: list[str] = []
    for row in table[2:]:
        names = [name.strip() for name in row[0].split(_FAST_NAME_SPLIT)]
        slugs = [_name_id(name) for name in names]
        if not any(slugs):
            raise FetchError(
                f"fast-mode row {row!r} on {url} names no model, so it fails every"
                " model's scrape; fix: give the row a model name or teach the anthropic"
                " scraper this fast-table layout"
            )
        non_ascii = [_fast_name_non_ascii(name) for name in names]
        ids = ["" if bad else slug for slug, bad in zip(slugs, non_ascii, strict=True)]
        known = [slug in main_ids for slug in ids]
        applies = model_id in ids
        for name, is_known in zip(names, known, strict=True):
            if not is_known:
                log.warning(
                    "fast-mode name %r names no model in the pricing table for %s on %s",
                    name,
                    key,
                    url,
                )
        if len(row) != len(_FAST_HEADER):
            if applies:
                raise FetchError(f"row outside the fast-mode shape on {url}: {row!r}")
            continue
        if not applies:
            continue
        for name in names:
            if _name_tier(name) is not None:
                raise FetchError(
                    f"fast-mode row {row[0]!r} carries a prompt-length tier on {url}; "
                    "fix: teach the anthropic scraper fast-mode tiers"
                )
        if not _has_fast_cache_policy(text):
            raise FetchError(
                f"fast-mode cache prices for {model_id!r} on {url} need the page's"
                ' statement "Prompt caching multipliers apply on top of fast mode'
                ' pricing", and it is missing; fix: teach the anthropic scraper the'
                " page's wording"
            )
        base = _amounts(base_row, model_id, url)
        if base["input"] == 0:
            raise FetchError(
                f"fast-mode cache prices for {model_id!r} on {url} cannot be computed"
                " from a zero base input price; fix: check the model-table row"
            )
        fast_input = _amount(row[1], model_id, url)
        fast_output = _amount(row[2], model_id, url)
        applied.append(row[0])
        entry: dict[str, object] = {
            "mode": _FAST_MODE,
            "input_mtok": fast_input,
            "output_mtok": fast_output,
        }
        for axis in ("cache_read", "cache_write", "cache_write_1h"):
            if base[axis] == 0:
                # an override rate of 0 is refused by row validation; a left-out
                # rate inherits the base rate, which is 0
                continue
            entry[f"{axis}_mtok"] = _scaled_rate(base[axis], fast_input, base["input"])
        entries.append(entry)
    if len(applied) > 1:
        raise FetchError(
            f"more than one fast-mode row for {model_id!r} on {url}: {applied!r}; "
            "fix: teach the anthropic scraper which fast row prices the model"
        )
    return tuple(entries)


# model-table column index -> the pricing axis; `_pricing` and `_tier_entry`
# read the five rate columns through it, so the column map lives once
_COLUMN_AXES = {
    1: "input",
    2: "cache_write",
    3: "cache_write_1h",
    4: "cache_read",
    5: "output",
}


def _amounts(row: list[str], model_id: str, url: str) -> dict[str, float]:
    """the row's five rate cells as axis -> USD per 1M tokens."""
    return {axis: _amount(row[col], model_id, url) for col, axis in _COLUMN_AXES.items()}


def _pricing(
    row: list[str], model_id: str, url: str, window_rates: tuple[dict[str, object], ...]
) -> Pricing:
    """the base Pricing from one model-table row, with the given window_rates."""
    amounts = _amounts(row, model_id, url)
    return Pricing(
        input_cost_per_token=amounts["input"] / 1e6,
        output_cost_per_token=amounts["output"] / 1e6,
        mode="chat",
        cache_read_cost_per_token=amounts["cache_read"] / 1e6,
        cache_write_cost_per_token=amounts["cache_write"] / 1e6,
        cache_write_1h_cost_per_token=amounts["cache_write_1h"] / 1e6,
        window_rates=window_rates,
    )


def _tier_entry(row: list[str], threshold: int, model_id: str, url: str) -> dict[str, object]:
    """the over-threshold row as a window_rates entry (the xai long-context shape)."""
    amounts = _amounts(row, model_id, url)
    return {
        "min_tokens": threshold,
        "input_mtok": amounts["input"],
        "output_mtok": amounts["output"],
        "cache_read_mtok": amounts["cache_read"],
        "cache_write_mtok": amounts["cache_write"],
        "cache_write_1h_mtok": amounts["cache_write_1h"],
    }


def _tiered_rows(rows: list[list[str]], url: str) -> dict[tuple[str, int], set[str]]:
    """every (kind, threshold) a named tier row carries -> the set of model
    ids carrying it, read tolerantly so a broken row never raises here."""
    by_tier: dict[tuple[str, int], set[str]] = {}
    for row in rows:
        try:
            check_row(row, url)
            slug, tier = split_name(row[0], url)
        except FetchError:
            continue
        if tier is not None:
            by_tier.setdefault(tier, set()).add(slug)
    return by_tier


def _paired_tier_model(
    name: str, tiered: dict[tuple[str, int], set[str]]
) -> tuple[str, tuple[str, int]] | None:
    """the single (model id, tier) a letterless tier row pairs with, or None
    when none or several do or its tier is unreadable; pairing is the
    complementary kind at the same threshold."""
    try:
        tier = _name_tier(name)
    except FetchError:
        return None
    if tier is None:
        return None
    kind, threshold = tier
    paired_kind = "over" if kind == "up to" else "up to"
    siblings = tiered.get((paired_kind, threshold), ())
    if len(siblings) != 1:
        return None
    return next(iter(siblings)), tier


def scrape(cfg: ProviderCfg, model_id: str) -> Pricing | None:
    text = fetch_text(cfg.scraper_url)
    url = cfg.scraper_url
    rows = model_table(text, url)[2:]
    tiered_rows = _tiered_rows(rows, url)
    # main_ids (which the fast table reads against) holds every row that parses
    main_ids: set[str] = set()
    tiered: list[tuple[tuple[str, int], list[str], bool]] = []
    plain: list[list[str]] = []
    for row in rows:
        try:
            check_row(row, url)
            slug, tier = split_name(row[0], url)
        except FetchError as exc:
            if not row or not row[0]:
                raise FetchError(f"row outside the pricing shape on {url}: {row!r}") from None
            if _letterless(row[0]):
                if len(row) == len(TABLE_HEADER):
                    paired = _paired_tier_model(row[0], tiered_rows)
                    if paired is not None:
                        paired_id, paired_tier = paired
                        if paired_id == model_id:
                            tiered.append((paired_tier, row, False))
                        continue
                raise FetchError(f"row outside the pricing shape on {url}: {row!r}") from None
            own_id = exc.model_id if isinstance(exc, _RowError) else None
            if own_id is None:
                own_id = _own_model_id(row[0])
            if own_id == model_id:
                raise
            continue
        main_ids.add(slug)
        if slug != model_id:
            continue
        if tier is None:
            plain.append(row)
        else:
            tiered.append((tier, row, True))
    if not tiered and not plain:
        return None
    if not tiered:
        if len(plain) > 1:
            raise FetchError(
                f"more than one untiered row for {model_id!r} on {url}: "
                f"{[row[0] for row in plain]!r}; fix: teach the anthropic "
                "scraper which row prices the model"
            )
        return _pricing(
            plain[0],
            model_id,
            url,
            _fast_window_rates(text, model_id, url, main_ids, cfg.key, plain[0]),
        )
    up_to = [(tier, row) for tier, row, named in tiered if named and tier[0] == "up to"]
    over = [(tier, row) for tier, row, named in tiered if named and tier[0] == "over"]
    nameless = [row for _tier, row, named in tiered if not named]
    if nameless or not (
        len(up_to) == 1 and len(over) == 1 and up_to[0][0][1] == over[0][0][1] and not plain
    ):
        raise FetchError(
            f"prompt-length tier rows for {model_id!r} on {url} are not one "
            f"'up to N' + 'over N' pair: found {[row[0] for _, row, _ in tiered]!r} "
            f"beside {len(plain)} untiered row(s); fix: teach the anthropic scraper "
            f"the page's tier layout"
        )
    threshold = up_to[0][0][1]
    base_row = up_to[0][1]
    over_row = over[0][1]
    return _pricing(
        base_row,
        model_id,
        url,
        (_tier_entry(over_row, threshold, model_id, url),)
        + _fast_window_rates(text, model_id, url, main_ids, cfg.key, base_row),
    )
