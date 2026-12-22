"""scrape Model Studio token pricing from Alibaba's international pricing page.

reads https://www.alibabacloud.com/help/en/model-studio/model-pricing (static
html). the detector's `international_rows` walks the pricing tables (header
labels, split spans, row alignment, the International scope); the scraper
prices the first such row whose id equals the requested one and whose cells
both read an amount. an unpriced row is not a verdict: a later table may
carry the same id with real prices, and a page with no such row returns None
(no entry beats a wrong one; the pipeline retries next run).

a price cell records the rate in force. a plain cell yields its first
amount (`$`, or the `USD` suffix the audio rows print). a promo cell
carries an `NN% off` or `NN% discount` marker. an `NN% off` cell that
prints two amounts with the list label (`Original`, `List price`) on one
records the other as the charged rate (the zai and minimax precedent); an
`NN% off` cell with only the labelled list amount (`Original$0.4 (20% off
for a limited time)`, `List price $0.4 Limited-time 20% off`) records
list x (100 - NN) / 100. the `NN% discount` spelling reads only the shape
the page prints (`Original $0.4 (limited-time 20% discount)`): one list
label, one amount, one percent and no other word than the time-limit phrase
(`limited-time`, `for a limited time`); every other cell carrying an amount
and a `discount` marker raises, whether it adds a second amount, a qualifying
word, a missing list label, an `off` marker, a percent past 100 or a split
percent. `off` keeps its prefix reading: `Original $0.4 (20% offer)` reads
0.32. a second amount with no list label, or one on another priced axis
(cache, peak), names no single charged rate and raises; a cell carrying an
`NN% off` or `NN% discount` marker is checked for the cache axis before any
amount is read, and one holding its `cach` stem, in any case and inside any
word, names no charged rate whatever its amount count and raises. the
percent runs to the whole token, so `1000%` and `1,000%` are past the cap;
every `%` in a cell that carries an amount must start an `NN% off` or
`NN% discount` token, so one split across elements (`1 000%`), one glued to
its amount (`$0.420%`) and a percent followed by another word (`20% rebate`,
`20% discounted tokens`) are page-shape breaks. a list-labelled amount with
no discount marker names no charged rate; a promo cell naming two different
discounts (`Original$0.276 (limited-time 60% off for off-peak usage) 20% off
during peak hours`), two different list amounts, a list label that places no
amount, or an amount the grammar cannot read is a page-shape break
(FetchError).

a cell may print a peak amount beside an off-peak amount (`Peak $0.3
Off-peak $0.15`). the schedule is read from the row's own table section: the
notes above the tables of the DeepSeek section, never a sentence from another
section. the schedule paragraph, whole, is an optional introduction, one of
the three wordings below, and after the third wording optionally the weekend
sentence; the introduction is `Some models are billed at peak and off-peak
rates (see the peak and off-peak unit prices marked in the table below):` or
`Some models are billed by peak and off-peak pricing (see the peak and
off-peak unit prices marked in the table below):`. the three wordings are:

- `Peak hours are from 08:00 to 22:00 (UTC+8), and off-peak hours are from
  22:00 to 08:00 the next day (UTC+8)` (or the off-peak half alone);
- `Peak hours are 08:00 to 22:00 UTC+8, and off-peak hours are from 22:00
  UTC+8 to 08:00 the next day`;
- `Peak hours are 9:00–12:00 and 14:00–18:00, Monday to Friday (UTC+8); all
  other times are off-peak hours`, optionally before `Weekends (including
  makeup workdays) and Chinese public holidays are off-peak all day`.

the first wording states both halves or the off-peak half alone, and the
second states both halves; the stated halves must agree with the off-peak
half's complement, and both wordings apply every day. the third wording
states two windows that must not overlap or run backwards, and the Monday to
Friday days attach to both UTC windows; a weekday note whose window crosses
UTC midnight raises because the UTC window no longer belongs to the same
weekday. the weekend sentence is accepted only after the Monday to Friday
form. the Chinese public holiday clause has no field in the row: holidays
keep the weekday price. anything else in the schedule paragraph, any other
wording, a missing or different UTC offset form, or a third window raises
naming the model and the sentence (FetchError). every other sentence of the
section's notes that contains `peak` in any form must be one of the two
printed switch notices (`<model> switched to the peak/off-peak pricing model
at <date> <time>.` or `<model> has been switched to peak and off-peak
pricing since <time> on <date>.`, the model name, date and time free to
differ); any other sentence with `peak` in it raises naming the model and the
sentence. the without-note error is raised only for a section in which no
sentence mentions `peak`. the off-peak amount becomes the base rate and the
peak amount an override over the peak windows on the UTC clock, split into
two same-day entries where the window wraps midnight (the row contract's
`window` pair is same-day); `peak_days` holds the weekday names of a weekday
schedule. any cell that prints `peak` in any form (`Peak:`, `(peaks)`,
`Offpeak`, a hyphen-prefixed label) takes the schedule path, so a label whose
amount is not `$`, a suffix amount, a discount or list marker beside the
pair, or a peak word in promo prose raises rather than read as the all-day
rate; a row whose two cells do not both print the pair, or a section naming
more than one schedule, is a page-shape break (FetchError). USD per
1M tokens -> /1e6. the page carries no context window, so the max_tokens
fields stay 0 (the entry builder omits them).
"""

