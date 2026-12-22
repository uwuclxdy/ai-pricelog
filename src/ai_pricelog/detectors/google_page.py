"""detect gemini/gemma model ids on the AI Studio pricing markdown twin.

reads https://aistudio.google.com/docs/pricing.md, the static markdown twin
the pricing page serves beside its Angular shell. sections open with
`## Title {#anchor}` headings; a heading at another level splits nothing. a
plain tier line (`Standard`, `Batch`, `Flex`, `Priority`, `Contributor`)
names the tier of the next raw HTML `<table>` block even across a note, and
any other label right above a table (`Turbo`, `Batch API:`, `**Batch**`,
`<b>Batch</b>`, `Priority (preview)`) names that table's tier; a model link,
or a text of more than three words that ends a sentence or opens a quote or a
link, names none.
sections with a single table may leave its tier unnamed. each table block
holds `<tr>` rows of `<th>`/`<td>` cells whose text sits on its own lines and
breaks with trailing spaces or a trailing backslash.

a section spells its model ids as code-span links into /docs/models/: the
api id is the link TEXT (the link target is the model page's slug and can
differ from it), falling back to the heading anchor for a section that
spells no link (gemma-4).

only sections carrying a token pricing table are watched: a table whose
header row holds "Paid Tier, per 1M tokens in USD" and that has a row whose
first cell starts "Input price" or "Text input price". that keeps out lyria
(per request), the duplex session table (paid tier in USD), and the
tools/agents tables. input-only sections (the embeddings) are detected; the
scraper prices them with output 0 (embeddings bill input tokens only). ids
are emitted as written on the page, page order.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass

from ai_pricelog.config import ProviderCfg
from ai_pricelog.web import (
    FetchError,
    fetch_text,
    markdown_lines,
    own_cells,
    own_table_rows,
    parse_html,
)

_PAID_HEADER = "Paid Tier, per 1M tokens in USD"
_TIER_NAMES = frozenset({"Standard", "Batch", "Flex", "Priority", "Contributor"})

_SECTION_HEADING_RE = re.compile(r"^## .+?\{#(?P<anchor>[^}]+)\}\s*$")
_MODEL_LINK_RE = re.compile(r"\[`(?P<slug>[^\s`]+)`\]\((?P<target>/docs/models/\S+?)\)")
_TABLE_OPEN_RE = re.compile(r"^\s*<table>\s*$")
_TABLE_CLOSE_RE = re.compile(r"^\s*</table>\s*$")
_LABEL_HEADING_RE = re.compile(r"^#{1,6}\s+")
_LABEL_PARENTHETICAL_RE = re.compile(r"\s*\([^)]*\)\s*$")


@dataclass
class _Section:
    anchor: str
    body: str


@dataclass
class _Table:
    header: list[str]
    rows: list[list[str]]


def _sections(text: str) -> list[_Section]:
    """the page's `{#anchor}` sections in page order; a body runs to the next heading."""
    sections: list[_Section] = []
    anchor: str | None = None
    lines: list[str] = []
    for line in markdown_lines(text):
        heading = _SECTION_HEADING_RE.match(line)
        if heading is not None:
            if anchor is not None:
                sections.append(_Section(anchor, "\n".join(lines)))
            anchor = heading.group("anchor")
            lines = []
        elif anchor is not None:
            lines.append(line)
    if anchor is not None:
        sections.append(_Section(anchor, "\n".join(lines)))
    return sections


def _slugs(section: _Section) -> list[str]:
    """the model ids a section spells: its lead-in /docs/models/ links'
    code-span texts, else the heading anchor. the scan stops at the section's
    first `<table>` block — every real id link sits in the lead-in, and a
    cross-link past the table must not emit an id whose scrape would resolve
    to the host section's rates. the link TEXT is the api id (the target is
    the model page's slug and can differ)."""
    leadin: list[str] = []
    for line in markdown_lines(section.body):
        if _TABLE_OPEN_RE.match(line):
            break
        leadin.append(line)
    slugs = [match.group("slug") for match in _MODEL_LINK_RE.finditer("\n".join(leadin))]
    if slugs:
        return slugs
    return [section.anchor]


