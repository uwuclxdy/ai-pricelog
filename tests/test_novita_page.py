"""novita pricing pair tests, pinned against the live pricing-page capture."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from ai_pricelog.config import ProviderCfg
from ai_pricelog.detectors import novita_page as detector
from ai_pricelog.pricing import Pricing
from ai_pricelog.scrapers import novita_page as scraper
from ai_pricelog.web import FetchError

PAGE_URL = "https://novita.ai/pricing"
# the live https://novita.ai/pricing capture of 2026-12-22, committed whole:
# no script, style, svg or other element was dropped.
FIXTURE = Path(__file__).parent / "fixtures" / "novita_page" / "pricing.html"

# the capture's 44 data-model-id values in page order; the embeddings, search
# and crawl tables carry no data-model-id link.
EXPECTED_IDS = [
    "deepseek/deepseek-v4.1-flash-1214",
    "deepseek/deepseek-v4.1-flash-1017",
    "deepseek/deepseek-v4.1-flash",
    "deepseek/deepseek-v4-pro-0813",
    "deepseek/deepseek-v4-flash-0731",
    "deepseek/deepseek-v4-pro",
    "zai-org/glm-5.4",
    "zai-org/glm-5.3-flashX",
    "zai-org/glm-5.3-flash",
    "zai-org/glm-5.3",
    "zai-org/glm-5.2",
    "zai-org/glm-5.1",
    "zai-org/glm-5",
    "zai-org/glm-4.7",
    "zai-org/glm-4.6",
    "zai-org/glm-4.5-air",
    "moonshotai/kimi-k3.1-pro-highspeed",
    "moonshotai/kimi-k3.1-pro",
    "moonshotai/kimi-k3",
    "moonshotai/kimi-k2.6",
    "qwen/qwen3.8-flash",
    "qwen/qwen4-35b-a3b",
    "qwen/qwen3-vl-plus",
    "qwen/qwen4-max",
    "qwen/qwen3.8-27b",
    "qwen/qwen3.8-2.4t-a95b",
    "qwen/qwen3.8-max",
    "qwen/qwen3.5-27b",
    "qwen/qwen-mt-plus",
    "inclusionai/ling-3.1-flash",
    "inclusionai/ling-3.0-flash-fin",
    "inclusionai/ling-3.0-flash",
    "inclusionai/ling-3.0-flash-vl",
    "inclusionai/ling-3.0-flash-sante",
    "mindai/macaron-v1-venti",
    "mindai/macaron-v1-tall",
    "stepfun/step-5",
    "stepfun/step-5-preview",
    "stepfun/step-3.7-flash",
    "tencent/hy4",
    "tencent/hy4-flash",
    "tencent/hy3",
    "xiaomimimo/mimo-v2.6-flash",
    "xiaomimimo/mimo-v2.6-pro",
]

# every single-tier model on the capture: (input, output, cache_read, context)
# in USD per 1M tokens, cache_read None for a '-' cell. qwen/qwen3-vl-plus is
# the capture's one tiered model and is pinned None separately.
EXPECTED_RATES = {
    "deepseek/deepseek-v4.1-flash-1214": (0.3, 1.2, 0.006, 1048576),
    "deepseek/deepseek-v4.1-flash-1017": (0.3, 1.2, 0.006, 1048576),
    "deepseek/deepseek-v4.1-flash": (0.3, 1.2, 0.006, 1048576),
    "deepseek/deepseek-v4-pro-0813": (1.32, 3.96, 0.044, 1048576),
    "deepseek/deepseek-v4-flash-0731": (0.44, 1.32, 0.028, 1048576),
    "deepseek/deepseek-v4-pro": (1.6, 3.2, 0.135, 1048576),
    "zai-org/glm-5.4": (1.4, 4.4, 0.26, 1048576),
    "zai-org/glm-5.3-flashX": (0.37, 1.25, 0.075, 1048576),
    "zai-org/glm-5.3-flash": (0.15, 0.5, 0.03, 1048576),
    "zai-org/glm-5.3": (1.4, 4.4, 0.26, 1048576),
    "zai-org/glm-5.2": (1.4, 4.4, 0.26, 1048576),
    "zai-org/glm-5.1": (1.38, 4.4, 0.26, 204800),
    "zai-org/glm-5": (1.0, 3.2, 0.2, 202800),
    "zai-org/glm-4.7": (0.6, 2.2, 0.11, 204800),
    "zai-org/glm-4.6": (0.55, 2.2, 0.11, 204800),
    "zai-org/glm-4.5-air": (0.13, 0.85, 0.025, 131072),
    "moonshotai/kimi-k3.1-pro-highspeed": (4.0, 20.0, 0.2, 1048576),
    "moonshotai/kimi-k3.1-pro": (2.0, 10.0, 0.2, 1048576),
    "moonshotai/kimi-k3": (3.0, 15.0, 0.3, 1048576),
    "moonshotai/kimi-k2.6": (0.8, 3.4, 0.16, 262144),
    "qwen/qwen3.8-flash": (0.15, 0.47, 0.016, 1000000),
    "qwen/qwen4-35b-a3b": (0.057, 0.339, 0.02, 1000000),
    "qwen/qwen4-max": (1.413, 4.24, 0.071, 1000000),
    "qwen/qwen3.8-27b": (0.42, 3.0, 0.085, 1000000),
    "qwen/qwen3.8-2.4t-a95b": (2.0, 6.0, 0.25, 1000000),
    "qwen/qwen3.8-max": (2.0, 6.0, 0.25, 1000000),
    "qwen/qwen3.5-27b": (0.3, 2.4, None, 262144),
    "qwen/qwen-mt-plus": (0.259, 0.775, None, 16384),
    "inclusionai/ling-3.1-flash": (0.3, 0.9, 0.06, 1000000),
    "inclusionai/ling-3.0-flash-fin": (0.075, 0.22, 0.015, 262144),
    "inclusionai/ling-3.0-flash": (0.06, 0.18, 0.012, 262144),
    "inclusionai/ling-3.0-flash-vl": (0.075, 0.22, 0.015, 262144),
    "inclusionai/ling-3.0-flash-sante": (0.075, 0.22, 0.015, 262144),
    "mindai/macaron-v1-venti": (0.825, 2.475, 0.165, 1048576),
    "mindai/macaron-v1-tall": (0.2475, 1.43, 0.044, 262144),
    "stepfun/step-5": (1.0, 2.7, 0.1, 1000000),
    "stepfun/step-5-preview": (1.0, 2.7, 0.1, 1000000),
    "stepfun/step-3.7-flash": (0.2, 1.15, 0.04, 262144),
    "tencent/hy4": (0.417, 1.2505, 0.021, 1000000),
    "tencent/hy4-flash": (0.07, 0.281, 0.003, 1000000),
    "tencent/hy3": (0.14, 0.58, 0.035, 262144),
    "xiaomimimo/mimo-v2.6-flash": (0.14, 0.28, 0.0028, 1048576),
    "xiaomimimo/mimo-v2.6-pro": (0.435, 0.87, 0.0036, 1048576),
}

HEADERS = [
    "Model",
    "Tier",
    "Context",
    "Input(/Mt)",
    "Cache Write(/Mt)",
    "Cache Read(/Mt)",
    "Output(/Mt)",
    "Actions",
]
PRICE_HEADERS = ["Input(/Mt)", "Cache Write(/Mt)", "Cache Read(/Mt)", "Output(/Mt)"]
REQUIRED_HEADERS = ["Model", "Tier", "Context", *PRICE_HEADERS, "Actions"]


def make_cfg(url: str = PAGE_URL) -> ProviderCfg:
    return ProviderCfg(
        key="novita",
        provider="Novita",
        detector="novita_page",
        detector_url=url,
        scraper="novita_page",
        scraper_url=url,
    )


@pytest.fixture(autouse=True)
def fresh_page_cache():
    detector._page.cache_clear()
    yield
    detector._page.cache_clear()


@pytest.fixture
def live_page(monkeypatch: pytest.MonkeyPatch) -> None:
    def feed(url: str) -> BeautifulSoup:
        return BeautifulSoup(FIXTURE.read_text(), "html.parser")

    monkeypatch.setattr(detector, "fetch_soup", feed)


def feed_page(monkeypatch: pytest.MonkeyPatch, html: str) -> None:
    def feed(url: str) -> BeautifulSoup:
        return BeautifulSoup(html, "html.parser")

    monkeypatch.setattr(detector, "fetch_soup", feed)


def td_model(model_id: str, rowspan: int = 1) -> str:
    span = f" rowspan='{rowspan}'" if rowspan > 1 else ""
    return (
        f"<td{span}><a data-model-id='{model_id}' "
        f"href='/models/model-detail/{model_id.replace('/', '-')}?from=pricing'>{model_id}</a></td>"
    )


def td_plain(text: str) -> str:
    return f"<td>{text}</td>"


def td_context(tokens: str | None = "1048576") -> str:
    if tokens is None:
        return "<td>-</td>"
    return f"<td><span title='{tokens}'>ctx</span></td>"


def td_price(amount: str | None, struck: str | None = None) -> str:
    if amount is None and struck is None:
        return "<td>-</td>"
    charged = f"<span><span>{amount}</span></span>" if amount is not None else ""
    deleted = f"<del><span><span>{struck}</span></span></del>" if struck is not None else ""
    return f"<td><div class='flex flex-col items-end gap-1'>{charged}{deleted}</div></td>"


def td_action() -> str:
    return "<td data-operation-column='true'>More</td>"


def data_row(
    model_id: str,
    *,
    input_amount: str | None = "$1.00",
    output_amount: str | None = "$2.00",
    cache_read: str | None = "-",
    context: str | None = "1048576",
    cache_write_text: str = "-",
    tier: str = "-",
) -> str:
    cells = [
        td_model(model_id),
        td_plain(tier),
        td_context(context),
        td_price(input_amount),
        td_plain(cache_write_text),
        td_price(cache_read),
        td_price(output_amount),
        td_action(),
    ]
    return f"<tr>{''.join(cells)}</tr>"


def blank_model_row(tier: str = "-") -> str:
    cells = [
        td_plain(""),
        td_plain(tier),
        td_context(),
        td_price("$1.00"),
        td_plain("-"),
        td_price("-"),
        td_price("$2.00"),
        td_action(),
    ]
    return f"<tr>{''.join(cells)}</tr>"


def table_html_groups(*groups: list[str], headers: list[str] | None = None) -> str:
    labels = HEADERS if headers is None else headers
    head = "".join(f"<th>{label}</th>" for label in labels)
    bodies = "".join(f"<tbody>{''.join(group)}</tbody>" for group in groups)
    return f"<table><thead><tr>{head}</tr></thead>{bodies}</table>"


def table_html(rows: list[str], headers: list[str] | None = None) -> str:
    return table_html_groups(rows, headers=headers)


def section(table: str) -> str:
    return f"<section data-testid='pricing-provider-section'>{table}</section>"


def section_page(*tables: str) -> str:
    return page_html(*(section(table) for table in tables))


def page_html(*chunks: str) -> str:
    return f"<html><body>{''.join(chunks)}</body></html>"


def test_detect_lists_the_capture_model_ids_in_page_order(live_page):
    assert detector.detect(make_cfg()) == EXPECTED_IDS


def test_detect_ignores_tables_outside_provider_sections(monkeypatch):
    embeddings = (
        "<section data-testid='pricing-embedding-section'><table><thead><tr>"
        "<th>Model Name</th><th>Context</th><th>Price</th></tr></thead><tbody><tr>"
        "<td>embed/model</td><td>8K</td><td>$0.01/Mt</td>"
        "</tr></tbody></table></section>"
    )
    search = (
        "<section data-testid='pricing-ai-search-section'><table><thead><tr>"
        "<th>API Name</th><th>Mode</th><th>Pricing</th></tr></thead><tbody><tr>"
        "<td>EXA</td><td>search</td><td>$0.007/request</td>"
        "</tr></tbody></table></section>"
    )
    feed_page(
        monkeypatch,
        page_html(section(table_html([data_row("vendor/model")])), embeddings, search),
    )
    assert detector.detect(make_cfg()) == ["vendor/model"]


@pytest.mark.parametrize(
    "stray",
    [
        f"<section>{table_html([data_row('vendor/lost')])}</section>",
        f"<section data-testid='pricing-new-section'>{table_html([data_row('vendor/lost')])}"
        "</section>",
        "<a data-model-id='vendor/lost'>lost</a>",
    ],
    ids=["section-without-testid", "section-with-another-testid", "link-outside-any-section"],
)
@pytest.mark.parametrize("read", ["detect", "scrape"])
def test_model_id_outside_the_provider_sections_raises(monkeypatch, stray, read):
    # a listed model no table reader sees would count as absent
    feed_page(monkeypatch, page_html(section(table_html([data_row("vendor/model")])), stray))
    with pytest.raises(FetchError, match="data-model-id 'vendor/lost' outside a provider table"):
        read_page(read)


@pytest.mark.parametrize("read", ["detect", "scrape"])
def test_model_id_beside_the_table_in_its_section_raises(monkeypatch, read):
    chunk = table_html([data_row("vendor/model")]) + "<a data-model-id='vendor/lost'>lost</a>"
    feed_page(monkeypatch, page_html(section(chunk)))
    with pytest.raises(FetchError, match="data-model-id 'vendor/lost' outside a provider table"):
        read_page(read)


def read_page(read: str) -> object:
    if read == "detect":
        return detector.detect(make_cfg())
    return scraper.scrape(make_cfg(), "vendor/model")


@pytest.mark.parametrize("read", ["detect", "scrape"])
@pytest.mark.parametrize("cell", ["th", "td"])
@pytest.mark.parametrize("place", ["thead", "own-tbody", "same-tbody"])
@pytest.mark.parametrize("unit", ["(/Mt)", " (/Mt)", "", "(/M tokens)", " ($/Mt)"])
def test_second_header_row_raises(monkeypatch, unit, place, cell, read):
    # a second header row can rename the columns the first one bound, in any
    # spelling
    swapped = {"Input(/Mt)": "Output(/Mt)", "Output(/Mt)": "Input(/Mt)"}
    labels = [swapped.get(label, label).replace("(/Mt)", unit) for label in HEADERS]
    second = "<tr>" + "".join(f"<{cell}>{label}</{cell}>" for label in labels) + "</tr>"
    row = data_row("vendor/model")
    if place == "thead":
        table = table_html([row]).replace("</tr></thead>", f"</tr>{second}</thead>")
        assert second in table
    elif place == "own-tbody":
        table = table_html_groups([second], [row])
    else:
        table = table_html([second, row])
    feed_page(monkeypatch, section_page(table))
    with pytest.raises(FetchError, match=r"second header row \['Model', "):
        read_page(read)


@pytest.mark.parametrize("read", ["detect", "scrape"])
@pytest.mark.parametrize(("cell", "place"), [("th", "thead"), ("td", "thead"), ("th", "tbody")])
def test_second_header_row_with_amounts_in_its_labels_raises(monkeypatch, cell, place, read):
    # an amount in a label passes the price-text rule, so the row's own markup
    # has to give it away
    renamed = {"Input(/Mt)": "Output (from $0.10/Mt)", "Output(/Mt)": "Input (from $0.10/Mt)"}
    labels = [renamed.get(label, "" if "/Mt" in label else label) for label in HEADERS]
    second = "<tr>" + "".join(f"<{cell}>{label}</{cell}>" for label in labels) + "</tr>"
    row = data_row("vendor/model")
    if place == "thead":
        table = table_html([row]).replace("</tr></thead>", f"</tr>{second}</thead>")
        assert second in table
    else:
        table = table_html_groups([second], [row])
    feed_page(monkeypatch, section_page(table))
    with pytest.raises(FetchError, match="second header row"):
        read_page(read)


@pytest.mark.parametrize("model_id", sorted(EXPECTED_RATES))
def test_scrape_prices_every_single_tier_capture_model(live_page, model_id):
    input_rate, output_rate, cache_rate, context = EXPECTED_RATES[model_id]
    expected = Pricing(
        input_cost_per_token=input_rate / 1e6,
        output_cost_per_token=output_rate / 1e6,
        mode="chat",
        max_tokens_in=context,
        cache_read_cost_per_token=cache_rate / 1e6 if cache_rate is not None else None,
    )
    assert scraper.scrape(make_cfg(), model_id) == expected


def test_scrape_tiered_capture_model_returns_none(live_page):
    assert scraper.scrape(make_cfg(), "qwen/qwen3-vl-plus") is None


def test_scrape_binds_columns_by_header_text(monkeypatch):
    headers = [
        "Actions",
        "Output(/Mt)",
        "Model",
        "Cache Read(/Mt)",
        "Tier",
        "Context",
        "Input(/Mt)",
        "Cache Write(/Mt)",
    ]
    row = (
        "<tr>"
        + td_plain("More")
        + td_price("$4.00")
        + td_model("vendor/model")
        + td_price("$0.50")
        + td_plain("-")
        + td_context("131072")
        + td_price("$1.00")
        + td_plain("-")
        + "</tr>"
    )
    feed_page(monkeypatch, section_page(table_html([row], headers=headers)))
    assert detector.detect(make_cfg()) == ["vendor/model"]
    assert scraper.scrape(make_cfg(), "vendor/model") == Pricing(
        input_cost_per_token=1.0 / 1e6,
        output_cost_per_token=4.0 / 1e6,
        mode="chat",
        max_tokens_in=131072,
        cache_read_cost_per_token=0.5 / 1e6,
    )


def test_scrape_prices_the_charged_amount_beside_a_struck_list(monkeypatch):
    row = (
        "<tr>"
        + td_model("tencent/hy4")
        + td_plain("-")
        + td_context("1000000")
        + td_price("$0.417", struck="$0.834")
        + td_plain("-")
        + td_price("$0.021", struck="$0.042")
        + td_price("$1.2505", struck="$2.501")
        + td_action()
        + "</tr>"
    )
    feed_page(monkeypatch, section_page(table_html([row])))
    assert scraper.scrape(make_cfg(), "tencent/hy4") == Pricing(
        input_cost_per_token=0.417 / 1e6,
        output_cost_per_token=1.2505 / 1e6,
        mode="chat",
        max_tokens_in=1000000,
        cache_read_cost_per_token=0.021 / 1e6,
    )


def test_scrape_reads_the_charged_amount_from_markup_not_order(monkeypatch):
    struck_first = (
        "<td><del><span><span>$0.834</span></span></del><span><span>$0.417</span></span></td>"
    )
    row = (
        "<tr>"
        + td_model("vendor/model")
        + td_plain("-")
        + td_context()
        + struck_first
        + td_plain("-")
        + td_price("-")
        + td_price("$1.00")
        + td_action()
        + "</tr>"
    )
    feed_page(monkeypatch, section_page(table_html([row])))
    assert scraper.scrape(make_cfg(), "vendor/model") == Pricing(
        input_cost_per_token=0.417 / 1e6,
        output_cost_per_token=1.0 / 1e6,
        mode="chat",
        max_tokens_in=1048576,
        cache_read_cost_per_token=None,
    )


@pytest.mark.parametrize("axis", ["input", "cache_read", "output"])
def test_scrape_two_amounts_without_struck_mark_raise(monkeypatch, axis):
    unmarked = "<td><span><span>$0.417</span></span> <span><span>$0.834</span></span></td>"
    cells = [
        td_model("vendor/model"),
        td_plain("-"),
        td_context(),
        td_price("$1.00"),
        td_plain("-"),
        td_price("-"),
        td_price("$2.00"),
        td_action(),
    ]
    cells[{"input": 3, "cache_read": 5, "output": 6}[axis]] = unmarked
    feed_page(monkeypatch, section_page(table_html([f"<tr>{''.join(cells)}</tr>"])))
    with pytest.raises(FetchError, match="vendor/model"):
        scraper.scrape(make_cfg(), "vendor/model")


@pytest.mark.parametrize(
    "cell",
    [
        "<td><del>$0.834</del></td>",
        "<td><del>$0.834</del><del>$0.417</del><span>$0.5</span></td>",
        "<td><del>$0.834</del><span>$0.417</span><span>$0.5</span></td>",
    ],
)
def test_scrape_struck_mark_without_single_charged_partner_raises(monkeypatch, cell):
    row = (
        "<tr>"
        + td_model("vendor/model")
        + td_plain("-")
        + td_context()
        + cell
        + td_plain("-")
        + td_price("-")
        + td_price("$1.00")
        + td_action()
        + "</tr>"
    )
    feed_page(monkeypatch, section_page(table_html([row])))
    with pytest.raises(FetchError, match="vendor/model"):
        scraper.scrape(make_cfg(), "vendor/model")


def test_scrape_unreadable_struck_amount_raises(monkeypatch):
    cell = "<td><del><span>$0.834</span><span>$x</span></del><span>$0.417</span></td>"
    row = (
        "<tr>"
        + td_model("vendor/model")
        + td_plain("-")
        + td_context()
        + cell
        + td_plain("-")
        + td_price("-")
        + td_price("$1.00")
        + td_action()
        + "</tr>"
    )
    feed_page(monkeypatch, section_page(table_html([row])))
    with pytest.raises(FetchError, match="vendor/model"):
        scraper.scrape(make_cfg(), "vendor/model")


def test_tiered_row_continuations_belong_to_their_model(monkeypatch):
    rows = [
        (
            "<tr>"
            + td_model("qwen/qwen3-vl-plus", rowspan=3)
            + td_plain("[1, 32K)")
            + td_context("262000")
            + td_price("$0.144")
            + td_price("$0.18(5m)")
            + td_price("$0.014")
            + td_price("$1.434")
            + "<td data-operation-column='true' rowspan='3'>More</td>"
            + "</tr>"
        ),
        (
            "<tr>"
            + td_plain("[32K, 128K)")
            + td_context("262000")
            + td_price("$0.216")
            + td_price("$0.27(5m)")
            + td_price("$0.022")
            + td_price("$2.151")
            + "</tr>"
        ),
        (
            "<tr>"
            + td_plain("[128K, 256K)")
            + td_context("262000")
            + td_price("$0.431")
            + td_price("$0.539(5m)")
            + td_price("$0.043")
            + td_price("$4.301")
            + "</tr>"
        ),
        data_row("vendor/after"),
    ]
    feed_page(monkeypatch, section_page(table_html(rows)))
    assert detector.detect(make_cfg()) == ["qwen/qwen3-vl-plus", "vendor/after"]
    assert scraper.scrape(make_cfg(), "qwen/qwen3-vl-plus") is None
    assert scraper.scrape(make_cfg(), "vendor/after") == Pricing(
        input_cost_per_token=1.0 / 1e6,
        output_cost_per_token=2.0 / 1e6,
        mode="chat",
        max_tokens_in=1048576,
        cache_read_cost_per_token=None,
    )


@pytest.mark.parametrize("amount", ["$0", "$0.00"])
def test_scrape_zero_amount_prices_zero(monkeypatch, amount):
    row = data_row("vendor/free", input_amount=amount, output_amount=amount)
    feed_page(monkeypatch, section_page(table_html([row])))
    assert scraper.scrape(make_cfg(), "vendor/free") == Pricing(
        input_cost_per_token=0.0,
        output_cost_per_token=0.0,
        mode="chat",
        max_tokens_in=1048576,
        cache_read_cost_per_token=None,
    )


@pytest.mark.parametrize("cell_text", ["$1.2.3", "$abc", "0.5", "free", "$0.3 USD", "-$0.3"])
def test_scrape_unreadable_price_cell_raises_naming_model(monkeypatch, cell_text):
    row = data_row("vendor/model", input_amount=cell_text)
    feed_page(monkeypatch, section_page(table_html([row])))
    with pytest.raises(FetchError, match="vendor/model"):
        scraper.scrape(make_cfg(), "vendor/model")


@pytest.mark.parametrize("cell_text", ["$1.2.3", "$abc"])
def test_scrape_unreadable_cache_read_cell_raises_naming_model(monkeypatch, cell_text):
    row = data_row("vendor/model", cache_read=cell_text)
    feed_page(monkeypatch, section_page(table_html([row])))
    with pytest.raises(FetchError, match="vendor/model"):
        scraper.scrape(make_cfg(), "vendor/model")


def test_no_provider_section_raises(monkeypatch):
    feed_page(monkeypatch, page_html("<p>nothing here</p>"))
    with pytest.raises(FetchError, match="no provider sections"):
        detector.detect(make_cfg())
    with pytest.raises(FetchError, match="no provider sections"):
        scraper.scrape(make_cfg(), "vendor/model")


def test_old_card_layout_raises(monkeypatch):
    card = (
        "<article data-testid='model-section-mobile-card'>"
        "<h4><a href='/models/model-detail/foo-bar?from=pricing'>Model</a></h4>"
        "<dl><dt>Context</dt><dd><span title='4096'>4K</span></dd>"
        "<dt>Input</dt><dd><span title='1.00'>$1.00 /Mt</span></dd>"
        "<dt>Output</dt><dd><span title='2.00'>$2.00 /Mt</span></dd>"
        "</dl></article>"
    )
    feed_page(monkeypatch, page_html(card))
    with pytest.raises(FetchError, match="no provider sections"):
        detector.detect(make_cfg())
    with pytest.raises(FetchError, match="no provider sections"):
        scraper.scrape(make_cfg(), "foo/bar")


@pytest.mark.parametrize("header", REQUIRED_HEADERS)
def test_section_table_missing_required_header_raises(monkeypatch, header):
    headers = [label for label in HEADERS if label != header]
    blank_row = "<tr>" + "".join("<td>-</td>" for _ in headers) + "</tr>"
    feed_page(monkeypatch, section_page(table_html([blank_row], headers=headers)))
    with pytest.raises(FetchError) as excinfo:
        detector.detect(make_cfg())
    assert header in str(excinfo.value)
    with pytest.raises(FetchError) as excinfo:
        scraper.scrape(make_cfg(), "vendor/model")
    assert header in str(excinfo.value)


@pytest.mark.parametrize("header", PRICE_HEADERS)
def test_section_table_renamed_price_header_raises(monkeypatch, header):
    headers = ["Renamed Price" if label == header else label for label in HEADERS]
    blank_row = "<tr>" + "".join("<td>-</td>" for _ in headers) + "</tr>"
    feed_page(monkeypatch, section_page(table_html([blank_row], headers=headers)))
    with pytest.raises(FetchError) as excinfo:
        detector.detect(make_cfg())
    assert header in str(excinfo.value)
    with pytest.raises(FetchError) as excinfo:
        scraper.scrape(make_cfg(), "vendor/model")
    assert header in str(excinfo.value)


def test_provider_section_without_table_raises(monkeypatch):
    feed_page(
        monkeypatch,
        page_html("<section data-testid='pricing-provider-section'><p>soon</p></section>"),
    )
    with pytest.raises(FetchError, match="without a pricing table"):
        detector.detect(make_cfg())


def test_provider_table_without_header_row_raises(monkeypatch):
    feed_page(monkeypatch, section_page("<table><tbody><tr><td>x</td></tr></tbody></table>"))
    with pytest.raises(FetchError, match="without a header row"):
        detector.detect(make_cfg())


def test_provider_section_with_no_model_ids_raises(monkeypatch):
    feed_page(monkeypatch, section_page(table_html([])))
    with pytest.raises(FetchError, match="no model ids"):
        detector.detect(make_cfg())


def test_model_cell_without_data_model_id_is_skipped(monkeypatch, caplog):
    missing = (
        "<tr>"
        + td_plain("no id")
        + td_plain("-")
        + td_context()
        + td_price("$1.00")
        + td_plain("-")
        + td_price("-")
        + td_price("$2.00")
        + td_action()
        + "</tr>"
    )
    feed_page(monkeypatch, section_page(table_html([missing, data_row("vendor/model")])))
    with caplog.at_level(logging.WARNING):
        assert detector.detect(make_cfg()) == ["vendor/model"]
    assert [record.getMessage() for record in caplog.records] == [
        "detect skip for novita: model cell without data-model-id on row 1 "
        f"'no id - ctx $1.00 - - $2.00 More' on {PAGE_URL}"
    ]


def test_detect_dedupes_repeated_model_rows(monkeypatch):
    rows = [data_row("vendor/model"), data_row("vendor/model")]
    feed_page(monkeypatch, section_page(table_html(rows)))
    assert detector.detect(make_cfg()) == ["vendor/model"]


@pytest.mark.parametrize("context", [None, "not-a-number"])
def test_scrape_unreadable_context_omits_max_tokens_in(monkeypatch, context):
    row = data_row("vendor/model", context=context)
    feed_page(monkeypatch, section_page(table_html([row])))
    assert scraper.scrape(make_cfg(), "vendor/model") == Pricing(
        input_cost_per_token=1.00 / 1e6,
        output_cost_per_token=2.00 / 1e6,
        mode="chat",
        max_tokens_in=0,
        cache_read_cost_per_token=None,
    )


@pytest.mark.parametrize(
    "kwargs",
    [
        {"input_amount": None},
        {"output_amount": None},
    ],
)
def test_scrape_row_without_input_or_output_rate_returns_none(monkeypatch, kwargs):
    row = data_row("vendor/model", **kwargs)
    feed_page(monkeypatch, section_page(table_html([row])))
    assert scraper.scrape(make_cfg(), "vendor/model") is None


def test_scrape_unknown_model_returns_none(live_page):
    assert scraper.scrape(make_cfg(), "deepseek/deepseek-v9") is None


def test_detect_propagates_fetch_error(monkeypatch):
    def boom(url: str) -> BeautifulSoup:
        raise FetchError(f"fetch failed for {url}")

    monkeypatch.setattr(detector, "fetch_soup", boom)
    with pytest.raises(FetchError, match=PAGE_URL):
        detector.detect(make_cfg())
    with pytest.raises(FetchError, match=PAGE_URL):
        scraper.scrape(make_cfg(), "vendor/model")


@pytest.mark.parametrize("rowspan", ["0", "1001", "x"])
def test_unreadable_rowspan_raises(monkeypatch, rowspan):
    model = (
        f"<td rowspan='{rowspan}'><a data-model-id='vendor/model' "
        "href='/models/model-detail/vendor-model'>vendor/model</a></td>"
    )
    row = (
        "<tr>"
        + model
        + td_plain("-")
        + td_context()
        + td_price("$1.00")
        + td_plain("-")
        + td_price("-")
        + td_price("$2.00")
        + td_action()
        + "</tr>"
    )
    feed_page(monkeypatch, section_page(table_html([row])))
    with pytest.raises(FetchError, match="rowspan"):
        detector.detect(make_cfg())


@pytest.mark.parametrize("colspan", ["0", "1001", "x"])
def test_unreadable_colspan_raises(monkeypatch, colspan):
    row = (
        "<tr>"
        + td_model("vendor/model")
        + f"<td colspan='{colspan}'>-</td>"
        + td_context()
        + td_price("$1.00")
        + td_plain("-")
        + td_price("-")
        + td_price("$2.00")
        + td_action()
        + "</tr>"
    )
    feed_page(monkeypatch, section_page(table_html([row])))
    with pytest.raises(FetchError, match="colspan"):
        detector.detect(make_cfg())


@pytest.mark.parametrize("extra", [-1, 1])
def test_table_row_width_mismatch_raises(monkeypatch, extra):
    cells = [
        td_model("vendor/model"),
        td_plain("-"),
        td_context(),
        td_price("$1.00"),
        td_plain("-"),
        td_price("-"),
        td_price("$2.00"),
        td_action(),
    ]
    if extra < 0:
        cells = cells[:-1]
    else:
        cells.append(td_plain("extra"))
    feed_page(monkeypatch, section_page(table_html([f"<tr>{''.join(cells)}</tr>"])))
    with pytest.raises(FetchError, match="cells against"):
        detector.detect(make_cfg())


def test_dedup_keys_dated_snapshots():
    # the page spells deepseek's dated snapshots; the store holds the base
    # ids (deepseek/deepseek-r1, and deepseek_v3 with an underscore),
    # measured 2026-08-24
    assert scraper.dedup_keys("deepseek/deepseek-r1-0528") == ("deepseek/deepseek-r1",)
    assert scraper.dedup_keys("deepseek/deepseek-v3-0324") == ("deepseek/deepseek_v3",)


def test_dedup_keys_other_ids_return_nothing():
    for model_id in (
        "deepseek/deepseek-v4-pro-0813",
        "qwen/qwen-2.5-72b-instruct",
        "deepseek/deepseek-r1-turbo",
    ):
        assert scraper.dedup_keys(model_id) == (), model_id


def test_rowspan_past_last_row_raises(monkeypatch):
    row = (
        "<tr>"
        + td_model("vendor/tiered", rowspan=3)
        + td_plain("-")
        + td_context()
        + td_price("$1.00")
        + td_plain("-")
        + td_price("-")
        + td_price("$2.00")
        + "<td data-operation-column='true' rowspan='3'>More</td>"
        + "</tr>"
    )
    feed_page(monkeypatch, section_page(table_html([row])))
    with pytest.raises(FetchError, match="rowspan"):
        detector.detect(make_cfg())
    with pytest.raises(FetchError, match="rowspan"):
        scraper.scrape(make_cfg(), "vendor/tiered")


def test_rowspan_past_its_tbody_raises(monkeypatch):
    first = (
        "<tr>"
        + td_model("vendor/a", rowspan=2)
        + td_plain("-")
        + td_context()
        + td_price("$1.00")
        + td_plain("-")
        + td_price("-")
        + td_price("$2.00")
        + td_action()
        + "</tr>"
    )
    table = table_html_groups([first], [data_row("vendor/b")])
    feed_page(monkeypatch, section_page(table))
    with pytest.raises(FetchError, match="rowspan"):
        detector.detect(make_cfg())


@pytest.mark.parametrize("index", range(8))
def test_data_cell_colspan_raises(monkeypatch, index):
    cells = [
        td_model("vendor/model"),
        td_plain("-"),
        td_context(),
        td_price("$1.00"),
        td_plain("-"),
        td_price("-"),
        td_price("$2.00"),
        td_action(),
    ]
    cells[index] = cells[index].replace("<td", "<td colspan='2'", 1)
    feed_page(monkeypatch, section_page(table_html([f"<tr>{''.join(cells)}</tr>"])))
    with pytest.raises(FetchError, match="colspan"):
        detector.detect(make_cfg())
    with pytest.raises(FetchError, match="colspan"):
        scraper.scrape(make_cfg(), "vendor/model")


@pytest.mark.parametrize("index", [1, 2, 3, 4, 5, 6])
def test_rowspan_outside_model_or_actions_raises(monkeypatch, index):
    cells = [
        td_model("vendor/model"),
        td_plain("-"),
        td_context(),
        td_price("$1.00"),
        td_plain("-"),
        td_price("-"),
        td_price("$2.00"),
        td_action(),
    ]
    cells[index] = cells[index].replace("<td", "<td rowspan='2'", 1)
    feed_page(monkeypatch, section_page(table_html([f"<tr>{''.join(cells)}</tr>"])))
    with pytest.raises(FetchError, match="outside a model or actions"):
        detector.detect(make_cfg())
    with pytest.raises(FetchError, match="outside a model or actions"):
        scraper.scrape(make_cfg(), "vendor/model")


@pytest.mark.parametrize("attr", ["rowspan", "colspan"])
def test_header_cell_span_raises(monkeypatch, attr):
    head = "".join(
        f"<th {attr}='2'>{label}</th>" if label == "Actions" else f"<th>{label}</th>"
        for label in HEADERS
    )
    table = (
        f"<table><thead><tr>{head}</tr></thead><tbody>{data_row('vendor/model')}</tbody></table>"
    )
    feed_page(monkeypatch, section_page(table))
    with pytest.raises(FetchError, match=attr):
        detector.detect(make_cfg())


def test_actions_rowspan_across_models_raises(monkeypatch):
    rows = [
        (
            "<tr>"
            + td_model("vendor/one")
            + td_plain("-")
            + td_context()
            + td_price("$1.00")
            + td_plain("-")
            + td_price("-")
            + td_price("$2.00")
            + "<td data-operation-column='true' rowspan='2'>More</td>"
            + "</tr>"
        ),
        (
            "<tr>"
            + td_model("vendor/two")
            + td_plain("-")
            + td_context()
            + td_price("$3.00")
            + td_plain("-")
            + td_price("-")
            + td_price("$4.00")
            + "</tr>"
        ),
    ]
    feed_page(monkeypatch, section_page(table_html(rows)))
    with pytest.raises(FetchError, match="rowspan"):
        detector.detect(make_cfg())


def test_actions_span_shorter_than_model_span_raises(monkeypatch):
    rows = [
        (
            "<tr>"
            + td_model("vendor/tiered", rowspan=3)
            + td_plain("[1, 32K)")
            + td_context("262000")
            + td_price("$1.00")
            + td_plain("-")
            + td_price("$0.10")
            + td_price("$2.00")
            + "<td data-operation-column='true' rowspan='2'>More</td>"
            + "</tr>"
        ),
        (
            "<tr>"
            + td_plain("[32K, 128K)")
            + td_context("262000")
            + td_price("$1.50")
            + td_plain("-")
            + td_price("$0.15")
            + td_price("$3.00")
            + "</tr>"
        ),
        (
            "<tr>"
            + td_plain("[128K, 256K)")
            + td_context("262000")
            + td_price("$2.00")
            + td_plain("-")
            + td_price("$0.20")
            + td_price("$4.00")
            + td_action()
            + "</tr>"
        ),
    ]
    feed_page(monkeypatch, section_page(table_html(rows)))
    with pytest.raises(FetchError, match="rowspan"):
        detector.detect(make_cfg())


def test_data_model_id_outside_model_cell_raises(monkeypatch):
    cells = [
        td_model("vendor/model"),
        "<td>Tier <a data-model-id='vendor/rogue'>rogue</a></td>",
        td_context(),
        td_price("$1.00"),
        td_plain("-"),
        td_price("-"),
        td_price("$2.00"),
        td_action(),
    ]
    feed_page(monkeypatch, section_page(table_html([f"<tr>{''.join(cells)}</tr>"])))
    with pytest.raises(FetchError, match="data-model-id"):
        detector.detect(make_cfg())
    with pytest.raises(FetchError, match="data-model-id"):
        scraper.scrape(make_cfg(), "vendor/model")


def test_two_data_model_ids_in_one_model_cell_raise(monkeypatch):
    cell = "<td><a data-model-id='vendor/a'>A</a><a data-model-id='vendor/b'>B</a></td>"
    cells = [
        cell,
        td_plain("-"),
        td_context(),
        td_price("$1.00"),
        td_plain("-"),
        td_price("-"),
        td_price("$2.00"),
        td_action(),
    ]
    feed_page(monkeypatch, section_page(table_html([f"<tr>{''.join(cells)}</tr>"])))
    with pytest.raises(FetchError, match="data-model-id"):
        detector.detect(make_cfg())


def test_model_link_outside_model_column_raises(monkeypatch):
    rows = [
        (
            "<tr>"
            + td_model("vendor/a", rowspan=2)
            + td_plain("-")
            + td_context()
            + td_price("$1.00")
            + td_plain("-")
            + td_price("-")
            + td_price("$2.00")
            + "<td data-operation-column='true' rowspan='2'>More</td>"
            + "</tr>"
        ),
        (
            "<tr>"
            + td_model("vendor/b")
            + td_context()
            + td_price("$3.00")
            + td_plain("-")
            + td_price("-")
            + td_price("$4.00")
            + "</tr>"
        ),
    ]
    feed_page(monkeypatch, section_page(table_html(rows)))
    with pytest.raises(FetchError, match="data-model-id"):
        detector.detect(make_cfg())


def test_model_rowspan_without_actions_rowspan_raises(monkeypatch):
    rows = [
        (
            "<tr>"
            + td_model("vendor/two", rowspan=2)
            + td_plain("[1, 32K)")
            + td_context("262000")
            + td_price("$1.00")
            + td_plain("-")
            + td_price("$0.10")
            + td_price("$2.00")
            + td_action()
            + "</tr>"
        ),
        (
            "<tr>"
            + td_plain("[32K, 128K)")
            + td_context("262000")
            + td_price("$1.50")
            + td_plain("-")
            + td_price("$0.15")
            + td_price("$3.00")
            + td_action()
            + "</tr>"
        ),
    ]
    feed_page(monkeypatch, section_page(table_html(rows)))
    with pytest.raises(FetchError, match="rowspan"):
        detector.detect(make_cfg())


@pytest.mark.parametrize("tier", ["[1, 32K)", "", "Standard"])
def test_single_row_with_tier_other_than_dash_returns_none(monkeypatch, tier):
    row = data_row("vendor/tiered", tier=tier)
    feed_page(monkeypatch, section_page(table_html([row])))
    assert detector.detect(make_cfg()) == ["vendor/tiered"]
    assert scraper.scrape(make_cfg(), "vendor/tiered") is None


def test_tier_rows_with_blank_model_cells_return_none(monkeypatch, caplog):
    rows = [
        data_row("vendor/tiered", tier="[1, 32K)"),
        blank_model_row("[32K, 128K)"),
    ]
    feed_page(monkeypatch, section_page(table_html(rows)))
    with caplog.at_level(logging.WARNING):
        assert detector.detect(make_cfg()) == ["vendor/tiered"]
    assert scraper.scrape(make_cfg(), "vendor/tiered") is None
    assert len(caplog.records) == 1
    assert "row 2" in caplog.records[0].getMessage()


def test_blank_model_tier_row_beside_priced_row_returns_none(monkeypatch):
    rows = [data_row("vendor/tiered"), blank_model_row("[32K, 128K)")]
    feed_page(monkeypatch, section_page(table_html(rows)))
    assert scraper.scrape(make_cfg(), "vendor/tiered") is None


@pytest.mark.parametrize("two_tbodies", [False, True])
def test_model_listed_in_two_separate_rows_raises(monkeypatch, two_tbodies):
    rows = [data_row("vendor/dup"), data_row("vendor/dup")]
    table = table_html_groups([rows[0]], [rows[1]]) if two_tbodies else table_html(rows)
    feed_page(monkeypatch, section_page(table))
    assert detector.detect(make_cfg()) == ["vendor/dup"]
    with pytest.raises(FetchError, match="vendor/dup"):
        scraper.scrape(make_cfg(), "vendor/dup")


@pytest.mark.parametrize("wrapper", ["cell", "row", "table"])
def test_price_cell_inside_del_wrapper_raises(monkeypatch, wrapper):
    cells = [
        td_model("vendor/model"),
        td_plain("-"),
        td_context(),
        td_price("$0.834"),
        td_plain("-"),
        td_price("-"),
        td_price("$2.00"),
        td_action(),
    ]
    row = f"<tr>{''.join(cells)}</tr>"
    if wrapper == "cell":
        cells[3] = f"<del>{cells[3]}</del>"
        table = table_html([f"<tr>{''.join(cells)}</tr>"])
    elif wrapper == "row":
        head = "".join(f"<th>{label}</th>" for label in HEADERS)
        table = f"<table><thead><tr>{head}</tr></thead><tbody><del>{row}</del></tbody></table>"
    else:
        table = f"<del>{table_html([row])}</del>"
    feed_page(monkeypatch, section_page(table))
    with pytest.raises(FetchError, match="price cell inside <del>"):
        scraper.scrape(make_cfg(), "vendor/model")


@pytest.mark.parametrize(
    "input_cell, output_cell",
    [
        ("<td>-</td>", "<td>-</td>"),
        ("<td>-</td>", "<td><span>$2.00</span></td>"),
        ("<td><span>$1.00</span></td>", "<td>-</td>"),
        ("<td></td>", "<td>-</td>"),
        ("<td>-</td>", "<td></td>"),
        ("<td></td>", "<td></td>"),
    ],
)
def test_unreadable_cache_read_raises_whatever_input_output_hold(
    monkeypatch, input_cell, output_cell
):
    cells = [
        td_model("vendor/model"),
        td_plain("-"),
        td_context(),
        input_cell,
        td_plain("-"),
        td_price("$abc"),
        output_cell,
        td_action(),
    ]
    feed_page(monkeypatch, section_page(table_html([f"<tr>{''.join(cells)}</tr>"])))
    with pytest.raises(FetchError, match="vendor/model"):
        scraper.scrape(make_cfg(), "vendor/model")


@pytest.mark.parametrize(
    "axis, expected",
    [
        ("input", None),
        ("output", None),
        (
            "cache_read",
            Pricing(
                input_cost_per_token=1.00 / 1e6,
                output_cost_per_token=2.00 / 1e6,
                mode="chat",
                max_tokens_in=1048576,
                cache_read_cost_per_token=None,
            ),
        ),
    ],
)
def test_scrape_blank_price_cell(monkeypatch, axis, expected):
    cells = [
        td_model("vendor/model"),
        td_plain("-"),
        td_context(),
        td_price("$1.00"),
        td_plain("-"),
        td_price("-"),
        td_price("$2.00"),
        td_action(),
    ]
    cells[{"input": 3, "cache_read": 5, "output": 6}[axis]] = "<td></td>"
    feed_page(monkeypatch, section_page(table_html([f"<tr>{''.join(cells)}</tr>"])))
    assert scraper.scrape(make_cfg(), "vendor/model") == expected


@pytest.mark.parametrize("value", ["", "   "])
def test_blank_data_model_id_is_skipped_with_row_warning(monkeypatch, caplog, value):
    blank = (
        f"<tr><td><a data-model-id='{value}' href='/x'>blank</a></td>"
        + td_plain("-")
        + td_context()
        + td_price("$1.00")
        + td_plain("-")
        + td_price("-")
        + td_price("$2.00")
        + td_action()
        + "</tr>"
    )
    feed_page(monkeypatch, section_page(table_html([blank, data_row("vendor/model")])))
    with caplog.at_level(logging.WARNING):
        assert detector.detect(make_cfg()) == ["vendor/model"]
    assert [record.getMessage() for record in caplog.records] == [
        "detect skip for novita: model cell without data-model-id on row 1 "
        f"'blank - ctx $1.00 - - $2.00 More' on {PAGE_URL}"
    ]


def test_two_tier_model_returns_none(monkeypatch):
    rows = [
        (
            "<tr>"
            + td_model("vendor/two", rowspan=2)
            + td_plain("[1, 32K)")
            + td_context("262000")
            + td_price("$1.00")
            + td_plain("-")
            + td_price("$0.10")
            + td_price("$2.00")
            + "<td data-operation-column='true' rowspan='2'>More</td>"
            + "</tr>"
        ),
        (
            "<tr>"
            + td_plain("[32K, 128K)")
            + td_context("262000")
            + td_price("$1.50")
            + td_plain("-")
            + td_price("$0.15")
            + td_price("$3.00")
            + "</tr>"
        ),
    ]
    feed_page(monkeypatch, section_page(table_html(rows)))
    assert detector.detect(make_cfg()) == ["vendor/two"]
    assert scraper.scrape(make_cfg(), "vendor/two") is None


def test_max_rowspan_tiered_model_is_accepted(monkeypatch):
    first = (
        "<tr>"
        + td_model("vendor/many", rowspan=1000)
        + td_plain("[1, 2K)")
        + td_context("2048")
        + td_price("$1.00")
        + td_plain("-")
        + td_price("-")
        + td_price("$2.00")
        + "<td data-operation-column='true' rowspan='1000'>More</td>"
        + "</tr>"
    )
    rest = "<tr><td>tier</td><td>-</td><td>$1</td><td>-</td><td>-</td><td>$2</td></tr>"
    rows = [first] + [rest] * 999
    feed_page(monkeypatch, section_page(table_html(rows)))
    assert detector.detect(make_cfg()) == ["vendor/many"]
    assert scraper.scrape(make_cfg(), "vendor/many") is None


def test_explicit_single_spans_are_accepted(monkeypatch):
    cells = [
        td_model("vendor/model").replace("<td", "<td rowspan='1' colspan='1'", 1),
        td_plain("-"),
        td_context(),
        td_price("$1.00").replace("<td", "<td colspan='1'", 1),
        td_plain("-"),
        td_price("-"),
        td_price("$2.00"),
        td_action(),
    ]
    feed_page(monkeypatch, section_page(table_html([f"<tr>{''.join(cells)}</tr>"])))
    assert detector.detect(make_cfg()) == ["vendor/model"]
    assert scraper.scrape(make_cfg(), "vendor/model") == Pricing(
        input_cost_per_token=1.00 / 1e6,
        output_cost_per_token=2.00 / 1e6,
        mode="chat",
        max_tokens_in=1048576,
        cache_read_cost_per_token=None,
    )