from __future__ import annotations

import re
from decimal import Decimal

from bs4 import Tag

from ai_pricelog.config import ProviderCfg
from ai_pricelog.detectors.dashscope_page import cell_amounts, international_rows
from ai_pricelog.pricing import Pricing
from ai_pricelog.web import FetchError, fetch_soup, unreadable_rate_error

# a percent token is an `NN% off` or `NN% discount` marker: every `%` in a
# priced cell starts such a token, and the token starts behind neither an
# amount's digit, separator or `$`, nor a number one space back. `discount`
# is a whole word in ascii letters (a case-insensitive match would take a
# dotless i too), while `off` keeps the earlier prefix reading so a word
# starting with `off` (`20% offer`) stays a marker
_DISCOUNT_RE = re.compile(
    r"(?<![\d.,$])(?<![\d.,]\s)(\d[\d,]*(?:\.\d+)?)\s*%\s*(off|(?a:discount)\b)",
    re.IGNORECASE,
)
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
# a cell carrying an `NN% off` or `NN% discount` marker is checked for the
# cache axis before any amount is read, whatever its amount count: the axis
# counts wherever its `cach` stem appears, in any case and inside a longer
# word, and leaves the charged rate unknown; a peak word never reaches this
# grammar from `scrape`, since `_scheduled_amounts` takes every cell that
# names one, raising unless it is the exact pair
_SECOND_AXIS_RE = re.compile(r"cach", re.IGNORECASE)
# a peak cell labels its two `$` amounts; the look-behind keeps `Off-peak` from
# reading as a `Peak` label
_PEAK_AMOUNT_RE = re.compile(r"(?<![-\w])Peak\s*\$([0-9][0-9,]*(?:\.[0-9]+)?)", re.IGNORECASE)
_OFF_PEAK_AMOUNT_RE = re.compile(r"\bOff-peak\s*\$([0-9][0-9,]*(?:\.[0-9]+)?)", re.IGNORECASE)
# any `peak` in a cell starts the schedule check, so a cell spelling the pair
# any other way (`Peaks`, `Offpeak`, a glued label) raises instead of reading
# one amount as the all-day rate
_SCHEDULE_LABEL_RE = re.compile(r"peak", re.IGNORECASE)
_SECTION_HEADINGS = ("h1", "h2", "h3")
_WEEKDAY_DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday")
_EN_DASH = "\N{EN DASH}"
_SENTENCE_END_RE = re.compile(r"(?<=[.!?])\s+")
# a sentence of the section's notes that mentions peak in any form has to be
# one of the accepted sentences
_PEAK_WORD_RE = re.compile(r"peak", re.IGNORECASE)
# the printed introduction before a schedule sentence, optional
_SCHEDULE_INTROS = (
    "Some models are billed at peak and off-peak rates"
    " (see the peak and off-peak unit prices marked in the table below):",
    "Some models are billed by peak and off-peak pricing"
    " (see the peak and off-peak unit prices marked in the table below):",
)
# the section's note callouts announce a model's switch to peak pricing; the
# model name, date and time may differ
_SWITCH_NOTICE_RES = (
    re.compile(
        r"^[A-Za-z0-9][A-Za-z0-9._-]* switched to the peak/off-peak pricing model"
        r" at \d{4}-\d{2}-\d{2} \d{1,2}:\d{2}\.?$",
        re.IGNORECASE,
    ),
    re.compile(
        r"^[A-Za-z0-9][A-Za-z0-9._-]* has been switched to peak and off-peak pricing"
        r" since \d{1,2}:\d{2} on \d{4}-\d{2}-\d{2}\.?$",
        re.IGNORECASE,
    ),
)
# first wording: `Peak hours are from 08:00 to 22:00 (UTC+8), and off-peak
# hours are from 22:00 to 08:00 the next day (UTC+8)`; the peak half is
# optional, and the two halves must agree
_FORM1_RE = re.compile(
    r"^(?:Peak hours are from (\d{1,2}):(\d{2}) to (\d{1,2}):(\d{2}) \(UTC\+(\d{1,2})\), "
    r"and )?off-peak hours are from (\d{1,2}):(\d{2}) to (\d{1,2}):(\d{2})"
    r"( the next day)? \(UTC\+(\d{1,2})\)\.?$",
    re.IGNORECASE,
)
# second wording: `Peak hours are 08:00 to 22:00 UTC+8, and off-peak hours are
# from 22:00 UTC+8 to 08:00 the next day`
_FORM2_RE = re.compile(
    r"^Peak hours are (\d{1,2}):(\d{2}) to (\d{1,2}):(\d{2}) UTC\+(\d{1,2}), "
    r"and off-peak hours are from (\d{1,2}):(\d{2}) UTC\+(\d{1,2}) to "
    r"(\d{1,2}):(\d{2})( the next day)?\.?$",
    re.IGNORECASE,
)
# third wording: `Peak hours are 9:00–12:00 and 14:00–18:00, Monday to Friday
# (UTC+8); all other times are off-peak hours`
_FORM3_RE = re.compile(
    r"^Peak hours are (\d{1,2}):(\d{2})"
    + re.escape(_EN_DASH)
    + r"(\d{1,2}):(\d{2}) and (\d{1,2}):(\d{2})"
    + re.escape(_EN_DASH)
    + r"(\d{1,2}):(\d{2}), Monday to Friday \(UTC\+(\d{1,2})\);"
    r" all other times are off-peak hours\.?$",
    re.IGNORECASE,
)
_WEEKEND_RULE_SENTENCE = (
    "Weekends (including makeup workdays) and Chinese public holidays are off-peak all day."
)
_DAY_MINUTES = 24 * 60