def _clean_cell(text: str) -> str:
    """a cell's text with its wrapped lines collapsed to single spaces."""
    return " ".join(text.split())


def _parse_table(lines: list[str]) -> _Table | None:
    """an HTML `<table>` block's rows: the first own row is the header and the
    rest the body; each cell's own text has its wrapped lines collapsed to
    spaces. None with no row at all."""
    table = parse_html("\n".join(lines)).find("table")
    if table is None:
        return None
    rows = [
        [_clean_cell(cell.get_text(" ", strip=True)) for cell in own_cells(row)]
        for row in own_table_rows(table)
    ]
    if not rows:
        return None
    return _Table(header=rows[0], rows=rows[1:])


def _tier_label(line: str) -> str:
    """a label line's tier name: heading, emphasis and a trailing
    parenthetical stripped (`### Batch`, `**Batch**`, `Priority (preview)`)."""
    label = _LABEL_HEADING_RE.sub("", line.strip())
    label = label.strip("*_` ")
    label = _LABEL_PARENTHETICAL_RE.sub("", label)
    return label.strip()


def _table_label(lines: list[str], start: int) -> str | None:
    """the label directly above the table at `lines[start]`: its preceding
    paragraph, whatever its markup. a model link is no label, nor is a text of
    more than three words that ends a sentence or opens a quote or a link."""
    end = start - 1
    while end >= 0 and not lines[end].strip():
        end -= 1
    begin = end
    while begin >= 0 and lines[begin].strip():
        begin -= 1
    text = " ".join(line.strip() for line in lines[begin + 1 : end + 1])
    if _MODEL_LINK_RE.search(text):
        return None
    note = text.endswith((".", "!", "?")) or text.startswith((">", "["))
    if note and len(text.split()) > 3:
        return None
    return _tier_label(text) or None


def _section_tables(section: _Section) -> Iterator[tuple[str | None, _Table]]:
    """the section's tables with the tier label naming each: a known tier line
    holds to its table across prose, and any other label directly above the
    table names it; None when neither sits above the table."""
    lines = markdown_lines(section.body)
    tier: str | None = None
    table_lines: list[str] | None = None
    table_start = 0
    for index, line in enumerate(lines):
        if table_lines is not None:
            if _TABLE_CLOSE_RE.match(line):
                parsed = _parse_table(table_lines)
                if parsed is not None:
                    label = _table_label(lines, table_start) or tier
                    yield (label, parsed)
                    tier = None
                table_lines = None
            else:
                table_lines.append(line)
            continue
        stripped = line.strip()
        if not stripped:
            continue
        if _TABLE_OPEN_RE.match(line):
            table_lines = [line]
            table_start = index
            continue
        label = _tier_label(stripped)
        if label in _TIER_NAMES:
            tier = label


def _section_prose(section: _Section) -> str:
    """the section body outside its `<table>` blocks, lines joined: the prose
    a phrase scan reads (never cells)."""
    prose: list[str] = []
    in_table = False
    for line in markdown_lines(section.body):
        if _TABLE_OPEN_RE.match(line):
            in_table = True
        elif _TABLE_CLOSE_RE.match(line):
            in_table = False
        elif not in_table and line.strip():
            prose.append(line.strip())
    return " ".join(prose)


def _is_token_table(table: _Table) -> bool:
    """whether the table prices tokens: the paid header plus an input-price row."""
    if not any(_PAID_HEADER in cell for cell in table.header):
        return False
    return any(
        row and (row[0].startswith("Input price") or row[0].startswith("Text input price"))
        for row in table.rows
    )


def detect(cfg: ProviderCfg) -> list[str]:
    text = fetch_text(cfg.detector_url)
    ids: list[str] = []
    seen: set[str] = set()
    token_sections = 0
    for section in _sections(text):
        if not any(_is_token_table(table) for _, table in _section_tables(section)):
            continue
        token_sections += 1
        for slug in _slugs(section):
            if slug not in seen:
                seen.add(slug)
                ids.append(slug)
    if not token_sections:
        raise FetchError(f"no token pricing tables found on {cfg.detector_url}")
    return ids