def _rate_in_force(cell: str, model_id: str, url: str) -> float | None:
    """the cell's charged per-1M amount; None when the cell holds no amount."""
    # a cell may print runs of whitespace; the marker's look-behind measures
    # one space, so fold them before counting the tokens
    probe = " ".join(cell.split())
    # a cell carrying an `NN% off` or `NN% discount` marker is checked for
    # the cache axis before any amount is read: the `cach` stem, in any case
    # and inside any word, leaves the charged rate unknown whatever the cell's
    # amount count
    if _DISCOUNT_RE.search(probe) and _SECOND_AXIS_RE.search(cell):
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


def _note_error(detail: str, sentence: str, model_id: str, url: str) -> FetchError:
    return FetchError(
        f"{detail} {sentence!r} for {model_id} on {url};"
        " fix: re-verify the pricing page's schedule note"
    )


def _section_note_paragraphs(table: Tag) -> list[str]:
    """the note paragraphs of the table's own section, nearest first."""
    texts: list[str] = []
    node: Tag | None = table
    while node is not None:
        for sibling in node.find_previous_siblings():
            if not isinstance(sibling, Tag):
                continue
            if sibling.name in _SECTION_HEADINGS:
                return texts
            texts.extend(_paragraphs_in(sibling))
        parent = node.parent
        if parent is None or parent.name in ("body", "[document]"):
            return texts
        node = parent
    return texts


def _paragraphs_in(element: Tag) -> list[str]:
    paragraphs = [element] if element.name == "p" else element.find_all("p")
    return [
        _paragraph_text(paragraph)
        for paragraph in paragraphs
        if paragraph.find_parent("table") is None
    ]


def _paragraph_text(paragraph: Tag) -> str:
    text = " ".join(paragraph.get_text(" ").split())
    first = paragraph.find(recursive=False)
    if first is not None and first.name == "strong" and text.startswith("Note "):
        return text.removeprefix("Note ")
    return text


def _peak_schedule(
    table: Tag, model_id: str, url: str
) -> tuple[tuple[tuple[int, int], ...], tuple[str, ...]]:
    """the peak windows on the UTC clock and their weekday days, from the table's note.

    the note is read from the row's own section, never another section. the
    schedule paragraph is one of the three printed wordings, with the printed
    introduction optional and the printed weekend sentence allowed only after
    the third; every other section sentence mentioning `peak` must be one of
    the two printed switch notices. anything else raises naming the model and
    the sentence, and the missing-note error is left for a section whose
    sentences never mention `peak`.
    """
    schedules: set[tuple[tuple[tuple[int, int], ...], tuple[str, ...]]] = set()
    peak_sentences: list[str] = []
    for paragraph in _section_note_paragraphs(table):
        sentences = [
            sentence.strip() for sentence in _SENTENCE_END_RE.split(paragraph) if sentence.strip()
        ]
        if not sentences:
            continue
        schedule = _parse_schedule_paragraph(sentences, model_id, url)
        if schedule is not None:
            schedules.add(schedule)
            continue
        for sentence in sentences:
            if _PEAK_WORD_RE.search(sentence) is None:
                continue
            peak_sentences.append(sentence)
            if not any(regex.fullmatch(sentence) for regex in _SWITCH_NOTICE_RES):
                raise _note_error("unreadable peak schedule", sentence, model_id, url)
    if not schedules:
        if not peak_sentences:
            raise FetchError(
                f"peak and off-peak cells for {model_id} without an off-peak hours note"
                f" on {url}; fix: re-verify the pricing page's schedule note"
            )
        raise _note_error(
            "no peak hours schedule sentence beside", peak_sentences[0], model_id, url
        )
    if len(schedules) > 1:
        raise FetchError(
            f"peak and off-peak cells for {model_id} read more than one off-peak"
            f" schedule on {url}: {sorted(schedules)};"
            " fix: re-verify the pricing page's schedule notes"
        )
    return schedules.pop()


def _parse_schedule_paragraph(
    sentences: list[str], model_id: str, url: str
) -> tuple[tuple[tuple[int, int], ...], tuple[str, ...]] | None:
    """the schedule and days when the whole paragraph is one of the printed wordings.

    the first sentence may start with a printed introduction; the third
    wording alone may be followed by the printed weekend sentence, and any
    other sentence after the schedule sentence raises naming it.
    """
    printed = sentences[0]
    sentence = printed
    for intro in _SCHEDULE_INTROS:
        if sentence.startswith(intro + " "):
            sentence = sentence[len(intro) + 1 :]
            break
    match = _FORM3_RE.fullmatch(sentence)
    if match is not None:
        rest = sentences[1:]
        if rest and rest[0] == _WEEKEND_RULE_SENTENCE:
            rest = rest[1:]
        if rest:
            raise _note_error(
                "unexpected sentence beside the peak schedule", rest[0], model_id, url
            )
        (
            first_start_hour,
            first_start_minute,
            first_end_hour,
            first_end_minute,
            second_start_hour,
            second_start_minute,
            second_end_hour,
            second_end_minute,
            zone_hours,
        ) = match.groups()
        windows = _weekday_windows(
            first_start_hour,
            first_start_minute,
            first_end_hour,
            first_end_minute,
            second_start_hour,
            second_start_minute,
            second_end_hour,
            second_end_minute,
            zone_hours,
            printed,
            model_id,
            url,
        )
        return windows, _WEEKDAY_DAYS
    match = _FORM1_RE.fullmatch(sentence)
    if match is not None:
        if len(sentences) > 1:
            raise _note_error(
                "unexpected sentence beside the peak schedule", sentences[1], model_id, url
            )
        (
            peak_hour,
            peak_minute,
            peak_end_hour,
            peak_end_minute,
            peak_zone_hours,
            start_hour,
            start_minute,
            end_hour,
            end_minute,
            _next_day,
            zone_hours,
        ) = match.groups()
        stated_peak = (
            None
            if peak_hour is None
            else (peak_hour, peak_minute, peak_end_hour, peak_end_minute, peak_zone_hours)
        )
        windows = _off_peak_complement(
            start_hour,
            start_minute,
            end_hour,
            end_minute,
            zone_hours,
            stated_peak,
            printed,
            model_id,
            url,
        )
        return windows, ()
    match = _FORM2_RE.fullmatch(sentence)
    if match is not None:
        if len(sentences) > 1:
            raise _note_error(
                "unexpected sentence beside the peak schedule", sentences[1], model_id, url
            )
        (
            peak_hour,
            peak_minute,
            peak_end_hour,
            peak_end_minute,
            peak_zone_hours,
            start_hour,
            start_minute,
            zone_hours,
            end_hour,
            end_minute,
            _next_day,
        ) = match.groups()
        windows = _off_peak_complement(
            start_hour,
            start_minute,
            end_hour,
            end_minute,
            zone_hours,
            (peak_hour, peak_minute, peak_end_hour, peak_end_minute, peak_zone_hours),
            printed,
            model_id,
            url,
        )
        return windows, ()
    return None


def _off_peak_complement(
    start_hour: str,
    start_minute: str,
    end_hour: str,
    end_minute: str,
    zone_hours: str,
    stated_peak: tuple[str, str, str, str, str] | None,
    sentence: str,
    model_id: str,
    url: str,
) -> tuple[tuple[int, int], ...]:
    """the off-peak note's complement in UTC; a stated peak half must agree."""
    offset = _zone_minutes(zone_hours, sentence, model_id, url)
    off_peak_start = (
        _clock_minutes(start_hour, start_minute, sentence, model_id, url) - offset
    ) % _DAY_MINUTES
    off_peak_end = (
        _clock_minutes(end_hour, end_minute, sentence, model_id, url) - offset
    ) % _DAY_MINUTES
    if off_peak_start == off_peak_end:
        raise FetchError(
            f"off-peak hours in {sentence!r} for {model_id} on {url} cover the whole"
            " day, leaving no peak hours; fix: re-verify the pricing page's schedule note"
        )
    # peak runs from the off-peak window's end to its start
    peak = _same_day_windows(off_peak_end, off_peak_start)
    if stated_peak is not None:
        peak_hour, peak_minute, peak_end_hour, peak_end_minute, peak_zone_hours = stated_peak
        peak_offset = _zone_minutes(peak_zone_hours, sentence, model_id, url)
        stated = _same_day_windows(
            (_clock_minutes(peak_hour, peak_minute, sentence, model_id, url) - peak_offset)
            % _DAY_MINUTES,
            (_clock_minutes(peak_end_hour, peak_end_minute, sentence, model_id, url) - peak_offset)
            % _DAY_MINUTES,
        )
        if stated != peak:
            raise FetchError(
                f"peak hours in {sentence!r} for {model_id} on {url} disagree with the"
                " off-peak hours' complement; fix: re-verify the pricing page's"
                " schedule note"
            )
    return peak


def _weekday_windows(
    first_start_hour: str,
    first_start_minute: str,
    first_end_hour: str,
    first_end_minute: str,
    second_start_hour: str,
    second_start_minute: str,
    second_end_hour: str,
    second_end_minute: str,
    zone_hours: str,
    sentence: str,
    model_id: str,
    url: str,
) -> tuple[tuple[int, int], ...]:
    """the third wording's two peak windows in UTC for Monday to Friday."""
    offset = _zone_minutes(zone_hours, sentence, model_id, url)
    first_start = _clock_minutes(first_start_hour, first_start_minute, sentence, model_id, url)
    first_end = _clock_minutes(first_end_hour, first_end_minute, sentence, model_id, url)
    second_start = _clock_minutes(second_start_hour, second_start_minute, sentence, model_id, url)
    second_end = _clock_minutes(second_end_hour, second_end_minute, sentence, model_id, url)
    for start, end in ((first_start, first_end), (second_start, second_end)):
        if start >= end:
            raise FetchError(
                f"peak window {_hhmm(start):04d}-{_hhmm(end):04d} in {sentence!r} for"
                f" {model_id} on {url} runs backwards or is empty;"
                " fix: re-verify the pricing page's schedule note"
            )
    if first_end > second_start:
        raise FetchError(
            f"peak windows in {sentence!r} for {model_id} on {url} overlap or are out"
            " of order; fix: re-verify the pricing page's schedule note"
        )
    windows: list[tuple[int, int]] = []
    for start, end in ((first_start, first_end), (second_start, second_end)):
        if start < offset or end < offset:
            raise FetchError(
                f"peak window {_hhmm(start):04d}-{_hhmm(end):04d} in {sentence!r} for"
                f" {model_id} on {url} crosses UTC midnight, so its UTC weekday differs"
                " from the UTC+8 weekday; fix: re-verify the pricing page's schedule note"
            )
        windows.append((_hhmm(start - offset), _hhmm(end - offset)))
    return tuple(windows)


def _same_day_windows(start: int, end: int) -> tuple[tuple[int, int], ...]:
    """a UTC clock span as same-day HHMM window pairs; a wrap past midnight splits."""
    if start < end:
        return ((_hhmm(start), _hhmm(end)),)
    upper = (_hhmm(start), 2400)
    return (upper, (0, _hhmm(end))) if end else (upper,)


def _zone_minutes(zone: str, text: str, model_id: str, url: str) -> int:
    if int(zone) > 14:
        raise FetchError(
            f"unreadable schedule zone {text!r} for {model_id} on {url};"
            " fix: re-verify the schedule note"
        )
    return int(zone) * 60


def _clock_minutes(hour: str, minute: str, text: str, model_id: str, url: str) -> int:
    if int(hour) > 23 or int(minute) > 59:
        raise FetchError(
            f"unreadable schedule clock {text!r} for {model_id} on {url};"
            " fix: re-verify the schedule note"
        )
    return int(hour) * 60 + int(minute)


def _hhmm(minutes: int) -> int:
    hours, rest = divmod(minutes, 60)
    return hours * 100 + rest


def scrape(cfg: ProviderCfg, model_id: str) -> Pricing | None:
    soup = fetch_soup(cfg.scraper_url)
    for row in international_rows(soup, cfg.scraper_url):
        if row.model_id != model_id:
            continue
        input_schedule = _scheduled_amounts(row.input_cell, model_id, cfg.scraper_url)
        output_schedule = _scheduled_amounts(row.output_cell, model_id, cfg.scraper_url)
        if (input_schedule is None) != (output_schedule is None):
            raise FetchError(
                f"mixed peak and off-peak cells for {model_id} on {cfg.scraper_url}:"
                f" input {row.input_cell!r}, output {row.output_cell!r};"
                " fix: re-verify the pricing table"
            )
        if input_schedule is not None and output_schedule is not None:
            input_off_peak, input_peak = input_schedule
            output_off_peak, output_peak = output_schedule
            peak_windows, peak_days = _peak_schedule(row.table, model_id, cfg.scraper_url)
            return Pricing(
                input_cost_per_token=input_off_peak / 1e6,
                output_cost_per_token=output_off_peak / 1e6,
                mode="chat",
                peak_input_cost_per_token=input_peak / 1e6,
                peak_output_cost_per_token=output_peak / 1e6,
                peak_windows=peak_windows,
                peak_days=peak_days,
                timezone="UTC",
            )
        input_amount = _rate_in_force(row.input_cell, model_id, cfg.scraper_url)
        output_amount = _rate_in_force(row.output_cell, model_id, cfg.scraper_url)
        if input_amount is None or output_amount is None:
            continue
        return Pricing(input_amount / 1e6, output_amount / 1e6, mode="chat")
    return None
