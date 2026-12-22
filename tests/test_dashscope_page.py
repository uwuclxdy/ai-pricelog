from __future__ import annotations

from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from ai_pricelog import store
from ai_pricelog.config import ProviderCfg
from ai_pricelog.detectors import dashscope_page as dashscope_detect
from ai_pricelog.pricing import to_mtok
from ai_pricelog.scrapers import dashscope_page as dashscope_scrape
from ai_pricelog.validate import load_schema_keys, validate_row
from ai_pricelog.web import FetchError

FIXTURES = Path(__file__).parent / "fixtures" / "dashscope_page"
ROOT = Path(__file__).resolve().parents[1]
SCHEMA_KEYS = load_schema_keys(ROOT)
CN_URL = "https://help.aliyun.com/zh/model-studio/text-generation-model/"
EN_URL = "https://www.alibabacloud.com/help/en/model-studio/model-pricing"
# the 2026-08-19 capture: `Input price` / `Output price` headers, every cell
# in its grid position
OLD_EN_FIXTURE = "model-pricing-intl-2026-08-19.html"
# the 2026-12-22 live capture with its `<script>` elements and the `<html>`
# `traceid` attribute dropped and no other byte changed: the only watched
# promo cells print the `NN% discount` marker
LIVE_EN_FIXTURE = "model-pricing-intl-2026-12-22.html"
VERSION = 4

# the 14 ids PR #839 proposed as delisted, at their removal-snapshot rates
# (their last priced rows on c9a9e682, USD per 1M tokens)
FALSE_REMOVALS = {
    "glm-5.2-fast-preview": (2.8, 8.8),
    "qwen3-coder-flash-2025-07-28": (0.3, 1.5),
    "qwen3.5-flash-2026-02-23": (0.1, 0.4),
    "qwen3.5-plus-2026-02-15": (0.4, 2.4),
    "qwen3.6-27b": (0.6, 3.6),
    "qwen3.6-flash-2026-04-16": (0.25, 1.5),
    "qwen3.6-plus-2026-04-02": (0.5, 3.0),
    "qwen3.7-flash-2026-07-15": (0.03, 0.13),
    "qwen3.7-max-2026-05-17": (2.5, 7.5),
    "qwen3.7-max-2026-05-20": (2.5, 7.5),
    "qwen3.7-max-2026-06-08": (2.5, 7.5),
    "qwen3.7-max-preview": (2.5, 7.5),
    "qwen3.7-plus-2026-05-26": (0.4, 1.6),
    "qwen3.8-max-0902": (2.0, 6.0),
}

# every dashscope id whose latest row on c9a9e682 is not removed, at that
# row's rates (USD per 1M tokens)
LIVE_STORED = {
    "deepseek-v4.1-flash-1017": (0.3, 1.2),
    "glm-5.2-fast-preview": (2.8, 8.8),
    "glm-5.3": (1.4, 4.4),
    "kimi-k3": (3.0, 15.0),
    "kimi-k3.1-pro": (2.0, 10.0),
    "qwen-flash": (0.05, 0.4),
    "qwen-flash-character": (0.05, 0.4),
    "qwen-max": (1.6, 6.4),
    "qwen-mt-flash": (0.16, 0.49),
    "qwen-mt-lite": (0.12, 0.36),
    "qwen-mt-plus": (2.46, 7.37),
    "qwen-plus": (0.4, 1.2),
    "qwen-plus-character": (0.5, 1.4),
    "qwen-plus-character-ja": (0.5, 1.4),
    "qwen3-coder-flash": (0.3, 1.5),
    "qwen3-coder-flash-2025-07-28": (0.3, 1.5),
    "qwen3.5-122b-a10b": (0.4, 3.2),
    "qwen3.5-27b": (0.3, 2.4),
    "qwen3.5-35b-a3b": (0.25, 2.0),
    "qwen3.5-397b-a17b": (0.6, 3.6),
    "qwen3.5-flash": (0.1, 0.4),
    "qwen3.5-flash-2026-02-23": (0.1, 0.4),
    "qwen3.5-plus": (0.4, 2.4),
    "qwen3.5-plus-2026-02-15": (0.4, 2.4),
    "qwen3.6-27b": (0.6, 3.6),
    "qwen3.6-35b-a3b": (0.375, 2.25),
    "qwen3.6-flash": (0.25, 1.5),
    "qwen3.6-flash-2026-04-16": (0.25, 1.5),
    "qwen3.6-plus": (0.5, 3.0),
    "qwen3.6-plus-2026-04-02": (0.5, 3.0),
    "qwen3.7-flash": (0.03, 0.13),
    "qwen3.7-flash-2026-07-15": (0.03, 0.13),
    "qwen3.7-max": (2.5, 7.5),
    "qwen3.7-max-2026-05-17": (2.5, 7.5),
    "qwen3.7-max-2026-05-20": (2.5, 7.5),
    "qwen3.7-max-2026-06-08": (2.5, 7.5),
    "qwen3.7-max-preview": (2.5, 7.5),
    "qwen3.7-plus": (0.4, 1.6),
    "qwen3.7-plus-2026-05-26": (0.4, 1.6),
    "qwen3.8-flash": (0.15, 0.47),
    "qwen3.8-max": (2.0, 6.0),
    "qwen3.8-max-0902": (2.0, 6.0),
    "qwen4-max": (1.5, 4.5),
}

# the 2026-11-18 CN text-generation page, in page order
CN_IDS = [
    "qwen4-max",
    "qwen3.8-flash",
    "qwen3.7-plus",
    "deepseek-v4.1-flash-1017",
    "glm-5.3",
    "kimi-k3.1-pro",
    "kimi-k3",
    "MiniMax-M3.1-Flash",
    "mimo-v2.6-pro-ultraspeed",
    "step-5-preview",
    "qwen3.8-max",
    "qwen3.7-max",
    "qwen3.7-flash",
    "qwen3.6-plus",
    "qwen3.6-flash",
    "qwen3.6-35b-a3b",
    "qwen3.5-plus",
    "qwen3.5-flash",
    "qwen3.5-397b-a17b",
    "qwen3.5-122b-a10b",
    "qwen3.5-27b",
    "qwen3.5-35b-a3b",
    "qwen3-coder-flash",
    "qwen-mt-plus",
    "qwen-mt-flash",
    "qwen-mt-lite",
    "qwen-long",
    "qwen-plus-character",
    "qwen-plus-character-ja",
    "qwen-flash-character",
    "qwen-plus",
    "qwen-max",
    "qwen-flash",
    "deepseek-r1-distill-llama-70b",
    "deepseek-r1-distill-qwen-1.5b",
]

# the ids the 2026-11-18 EN fixture prices on an International row, page order
EN_PRICED_IDS = [
    "qwen4-max",
    "qwen3.8-max",
    "qwen3.8-max-0902",
    "qwen3.7-max",
    "qwen3.7-max-2026-06-08",
    "qwen3.7-max-2026-05-20",
    "qwen3.7-max-preview",
    "qwen3.7-max-2026-05-17",
    "qwen-max",
    "qwen3.7-plus",
    "qwen3.7-plus-2026-05-26",
    "qwen3.6-plus",
    "qwen3.6-plus-2026-04-02",
    "qwen3.5-plus",
    "qwen3.5-plus-2026-04-20",
    "qwen3.5-plus-2026-02-15",
    "qwen-plus",
    "qwen-plus-latest",
    "qwen-plus-2025-12-01",
    "qwen-plus-2025-07-14",
    "qwen-plus-2025-04-28",
    "qwen-plus-2025-01-25",
    "qwen3.8-flash",
    "qwen3.7-flash",
    "qwen3.7-flash-2026-07-15",
    "qwen3.6-flash",
    "qwen3.6-flash-2026-04-16",
    "qwen3.5-flash",
    "qwen3.5-flash-2026-02-23",
    "qwen-flash",
    "qwen-flash-2025-07-28",
    "qwen3-coder-flash",
    "qwen3-coder-flash-2025-07-28",
    "qwen-mt-plus",
    "qwen-mt-flash",
    "qwen-mt-lite",
    "qwen3.6-35b-a3b",
    "qwen3.6-27b",
    "qwen3.5-397b-a17b",
    "qwen3.5-122b-a10b",
    "qwen3.5-27b",
    "qwen3.5-35b-a3b",
    "deepseek-v4.1-flash-1017",
    "deepseek-v4.1-flash",
    "deepseek-v4-pro-0813",
    "deepseek-v4-flash-0731",
    "kimi-k3",
    "kimi-k3.1-pro",
    "glm-5.3",
    "glm-5.2-fast-preview",
    "glm-5.3-prime",
    "qwen-image-3.0-pro",
    "qwen-image-3.0",
    "qwen-plus-character",
    "qwen-flash-character",
    "qwen-plus-character-ja",
]

# the ids `detect_priced` lists on the 2026-08-19 capture, page order
OLD_EN_PRICED_IDS = [
    "qwen3.7-plus",
    "qwen3.7-plus-2026-05-26",
    "qwen3.6-plus",
    "qwen3.6-plus-2026-04-02",
    "qwen3.5-plus",
    "qwen3.5-plus-2026-04-20",
    "qwen3.5-plus-2026-02-15",
    "qwen-plus",
    "qwen-plus-latest",
    "qwen-plus-2025-12-01",
    "qwen-plus-2025-09-11",
    "qwen-plus-2025-07-28",
    "qwen-plus-2025-07-14",
    "qwen-plus-2025-04-28",
    "qwen-plus-2025-01-25",
    "glm-5.2-fast-preview",
]

# the ids `detect_priced` lists on the 2026-12-22 live capture, page order
LIVE_EN_PRICED_IDS = [
    "qwen4-max",
    "qwen3.8-max",
    "qwen3.8-max-0902",
    "qwen3.7-max",
    "qwen3.7-max-2026-06-08",
    "qwen3.7-max-2026-05-20",
    "qwen3.7-max-preview",
    "qwen3.7-max-2026-05-17",
    "qwen-max",
    "qwen3.7-plus",
    "qwen3.7-plus-2026-05-26",
    "qwen3.6-plus",
    "qwen3.6-plus-2026-04-02",
    "qwen3.5-plus",
    "qwen3.5-plus-2026-04-20",
    "qwen3.5-plus-2026-02-15",
    "qwen-plus",
    "qwen-plus-latest",
    "qwen-plus-2025-12-01",
    "qwen-plus-2025-07-14",
    "qwen-plus-2025-04-28",
    "qwen-plus-2025-01-25",
    "qwen3.8-flash",
    "qwen3.7-flash",
    "qwen3.7-flash-2026-07-15",
    "qwen3.6-flash",
    "qwen3.6-flash-2026-04-16",
    "qwen3.5-flash",
    "qwen3.5-flash-2026-02-23",
    "qwen-flash",
    "qwen-flash-2025-07-28",
    "qwen3.8-omni-flash",
    "qwen3.5-omni-plus",
    "qwen3.5-omni-plus-2026-03-15",
    "qwen3.5-omni-flash",
    "qwen3.5-omni-flash-2026-03-15",
    "qwen3-omni-flash",
    "qwen3.5-omni-plus-realtime",
    "qwen3.5-omni-plus-realtime-2026-03-15",
    "qwen3.5-omni-flash-realtime",
    "qwen3.5-omni-flash-realtime-2026-03-15",
    "qwen3-omni-flash-realtime-2025-09-15",
    "qwen3-vl-plus",
    "qwen-vl-ocr",
    "qwen-vl-ocr-2025-11-20",
    "qwen3-coder-flash",
    "qwen3-coder-flash-2025-07-28",
    "qwen-mt-plus",
    "qwen-mt-flash",
    "qwen-mt-lite",
    "qwen4-35b-a3b",
    "qwen3.8-2.4t-a95b",
    "qwen3.8-27b",
    "qwen3.6-35b-a3b",
    "qwen3.6-27b",
    "qwen3.5-397b-a17b",
    "qwen3.5-122b-a10b",
    "qwen3.5-27b",
    "qwen3.5-35b-a3b",
    "deepseek-v4.1-flash-1017",
    "deepseek-v4.1-flash-1214",
    "deepseek-v4.1-flash",
    "deepseek-v4-pro-0813",
    "deepseek-v4-flash-0731",
    "kimi-k3.1-pro",
    "kimi-k3.1-pro-prime",
    "kimi-k3",
    "glm-5.4",
    "glm-5.3",
    "glm-5.2-fast-preview",
    "glm-5.3-prime",
    "qwen-image-3.0-pro",
    "qwen-image-3.0",
    "happywan-prime",
    "happywan",
    "qwen-audio-3.1-asr-flash",
    "qwen-audio-3.1-asr-flash-streaming",
    "qwen-audio-3.1-asr-flash-filetrans",
    "qwen-audio-3.1-realtime-plus",
    "qwen-audio-3.1-realtime-flash",
    "qwen-audio-3.0-realtime-plus",
    "qwen-audio-3.0-realtime-flash",
    "qwen3.8-livetranslate-flash-realtime",
    "qwen3.5-livetranslate-flash-realtime",
    "qwen3.5-livetranslate-flash-realtime-2026-05-19",
    "qwen3-livetranslate-flash",
    "qwen3-livetranslate-flash-2025-12-01",
    "qwen-plus-character",
    "qwen-flash-character",
    "qwen-plus-character-ja",
]


@pytest.fixture
def dashscope_cfg() -> ProviderCfg:
    return ProviderCfg(
        key="dashscope",
        provider="DashScope",
        detector="dashscope_page",
        detector_url=CN_URL,
        scraper="dashscope_page",
        scraper_url=EN_URL,
    )


def serve_pages(monkeypatch: pytest.MonkeyPatch, en: str = "model-pricing-intl.html") -> list[str]:
    """serve the CN fixture and the named EN fixture, parsed once; returns the
    fetched urls in order."""
    soups = {
        CN_URL: BeautifulSoup((FIXTURES / "textgen-cn.html").read_text(), "html.parser"),
        EN_URL: BeautifulSoup((FIXTURES / en).read_text(), "html.parser"),
    }
    fetched: list[str] = []

    def soup(url: str) -> BeautifulSoup:
        fetched.append(url)
        if url not in soups:
            raise AssertionError(f"unexpected url: {url}")
        return soups[url]

    monkeypatch.setattr(dashscope_detect, "fetch_soup", soup)
    monkeypatch.setattr(dashscope_scrape, "fetch_soup", soup)
    return fetched


def serve_html(monkeypatch: pytest.MonkeyPatch, html: str) -> None:
    soup = BeautifulSoup(html, "html.parser")
    monkeypatch.setattr(dashscope_detect, "fetch_soup", lambda url: soup)
    monkeypatch.setattr(dashscope_scrape, "fetch_soup", lambda url: soup)


def rates(cfg: ProviderCfg, model_id: str) -> tuple[float, float] | None:
    """the scraped rates per 1M tokens, rounded as the store rounds."""
    pricing = dashscope_scrape.scrape(cfg, model_id)
    if pricing is None:
        return None
    return (to_mtok(pricing.input_cost_per_token), to_mtok(pricing.output_cost_per_token))


def priced_ids(cfg: ProviderCfg) -> list[str]:
    """`detect_priced`, with its no-priced-row page break read as an empty list."""
    try:
        return dashscope_detect.detect_priced(cfg)
    except FetchError as exc:
        if "no priced International rows" in str(exc):
            return []
        raise


def pricing_table(rows: str, *, pattern: bool = False, scope: bool = True) -> str:
    header = "<td>Model ID</td>"
    if scope:
        header += "<td>Service Deployment Scope</td>"
    if pattern:
        header += "<td>Pattern</td>"
    header += (
        "<td>Input token range per request</td>"
        "<td>Input unit price (per million tokens)</td>"
        "<td>Output unit price (per million tokens)</td>"
        "<td>Free quota</td>"
    )
    return f"<table><tr>{header}</tr>{rows}</table>"


# --- the 2026-11-18 page ---------------------------------------------------


@pytest.mark.parametrize(
    ("model_id", "expected"),
    [("qwen4-max", (1.5, 4.5))] + [(model_id, rate) for model_id, rate in FALSE_REMOVALS.items()],
)
def test_scrape_prices_the_unit_price_page(dashscope_cfg, monkeypatch, model_id, expected):
    serve_pages(monkeypatch)
    assert rates(dashscope_cfg, model_id) == expected


def test_scrape_reads_rows_that_omit_a_grid_cell(dashscope_cfg, monkeypatch):
    # the International flash rows omit the `Pattern` cell and pad an empty
    # cell at the end, so positional indexing reads `1 million Tokens` as
    # the output rate; the token-range cell anchors the row instead
    serve_pages(monkeypatch)
    assert rates(dashscope_cfg, "qwen3.5-flash-2026-02-23") == (0.1, 0.4)
    assert rates(dashscope_cfg, "qwen3.6-flash-2026-04-16") == (0.25, 1.5)
    # the same table's rows that carry the `Pattern` cell keep their positions
    assert rates(dashscope_cfg, "qwen3.7-flash-2026-07-15") == (0.03, 0.13)
    assert rates(dashscope_cfg, "qwen3.8-flash") == (0.15, 0.47)


def test_scrape_omitted_cell_row_aligns_on_its_token_range(dashscope_cfg, monkeypatch):
    rows = (
        "<tr><td>qwen-full</td><td>International</td><td>Thinking mode</td>"
        "<td>0&lt;Token≤1M</td><td>$0.3</td><td>$0.9</td><td>None</td></tr>"
        "<tr><td>qwen-short</td><td>International</td>"
        "<td>0&lt;Token≤1M</td><td>$0.1</td><td>$0.4</td><td>1 million Tokens</td><td></td></tr>"
    )
    serve_html(monkeypatch, pricing_table(rows, pattern=True))
    assert rates(dashscope_cfg, "qwen-full") == (0.3, 0.9)
    assert rates(dashscope_cfg, "qwen-short") == (0.1, 0.4)


def test_scrape_never_aligns_a_price_onto_the_scope_cell(dashscope_cfg, monkeypatch):
    # a token-range cell sitting where the scope belongs would shift the
    # price columns onto the id and scope cells; such a row is skipped. the
    # scope cell carries an amount, so dropping the guard prices the row
    # from that cell and reds this test
    rows = (
        "<tr><td>qwen-x</td><td>International $0.99</td><td>$0.1</td><td>$0.4</td>"
        "<td>x</td><td>0&lt;Token≤1M</td><td></td></tr>"
    )
    html = (
        "<table><tr><td>Model ID</td><td>Service Deployment Scope</td>"
        "<td>Input unit price</td><td>Output unit price</td><td>Pattern</td>"
        "<td>Free quota</td><td>Input token range per request</td></tr>"
        f"{rows}</table>"
    )
    serve_html(monkeypatch, html)
    assert dashscope_scrape.scrape(dashscope_cfg, "qwen-x") is None


def test_scrape_takes_the_row_id_from_the_first_token_only(dashscope_cfg, monkeypatch):
    # the alias row's note names the dated id; the dated id prices from its
    # own row, never from the alias row's promo cells
    serve_pages(monkeypatch)
    assert rates(dashscope_cfg, "qwen3.7-plus-2026-05-26") == (0.4, 1.6)


# --- promo cells: the rate in force -----------------------------------------


def test_scrape_promo_list_amount_records_the_discounted_rate(dashscope_cfg, monkeypatch):
    # `Original$0.4 (20% off for a limited time)`: 0.4 x 80 / 100
    serve_pages(monkeypatch)
    assert rates(dashscope_cfg, "qwen3.7-plus") == (0.32, 1.28)


def test_scrape_old_list_price_promo_records_the_discounted_rate(dashscope_cfg, monkeypatch):
    # `List price $0.4 Limited-time 20% off`, the 2026-08-19 spelling
    serve_pages(monkeypatch, en=OLD_EN_FIXTURE)
    assert rates(dashscope_cfg, "qwen3.7-plus") == (0.32, 1.28)


def test_scrape_discount_marker_records_the_discounted_rate(dashscope_cfg, monkeypatch):
    # the 2026-12-22 live capture: `Original $0.4 (limited-time 20% discount)`
    # and `Original $1.6 (limited-time 20% discount)`
    serve_pages(monkeypatch, en=LIVE_EN_FIXTURE)
    assert rates(dashscope_cfg, "qwen3.7-plus") == (0.32, 1.28)


def test_scrape_discount_marker_prices_both_cells(dashscope_cfg, monkeypatch):
    rows = (
        "<tr><td>qwen-x</td><td>International</td><td>0&lt;Token≤1M</td>"
        "<td>Original $0.4 (limited-time 20% discount)</td>"
        "<td>Original $1.6 (limited-time 20% discount)</td><td>None</td></tr>"
    )
    serve_html(monkeypatch, pricing_table(rows))
    assert rates(dashscope_cfg, "qwen-x") == (0.32, 1.28)


# --- peak and off-peak cells: the off-peak base and a peak override ----------

# the 2026-11-18 EN capture's four scheduled ids: (off-peak base, peak
# override) USD per 1M tokens, as the cells print them
PEAK_CELL_IDS = {
    "deepseek-v4.1-flash-1017": ((0.15, 0.6), (0.3, 1.2)),
    "deepseek-v4.1-flash": ((0.15, 0.6), (0.3, 1.2)),
    "deepseek-v4-pro-0813": ((0.66, 1.98), (1.32, 3.96)),
    "deepseek-v4-flash-0731": ((0.22, 0.66), (0.44, 1.32)),
}
# the capture's note: off-peak 22:00-08:00 UTC+8, so peak 08:00-22:00 UTC+8 =
# 00:00-14:00 UTC
PEAK_WINDOW = [0, 1400]
OFF_PEAK_NOTE = (
    "<p>Some models are billed at peak and off-peak rates (see the peak and"
    " off-peak unit prices marked in the table below): Peak hours are from"
    " 08:00 to 22:00 (UTC+8), and off-peak hours are from 22:00 to 08:00 the"
    " next day (UTC+8).</p>"
)


def schedule_page(cell_in: str, cell_out: str, note: str = OFF_PEAK_NOTE) -> str:
    rows = (
        "<tr><td>qwen-x</td><td>International</td><td>0&lt;Token≤1M</td>"
        f"<td>{cell_in}</td><td>{cell_out}</td><td>None</td></tr>"
    )
    return note + pricing_table(rows)


def test_scrape_peak_cells_store_the_off_peak_base_and_a_peak_override(dashscope_cfg, monkeypatch):
    serve_pages(monkeypatch)
    for model_id, (off_peak, peak) in PEAK_CELL_IDS.items():
        pricing = dashscope_scrape.scrape(dashscope_cfg, model_id)
        assert pricing is not None
        row = store.build_row("dashscope", model_id, pricing, "2026-11-18", EN_URL, VERSION)
        assert row["rates"] == {"input": off_peak[0], "output": off_peak[1]}
        assert row["overrides"] == [
            {
                "rates": {"input": peak[0], "output": peak[1]},
                "when": {"window": PEAK_WINDOW, "timezone": "UTC"},
            }
        ]


@pytest.mark.parametrize(
    ("note", "windows"),
    [
        # off-peak 02:00-04:00 UTC+8 = 18:00-20:00 UTC, so peak 20:00-18:00
        # past midnight splits into two same-day entries
        ("<p>Off-peak hours are from 02:00 to 04:00 (UTC+8).</p>", [[2000, 2400], [0, 1800]]),
        # off-peak 02:00-14:00 UTC+8 = 18:00-06:00 UTC, so peak 06:00-18:00
        ("<p>Off-peak hours are from 02:00 to 14:00 (UTC+8).</p>", [[600, 1800]]),
        # off-peak 08:00-12:00 UTC+8 = 00:00-04:00 UTC, so peak 04:00-24:00:
        # the midnight start drops the empty `[0, 0]` entry
        ("<p>Off-peak hours are from 08:00 to 12:00 (UTC+8).</p>", [[400, 2400]]),
    ],
)
def test_scrape_peak_window_derives_from_the_pages_stated_hours(
    dashscope_cfg, monkeypatch, note, windows
):
    serve_html(
        monkeypatch, schedule_page("Peak $0.3 Off-peak $0.15", "Peak $0.9 Off-peak $0.5", note)
    )
    pricing = dashscope_scrape.scrape(dashscope_cfg, "qwen-x")
    assert pricing is not None
    row = store.build_row("dashscope", "qwen-x", pricing, "2026-11-18", EN_URL, VERSION)
    assert row["rates"] == {"input": 0.15, "output": 0.5}
    assert [override["when"]["window"] for override in row["overrides"]] == windows
    assert [override["rates"] for override in row["overrides"]] == [
        {"input": 0.3, "output": 0.9}
    ] * len(windows)


@pytest.mark.parametrize(
    "note",
    [
        # the note is gone from a page whose cells still print both amounts
        "",
        "<p>Off-peak hours are next to the price.</p>",
        "<p>Off-peak hours are from 02:00 to 04:00 (UTC+X).</p>",
        "<p>Off-peak hours are from 25:00 to 04:00 (UTC+8).</p>",
        "<p>Off-peak hours are from 22:00 to 08:60 (UTC+8).</p>",
        "<p>Off-peak hours are from 22:00 to 08:00 the next day (UTC+15).</p>",
        # the zone must print an explicit `+N` offset
        "<p>Off-peak hours are from 22:00 to 08:00 the next day (UTC +8).</p>",
        "<p>Off-peak hours are from 22:00 to 08:00 the next day (UTC 8).</p>",
        "<p>Off-peak hours are from 22:00 to 08:00 the next day (UTC-8).</p>",
        "<p>Off-peak hours are from 22:00 to 08:00 the next day (UTC).</p>",
        "<p>Off-peak hours are from 22:00 to 08:00 the next day (UTC+5:30).</p>",
        "<p>Off-peak hours are from 22:00 to 08:00 the next day (UTC−8).</p>",
        "<p>Off-peak hours are from 22:00 to 08:00 the next day (UTC＋8).</p>",
        # equal hours name no peak window
        "<p>Off-peak hours are from 22:00 to 22:00 (UTC+8).</p>",
        # the peak table's sentence is gone; the promo notes' form stays
        "<p>Off-peak hours are 22:00 to 8:00 the next day in UTC+8, and all"
        " other hours are peak hours, based on the billing time.</p>",
        # the peak table's sentence is reworded beside the promo notes
        "<p>Peak hours: 09:00-21:00 (UTC+8); off-peak hours: 21:00-09:00 (UTC+8).</p>"
        "<p>Off-peak hours are 22:00 to 8:00 the next day in UTC+8, and all"
        " other hours are peak hours, based on the billing time.</p>",
        # the sentence states the peak hours too, and they disagree with the
        # off-peak complement (22:00-08:00 UTC+8 leaves 00:00-14:00 UTC)
        "<p>Peak hours are from 09:00 to 21:00 (UTC+8), and off-peak hours are"
        " from 22:00 to 08:00 the next day (UTC+8).</p>",
        "<p>Peak hours are from 00:00 to 23:59 (UTC+8), and off-peak hours are"
        " from 22:00 to 08:00 the next day (UTC+8).</p>",
        # the peak half is read only in the `, and ` sentence form; the same
        # hours joined or placed any other way raise rather than read
        "<p>Peak hours are from 08:00 to 22:00 (UTC+8); off-peak hours are from"
        " 22:00 to 08:00 the next day (UTC+8).</p>",
        "<p>Peak hours are from 08:00 to 22:00 (UTC+8) and off-peak hours are from"
        " 22:00 to 08:00 the next day (UTC+8).</p>",
        "<p>Off-peak hours are from 22:00 to 08:00 the next day (UTC+8), and peak"
        " hours are from 08:00 to 22:00 (UTC+8).</p>",
        "<p>Off-peak hours are from 22:00 to 08:00 the next day (UTC+8).</p>"
        "<p>Peak hours are from 08:00 to 22:00 (UTC+8).</p>",
    ],
)
def test_scrape_peak_cells_without_a_readable_off_peak_note_raise(dashscope_cfg, monkeypatch, note):
    serve_html(
        monkeypatch, schedule_page("Peak $0.3 Off-peak $0.15", "Peak $0.9 Off-peak $0.5", note)
    )
    with pytest.raises(FetchError, match="qwen-x"):
        dashscope_scrape.scrape(dashscope_cfg, "qwen-x")


@pytest.mark.parametrize(
    "cell",
    [
        "Peak $0.3",
        "Peak $0.3 Off-peak $0.15 $0.2",
        "Peak $0.3 Off-peak $0.15 Cache hit input: $0.2",
        "Peak $0.30 Peak $0.3 Off-peak $0.15",
        "Original$0.3 Off-peak $0.15",
        "Peak $0.3 Off-peak $0.15 $1234567890123",
        # an off-peak amount with no peak amount: no schedule, and a raise
        # rather than an index error
        "Standard $0.3 Off-peak $0.15",
        # the audio rows' amount form names no schedule
        "Peak 0.3 USD/million tokens Off-peak 0.15 USD/million tokens",
    ],
)
def test_scrape_unreadable_peak_cell_raises(dashscope_cfg, monkeypatch, cell):
    serve_html(monkeypatch, schedule_page(cell, "Peak $0.9 Off-peak $0.5"))
    with pytest.raises(FetchError, match="qwen-x"):
        dashscope_scrape.scrape(dashscope_cfg, "qwen-x")


def test_scrape_row_with_one_scheduled_cell_raises(dashscope_cfg, monkeypatch):
    serve_html(monkeypatch, schedule_page("Peak $0.3 Off-peak $0.15", "$0.9"))
    with pytest.raises(FetchError, match="mixed peak and off-peak cells for qwen-x"):
        dashscope_scrape.scrape(dashscope_cfg, "qwen-x")


def test_scrape_two_stated_schedules_raise(dashscope_cfg, monkeypatch):
    serve_html(
        monkeypatch,
        "<p>Off-peak hours are from 22:00 to 08:00 the next day (UTC+8).</p>"
        "<p>Off-peak hours are from 02:00 to 04:00 (UTC+8).</p>"
        + schedule_page("Peak $0.3 Off-peak $0.15", "Peak $0.9 Off-peak $0.5", note=""),
    )
    with pytest.raises(FetchError, match="more than one off-peak"):
        dashscope_scrape.scrape(dashscope_cfg, "qwen-x")


@pytest.mark.parametrize(
    ("cell_in", "cell_out"),
    [
        # a discount marker beside the pair
        ("Peak $0.3 Off-peak $0.15 (limited-time 50% off)", "Peak $0.9 Off-peak $0.5 (50% off)"),
        (
            "Peak $0.3 Off-peak $0.15 (limited-time 50% discount)",
            "Peak $0.9 Off-peak $0.5 (50% discount)",
        ),
        # a list label that places no amount
        ("Peak $0.3 Off-peak $0.15 Original", "Peak $0.9 Off-peak $0.5 Original"),
    ],
)
def test_scrape_a_marked_peak_cell_raises(dashscope_cfg, monkeypatch, cell_in, cell_out):
    serve_html(monkeypatch, schedule_page(cell_in, cell_out))
    with pytest.raises(FetchError, match="qwen-x"):
        dashscope_scrape.scrape(dashscope_cfg, "qwen-x")


def test_scrape_a_suffix_form_peak_pair_raises(dashscope_cfg, monkeypatch):
    # a pair in the audio rows' amount form names no schedule: the label
    # starts the check and the `$`-only grammar then raises
    serve_html(
        monkeypatch,
        schedule_page(
            "Peak 0.3 USD/million tokens Off-peak 0.15 USD/million tokens",
            "Peak 0.9 USD/million tokens Off-peak 0.5 USD/million tokens",
        ),
    )
    with pytest.raises(FetchError, match="qwen-x"):
        dashscope_scrape.scrape(dashscope_cfg, "qwen-x")


@pytest.mark.parametrize(
    ("cell_in", "cell_out"),
    [
        # a colon or a bracket between a label and its amount still names a
        # schedule, so the pair raises instead of reading the peak amount as
        # the all-day base
        ("Peak: $0.3 Off-peak: $0.15", "Peak: $0.9 Off-peak: $0.5"),
        ("$0.3 (peak) $0.15 (off-peak)", "$0.9 (peak) $0.5 (off-peak)"),
        # a hyphen-prefixed label still names a schedule
        ("x-peak $0.3 x-off-peak $0.15", "x-peak $0.9 x-off-peak $0.5"),
        # an inflected or glued peak word still names a schedule
        ("$0.3 (peaks) $0.15", "$0.9 (peaks) $0.5"),
        ("Offpeak $0.3 Offpeak $0.15", "Offpeak $0.9 Offpeak $0.5"),
    ],
)
def test_scrape_a_peak_pair_in_another_label_form_raises(
    dashscope_cfg, monkeypatch, cell_in, cell_out
):
    serve_html(monkeypatch, schedule_page(cell_in, cell_out))
    with pytest.raises(FetchError, match="qwen-x"):
        dashscope_scrape.scrape(dashscope_cfg, "qwen-x")


def test_scrape_a_plain_row_builds_no_override(dashscope_cfg, monkeypatch):
    serve_pages(monkeypatch)
    pricing = dashscope_scrape.scrape(dashscope_cfg, "qwen4-max")
    assert pricing is not None
    row = store.build_row("dashscope", "qwen4-max", pricing, "2026-11-18", EN_URL, VERSION)
    assert row["rates"] == {"input": 1.5, "output": 4.5}
    assert "overrides" not in row


def test_scrape_only_the_peak_cell_ids_carry_a_schedule(dashscope_cfg, monkeypatch):
    serve_pages(monkeypatch)
    windows = {}
    for model_id in EN_PRICED_IDS:
        pricing = dashscope_scrape.scrape(dashscope_cfg, model_id)
        assert pricing is not None
        windows[model_id] = pricing.peak_windows
    carrying = {model_id for model_id, peak in windows.items() if peak}
    assert carrying == set(PEAK_CELL_IDS)
    assert {windows[model_id] for model_id in carrying} == {((0, 1400),)}


# --- the DeepSeek section's own schedule note -------------------------------

_EN_DASH = "\N{EN DASH}"
FIRST_WORDING_SENTENCE = (
    "Peak hours are from 08:00 to 22:00 (UTC+8), and off-peak hours are from"
    " 22:00 to 08:00 the next day (UTC+8)."
)
SECOND_WORDING_SENTENCE = (
    "Peak hours are 08:00 to 22:00 UTC+8, and off-peak hours are from 22:00 UTC+8"
    " to 08:00 the next day."
)
THIRD_WORDING_SENTENCE = (
    f"Peak hours are 9:00{_EN_DASH}12:00 and 14:00{_EN_DASH}18:00,"
    " Monday to Friday (UTC+8); all other times are off-peak hours."
)
WEEKEND_SENTENCE = (
    "Weekends (including makeup workdays) and Chinese public holidays are off-peak all day."
)
LIVE_SCHEDULE_PARAGRAPH = (
    "<p>Some models are billed by peak and off-peak pricing (see the peak and"
    " off-peak unit prices marked in the table below): "
    + THIRD_WORDING_SENTENCE
    + " "
    + WEEKEND_SENTENCE
    + "</p>"
)
LIVE_SWITCH_SENTENCE = (
    "DeepSeek-V4-Flash-0731 has been switched to peak and off-peak pricing since"
    " 00:00 on 2026-08-17."
)
WEEKDAY_DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday")
# the five DeepSeek ids on the 2026-12-22 live page: ((off-peak in, out), (peak in, out))
THIRD_WORDING_MODELS = {
    "deepseek-v4.1-flash-1017": ((0.15, 0.6), (0.3, 1.2)),
    "deepseek-v4.1-flash-1214": ((0.15, 0.6), (0.3, 1.2)),
    "deepseek-v4.1-flash": ((0.15, 0.6), (0.3, 1.2)),
    "deepseek-v4-pro-0813": ((0.66, 1.98), (1.32, 3.96)),
    "deepseek-v4-flash-0731": ((0.22, 0.66), (0.44, 1.32)),
}
FIRST_SECOND_WORDING_MODELS = (
    "deepseek-v4.1-flash-1017",
    "deepseek-v4.1-flash",
    "deepseek-v4-pro-0813",
    "deepseek-v4-flash-0731",
)


def third_sentence(windows: str, days: str = "Monday to Friday", zone: str = " (UTC+8)") -> str:
    return f"Peak hours are {windows}, {days}{zone}; all other times are off-peak hours."


def serve_mutated_fixture(
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    replacements: tuple[tuple[str, str], ...],
) -> None:
    html = (FIXTURES / name).read_text()
    for old, new in replacements:
        assert old in html
        html = html.replace(old, new, 1)
    serve_html(monkeypatch, html)


@pytest.mark.parametrize(("model_id", "expected"), THIRD_WORDING_MODELS.items())
def test_third_wording_sets_weekday_peak_windows_on_live_fixture(
    dashscope_cfg, monkeypatch, model_id, expected
):
    serve_pages(monkeypatch, en=LIVE_EN_FIXTURE)
    pricing = dashscope_scrape.scrape(dashscope_cfg, model_id)
    assert pricing is not None
    off_rates, peak_rates = expected
    assert pricing.peak_windows == ((100, 400), (600, 1000))
    assert pricing.peak_days == WEEKDAY_DAYS
    assert (
        to_mtok(pricing.input_cost_per_token),
        to_mtok(pricing.output_cost_per_token),
    ) == off_rates
    assert pricing.peak_input_cost_per_token is not None
    assert pricing.peak_output_cost_per_token is not None
    assert (
        to_mtok(pricing.peak_input_cost_per_token),
        to_mtok(pricing.peak_output_cost_per_token),
    ) == peak_rates
    row = store.build_row("dashscope", model_id, pricing, "2026-12-22", EN_URL, VERSION)
    assert row["rates"] == {"input": off_rates[0], "output": off_rates[1]}
    override = {
        "rates": {"input": peak_rates[0], "output": peak_rates[1]},
    }
    assert row["overrides"] == [
        {
            **override,
            "when": {"window": [100, 400], "days": list(WEEKDAY_DAYS), "timezone": "UTC"},
        },
        {
            **override,
            "when": {"window": [600, 1000], "days": list(WEEKDAY_DAYS), "timezone": "UTC"},
        },
    ]
    validate_row(row, SCHEMA_KEYS)


def test_first_and_second_wording_keep_everyday_peak_windows(dashscope_cfg, monkeypatch):
    for replacement in (None, SECOND_WORDING_SENTENCE):
        if replacement is None:
            serve_pages(monkeypatch)
        else:
            serve_mutated_fixture(
                monkeypatch, "model-pricing-intl.html", [(FIRST_WORDING_SENTENCE, replacement)]
            )
        for model_id in FIRST_SECOND_WORDING_MODELS:
            pricing = dashscope_scrape.scrape(dashscope_cfg, model_id)
            assert pricing is not None
            assert pricing.peak_windows == ((0, 1400),)
            assert pricing.peak_days == ()


def test_deepseek_note_is_read_from_its_own_table_section(dashscope_cfg, monkeypatch):
    html = (FIXTURES / LIVE_EN_FIXTURE).read_text()
    assert LIVE_SCHEDULE_PARAGRAPH in html
    assert LIVE_SWITCH_SENTENCE in html
    assert "Off-peak hours are from 22:00 to 8:00 the next day (UTC+8)" in html
    serve_html(monkeypatch, html.replace(LIVE_SCHEDULE_PARAGRAPH, "", 1))
    with pytest.raises(FetchError, match="deepseek-v4.1-flash-1017") as exc:
        dashscope_scrape.scrape(dashscope_cfg, "deepseek-v4.1-flash-1017")
    message = str(exc.value)
    assert "without an off-peak hours note" not in message
    assert LIVE_SWITCH_SENTENCE in message
    # the switch notice is the only remaining peak sentence: once it names no
    # peak either, the section has no note to point at
    without_peak = html.replace(LIVE_SCHEDULE_PARAGRAPH, "", 1).replace(
        LIVE_SWITCH_SENTENCE, "The prices changed on 2026-08-17.", 1
    )
    serve_html(monkeypatch, without_peak)
    with pytest.raises(FetchError, match="deepseek-v4.1-flash-1017") as exc:
        dashscope_scrape.scrape(dashscope_cfg, "deepseek-v4.1-flash-1017")
    assert "without an off-peak hours note" in str(exc.value)


@pytest.mark.parametrize(
    ("fixture", "replacements", "bad_sentence", "model_id"),
    [
        pytest.param(
            "model-pricing-intl.html",
            (
                (
                    FIRST_WORDING_SENTENCE,
                    "Peak hours: 09:00 to 21:00 (UTC+8), and off-peak hours are from"
                    " 22:00 to 08:00 the next day (UTC+8).",
                ),
            ),
            "Peak hours: 09:00 to 21:00 (UTC+8), and off-peak hours are from 22:00 to"
            " 08:00 the next day (UTC+8).",
            "deepseek-v4.1-flash",
            id="wrong-wording",
        ),
        pytest.param(
            "model-pricing-intl-2026-12-22.html",
            (
                (
                    THIRD_WORDING_SENTENCE,
                    third_sentence(
                        f"9:00{_EN_DASH}12:00 and 14:00{_EN_DASH}18:00", "Monday to Saturday"
                    ),
                ),
            ),
            third_sentence(f"9:00{_EN_DASH}12:00 and 14:00{_EN_DASH}18:00", "Monday to Saturday"),
            "deepseek-v4.1-flash-1017",
            id="another-day-set",
        ),
        pytest.param(
            "model-pricing-intl-2026-12-22.html",
            (
                (
                    THIRD_WORDING_SENTENCE,
                    third_sentence(f"9:00{_EN_DASH}12:00 and 14:00{_EN_DASH}18:00", zone=""),
                ),
            ),
            third_sentence(f"9:00{_EN_DASH}12:00 and 14:00{_EN_DASH}18:00", zone=""),
            "deepseek-v4.1-flash-1017",
            id="missing-offset",
        ),
        pytest.param(
            "model-pricing-intl-2026-12-22.html",
            (
                (
                    THIRD_WORDING_SENTENCE,
                    third_sentence(
                        f"9:00{_EN_DASH}12:00 and 14:00{_EN_DASH}18:00", zone=" (GMT+8)"
                    ),
                ),
            ),
            third_sentence(f"9:00{_EN_DASH}12:00 and 14:00{_EN_DASH}18:00", zone=" (GMT+8)"),
            "deepseek-v4.1-flash-1017",
            id="different-offset-form",
        ),
        pytest.param(
            "model-pricing-intl.html",
            (
                (
                    FIRST_WORDING_SENTENCE,
                    "Peak hours are 08:00 to 22:00 (UTC+8), and off-peak hours are from"
                    " 22:00 (UTC+8) to 08:00 the next day.",
                ),
            ),
            "Peak hours are 08:00 to 22:00 (UTC+8), and off-peak hours are from 22:00"
            " (UTC+8) to 08:00 the next day.",
            "deepseek-v4.1-flash",
            id="second-wording-parenthesized-offset",
        ),
        pytest.param(
            "model-pricing-intl-2026-12-22.html",
            (
                (
                    THIRD_WORDING_SENTENCE,
                    third_sentence(
                        f"9:00{_EN_DASH}12:00 and 14:00{_EN_DASH}18:00 and 19:00{_EN_DASH}20:00"
                    ),
                ),
            ),
            third_sentence(
                f"9:00{_EN_DASH}12:00 and 14:00{_EN_DASH}18:00 and 19:00{_EN_DASH}20:00"
            ),
            "deepseek-v4.1-flash-1017",
            id="third-window",
        ),
        pytest.param(
            "model-pricing-intl-2026-12-22.html",
            (
                (
                    THIRD_WORDING_SENTENCE,
                    third_sentence(f"9:00{_EN_DASH}13:00 and 12:00{_EN_DASH}18:00"),
                ),
            ),
            third_sentence(f"9:00{_EN_DASH}13:00 and 12:00{_EN_DASH}18:00"),
            "deepseek-v4.1-flash-1017",
            id="overlapping-windows",
        ),
        pytest.param(
            "model-pricing-intl-2026-12-22.html",
            (
                (
                    THIRD_WORDING_SENTENCE,
                    third_sentence(f"9:00{_EN_DASH}12:00 and 18:00{_EN_DASH}14:00"),
                ),
            ),
            third_sentence(f"9:00{_EN_DASH}12:00 and 18:00{_EN_DASH}14:00"),
            "deepseek-v4.1-flash-1017",
            id="backwards-window",
        ),
        pytest.param(
            "model-pricing-intl-2026-12-22.html",
            (
                (
                    THIRD_WORDING_SENTENCE,
                    third_sentence(f"14:00{_EN_DASH}18:00 and 9:00{_EN_DASH}12:00"),
                ),
            ),
            third_sentence(f"14:00{_EN_DASH}18:00 and 9:00{_EN_DASH}12:00"),
            "deepseek-v4.1-flash-1017",
            id="out-of-order-windows",
        ),
        pytest.param(
            "model-pricing-intl.html",
            (
                (
                    FIRST_WORDING_SENTENCE,
                    "Peak hours are from 09:00 to 21:00 (UTC+8), and off-peak hours are from"
                    " 22:00 to 08:00 the next day (UTC+8).",
                ),
            ),
            "Peak hours are from 09:00 to 21:00 (UTC+8), and off-peak hours are from 22:00"
            " to 08:00 the next day (UTC+8).",
            "deepseek-v4.1-flash",
            id="first-form-halves-disagree",
        ),
        pytest.param(
            "model-pricing-intl.html",
            (
                (
                    FIRST_WORDING_SENTENCE,
                    "Peak hours are 09:00 to 21:00 UTC+8, and off-peak hours are from 22:00"
                    " UTC+8 to 08:00 the next day.",
                ),
            ),
            "Peak hours are 09:00 to 21:00 UTC+8, and off-peak hours are from 22:00 UTC+8"
            " to 08:00 the next day.",
            "deepseek-v4.1-flash",
            id="second-form-halves-disagree",
        ),
        pytest.param(
            "model-pricing-intl-2026-12-22.html",
            ((WEEKEND_SENTENCE, "Saturdays are peak all day."),),
            "Saturdays are peak all day.",
            "deepseek-v4.1-flash-1017",
            id="extra-day-rule",
        ),
        pytest.param(
            "model-pricing-intl-2026-12-22.html",
            (
                (
                    THIRD_WORDING_SENTENCE,
                    f"{THIRD_WORDING_SENTENCE} Peak hours extend to 23:00 on Fridays.",
                ),
            ),
            "Peak hours extend to 23:00 on Fridays.",
            "deepseek-v4.1-flash-1017",
            id="extra-hour-rule",
        ),
        pytest.param(
            "model-pricing-intl.html",
            (
                (
                    FIRST_WORDING_SENTENCE,
                    f"{FIRST_WORDING_SENTENCE} Saturdays are off-peak all day.",
                ),
            ),
            "Saturdays are off-peak all day.",
            "deepseek-v4.1-flash",
            id="extra-day-rule-first-form",
        ),
    ],
)
def test_unrecognized_schedule_note_raises_naming_model_and_sentence(
    dashscope_cfg, monkeypatch, fixture, replacements, bad_sentence, model_id
):
    serve_mutated_fixture(monkeypatch, fixture, replacements)
    with pytest.raises(FetchError) as exc:
        dashscope_scrape.scrape(dashscope_cfg, model_id)
    message = str(exc.value)
    assert model_id in message
    assert bad_sentence in message


def schedule_with_extra(extra: str) -> str:
    return LIVE_SCHEDULE_PARAGRAPH.removesuffix("</p>") + f" {extra}</p>"


@pytest.mark.parametrize(
    "sentence",
    [
        pytest.param("Peak rates apply from 09:00 to 21:00 (UTC+8).", id="short-sentence"),
        pytest.param("Off-peak is 22:00 to 08:00 (UTC+8).", id="off-peak-is-wording"),
        pytest.param(
            f"Peak pricing applies Monday to Friday 9:00{_EN_DASH}12:00 and"
            f" 14:00{_EN_DASH}18:00 (UTC+8); all other times are off-peak.",
            id="weekday-wording",
        ),
    ],
)
def test_reworded_note_names_the_sentence_and_model(dashscope_cfg, monkeypatch, sentence):
    serve_mutated_fixture(
        monkeypatch, LIVE_EN_FIXTURE, [(LIVE_SCHEDULE_PARAGRAPH, f"<p>{sentence}</p>")]
    )
    with pytest.raises(FetchError) as exc:
        dashscope_scrape.scrape(dashscope_cfg, "deepseek-v4.1-flash-1017")
    message = str(exc.value)
    assert "deepseek-v4.1-flash-1017" in message
    assert sentence in message


@pytest.mark.parametrize(
    ("fixture", "replacements", "bad_sentence"),
    [
        pytest.param(
            LIVE_EN_FIXTURE,
            ((LIVE_SCHEDULE_PARAGRAPH, schedule_with_extra("Peak rates also apply on Sat.")),),
            "Peak rates also apply on Sat.",
            id="sat-abbreviation",
        ),
        pytest.param(
            LIVE_EN_FIXTURE,
            ((LIVE_SCHEDULE_PARAGRAPH, schedule_with_extra("Peak rates apply until midnight.")),),
            "Peak rates apply until midnight.",
            id="midnight",
        ),
        pytest.param(
            LIVE_EN_FIXTURE,
            ((LIVE_SCHEDULE_PARAGRAPH, schedule_with_extra("Peak pricing applies daily.")),),
            "Peak pricing applies daily.",
            id="daily",
        ),
        pytest.param(
            LIVE_EN_FIXTURE,
            ((LIVE_SCHEDULE_PARAGRAPH, schedule_with_extra("Peak pricing ends at noon.")),),
            "Peak pricing ends at noon.",
            id="noon",
        ),
        pytest.param(
            LIVE_EN_FIXTURE,
            (
                (
                    LIVE_SCHEDULE_PARAGRAPH,
                    schedule_with_extra("Peak rates apply from December 20 to January 5."),
                ),
            ),
            "Peak rates apply from December 20 to January 5.",
            id="month-dates",
        ),
        pytest.param(
            LIVE_EN_FIXTURE,
            ((LIVE_SCHEDULE_PARAGRAPH, schedule_with_extra("Peak pricing is off on Sun.")),),
            "Peak pricing is off on Sun.",
            id="sun-abbreviation",
        ),
        pytest.param(
            "model-pricing-intl.html",
            (
                (
                    FIRST_WORDING_SENTENCE,
                    f"{FIRST_WORDING_SENTENCE} Peak pricing applies Mon{_EN_DASH}Fri.",
                ),
            ),
            f"Peak pricing applies Mon{_EN_DASH}Fri.",
            id="mon-fri-abbreviation",
        ),
        pytest.param(
            LIVE_EN_FIXTURE,
            (
                (
                    LIVE_SCHEDULE_PARAGRAPH,
                    LIVE_SCHEDULE_PARAGRAPH + "<p>Public holidays are billed at peak rates.</p>",
                ),
            ),
            "Public holidays are billed at peak rates.",
            id="separate-paragraph",
        ),
    ],
)
def test_extra_peak_sentence_raises_naming_model_and_sentence(
    dashscope_cfg, monkeypatch, fixture, replacements, bad_sentence
):
    model_id = (
        "deepseek-v4.1-flash"
        if fixture == "model-pricing-intl.html"
        else "deepseek-v4.1-flash-1017"
    )
    serve_mutated_fixture(monkeypatch, fixture, replacements)
    with pytest.raises(FetchError) as exc:
        dashscope_scrape.scrape(dashscope_cfg, model_id)
    message = str(exc.value)
    assert model_id in message
    assert bad_sentence in message


def test_schedule_paragraph_accepts_only_the_printed_introduction(dashscope_cfg, monkeypatch):
    bad_sentence = f"Some models are billed differently: {THIRD_WORDING_SENTENCE}"
    serve_mutated_fixture(
        monkeypatch,
        LIVE_EN_FIXTURE,
        [
            (
                "Some models are billed by peak and off-peak pricing"
                " (see the peak and off-peak unit prices marked in the table below):",
                "Some models are billed differently:",
            )
        ],
    )
    with pytest.raises(FetchError) as exc:
        dashscope_scrape.scrape(dashscope_cfg, "deepseek-v4.1-flash-1017")
    message = str(exc.value)
    assert "deepseek-v4.1-flash-1017" in message
    assert bad_sentence in message


def test_schedule_paragraph_rejects_an_extra_sentence_whatever_its_words(
    dashscope_cfg, monkeypatch
):
    extra = "This applies from tomorrow."
    serve_mutated_fixture(
        monkeypatch,
        LIVE_EN_FIXTURE,
        [(LIVE_SCHEDULE_PARAGRAPH, schedule_with_extra(extra))],
    )
    with pytest.raises(FetchError) as exc:
        dashscope_scrape.scrape(dashscope_cfg, "deepseek-v4.1-flash-1017")
    message = str(exc.value)
    assert "deepseek-v4.1-flash-1017" in message
    assert extra in message


def test_weekend_sentence_must_be_in_the_monday_to_friday_paragraph(dashscope_cfg, monkeypatch):
    split = (
        LIVE_SCHEDULE_PARAGRAPH.removesuffix(" " + WEEKEND_SENTENCE + "</p>")
        + "</p>"
        + f"<p>{WEEKEND_SENTENCE}</p>"
    )
    serve_mutated_fixture(monkeypatch, LIVE_EN_FIXTURE, [(LIVE_SCHEDULE_PARAGRAPH, split)])
    with pytest.raises(FetchError) as exc:
        dashscope_scrape.scrape(dashscope_cfg, "deepseek-v4.1-flash-1017")
    message = str(exc.value)
    assert "deepseek-v4.1-flash-1017" in message
    assert WEEKEND_SENTENCE in message


@pytest.mark.parametrize(
    "replacement",
    [
        pytest.param(
            "DeepSeek-V4-Pro-0813 has been switched to peak and off-peak pricing"
            " since 14:30 on 2026-09-01.",
            id="second-form-other-model-date-time",
        ),
        pytest.param(
            "DeepSeek-V4-Pro-0813 switched to the peak/off-peak pricing model at 2026-09-01 14:30.",
            id="first-form-other-model-date-time",
        ),
    ],
)
def test_switch_notice_accepts_other_model_date_and_time(dashscope_cfg, monkeypatch, replacement):
    serve_mutated_fixture(monkeypatch, LIVE_EN_FIXTURE, [(LIVE_SWITCH_SENTENCE, replacement)])
    pricing = dashscope_scrape.scrape(dashscope_cfg, "deepseek-v4.1-flash-1017")
    assert pricing is not None
    assert pricing.peak_windows == ((100, 400), (600, 1000))
    assert pricing.peak_days == WEEKDAY_DAYS


@pytest.mark.parametrize(
    "replacement",
    [
        pytest.param(
            "DeepSeek-V4-Flash-0731 switched to peak pricing at 2026-08-17 00:00.",
            id="missing-off-peak-half",
        ),
        pytest.param(
            "DeepSeek-V4-Flash-0731 is billed at peak rates on weekends.",
            id="extra-rule",
        ),
    ],
)
def test_switch_notice_in_another_wording_names_the_sentence(
    dashscope_cfg, monkeypatch, replacement
):
    serve_mutated_fixture(monkeypatch, LIVE_EN_FIXTURE, [(LIVE_SWITCH_SENTENCE, replacement)])
    with pytest.raises(FetchError) as exc:
        dashscope_scrape.scrape(dashscope_cfg, "deepseek-v4.1-flash-1017")
    message = str(exc.value)
    assert "deepseek-v4.1-flash-1017" in message
    assert replacement in message


def test_weekend_sentence_is_accepted_only_beside_the_weekday_form(dashscope_cfg, monkeypatch):
    serve_pages(monkeypatch, en=LIVE_EN_FIXTURE)
    pricing = dashscope_scrape.scrape(dashscope_cfg, "deepseek-v4.1-flash-1017")
    assert pricing is not None
    assert pricing.peak_days == WEEKDAY_DAYS
    row = store.build_row(
        "dashscope", "deepseek-v4.1-flash-1017", pricing, "2026-12-22", EN_URL, VERSION
    )
    assert [override["when"]["days"] for override in row["overrides"]] == [
        list(WEEKDAY_DAYS),
        list(WEEKDAY_DAYS),
    ]
    for wording in (
        f"{FIRST_WORDING_SENTENCE} {WEEKEND_SENTENCE}",
        f"{SECOND_WORDING_SENTENCE} {WEEKEND_SENTENCE}",
    ):
        serve_mutated_fixture(
            monkeypatch, "model-pricing-intl.html", [(FIRST_WORDING_SENTENCE, wording)]
        )
        with pytest.raises(FetchError) as exc:
            dashscope_scrape.scrape(dashscope_cfg, "deepseek-v4.1-flash")
        assert "deepseek-v4.1-flash" in str(exc.value)
        assert WEEKEND_SENTENCE in str(exc.value)


@pytest.mark.parametrize(
    "windows",
    [
        pytest.param(f"7:00{_EN_DASH}10:00 and 14:00{_EN_DASH}18:00", id="crosses-utc-midnight"),
        pytest.param(f"2:00{_EN_DASH}4:00 and 14:00{_EN_DASH}18:00", id="moves-to-previous-day"),
    ],
)
def test_weekday_note_whose_utc_window_crosses_midnight_raises(dashscope_cfg, monkeypatch, windows):
    sentence = third_sentence(windows)
    serve_mutated_fixture(monkeypatch, LIVE_EN_FIXTURE, [(THIRD_WORDING_SENTENCE, sentence)])
    with pytest.raises(FetchError) as exc:
        dashscope_scrape.scrape(dashscope_cfg, "deepseek-v4.1-flash-1017")
    message = str(exc.value)
    assert "deepseek-v4.1-flash-1017" in message
    assert sentence in message
    assert "midnight" in message


def test_live_fixture_only_the_five_peak_ids_carry_weekday_overrides(dashscope_cfg, monkeypatch):
    serve_pages(monkeypatch, en=LIVE_EN_FIXTURE)
    soup = BeautifulSoup((FIXTURES / LIVE_EN_FIXTURE).read_text(), "html.parser")
    for row in dashscope_detect.international_rows(soup, EN_URL):
        pricing = dashscope_scrape.scrape(dashscope_cfg, row.model_id)
        if pricing is None:
            continue
        if row.model_id in THIRD_WORDING_MODELS:
            assert pricing.peak_windows == ((100, 400), (600, 1000))
            assert pricing.peak_days == WEEKDAY_DAYS
        else:
            assert pricing.peak_windows == ()
            assert pricing.peak_days == ()


def test_module_docstring_names_the_schedule_source_and_wordings():
    doc = dashscope_scrape.__doc__ or ""
    assert "DeepSeek section" in doc
    assert "Monday to Friday" in doc
    assert "public holidays" in doc
    assert "weekday price" in doc
    assert "the first two wordings state both halves" not in doc
    assert "the first wording states both halves or the off-peak half alone" in doc
    assert "switch notices" in doc
    assert "in which no sentence mentions `peak`" in " ".join(doc.split())


# every International row's input and output cell of the fixtures, as the
# parser at 705c7cd1 priced them (measured 2026-11-18): a grammar change keeps
# every value here. the peak cells keep the per-cell first amount; scrape
# reads them as an off-peak/peak pair (the schedule section above)
FROZEN_CELLS = {
    "model-pricing-intl.html": [
        ("qwen4-max", 1.5, 4.5),
        ("qwen3.8-max", 2.0, 6.0),
        ("qwen3.8-max-0902", 2.0, 6.0),
        ("qwen3.7-max", 2.5, 7.5),
        ("qwen3.7-max-2026-06-08", 2.5, 7.5),
        ("qwen3.7-max-2026-05-20", 2.5, 7.5),
        ("qwen3.7-max-preview", 2.5, 7.5),
        ("qwen3.7-max-2026-05-17", 2.5, 7.5),
        ("qwen-max", 1.6, 6.4),
        ("qwen3.7-plus", 0.32, 1.28),
        ("qwen3.7-plus-2026-05-26", 0.4, 1.6),
        ("qwen3.6-plus", 0.5, 3.0),
        ("qwen3.6-plus-2026-04-02", 0.5, 3.0),
        ("qwen3.5-plus", 0.4, 2.4),
        ("qwen3.5-plus-2026-04-20", 0.4, 2.4),
        ("qwen3.5-plus-2026-02-15", 0.4, 2.4),
        ("qwen-plus", 0.4, 1.2),
        ("qwen-plus-latest", 0.4, 1.2),
        ("qwen-plus-2025-12-01", 0.4, 1.2),
        ("qwen-plus-2025-07-14", 0.4, 1.2),
        ("qwen-plus-2025-04-28", 0.4, 1.2),
        ("qwen-plus-2025-01-25", 0.4, 1.2),
        ("qwen3.8-flash", 0.15, 0.47),
        ("qwen3.7-flash", 0.03, 0.13),
        ("qwen3.7-flash-2026-07-15", 0.03, 0.13),
        ("qwen3.6-flash", 0.25, 1.5),
        ("qwen3.6-flash-2026-04-16", 0.25, 1.5),
        ("qwen3.5-flash", 0.1, 0.4),
        ("qwen3.5-flash-2026-02-23", 0.1, 0.4),
        ("qwen-flash", 0.05, 0.4),
        ("qwen-flash-2025-07-28", 0.05, 0.4),
        ("qwen3-coder-flash", 0.3, 1.5),
        ("qwen3-coder-flash-2025-07-28", 0.3, 1.5),
        ("qwen-mt-plus", 2.46, 7.37),
        ("qwen-mt-flash", 0.16, 0.49),
        ("qwen-mt-lite", 0.12, 0.36),
        ("qwen3.6-35b-a3b", 0.375, 2.25),
        ("qwen3.6-27b", 0.6, 3.6),
        ("qwen3.5-397b-a17b", 0.6, 3.6),
        ("qwen3.5-122b-a10b", 0.4, 3.2),
        ("qwen3.5-27b", 0.3, 2.4),
        ("qwen3.5-35b-a3b", 0.25, 2.0),
        ("deepseek-v4.1-flash-1017", 0.3, 1.2),
        ("deepseek-v4.1-flash", 0.3, 1.2),
        ("deepseek-v4-pro", 2.4, 4.8),
        ("deepseek-v4-pro-0813", 1.32, 3.96),
        ("deepseek-v4-flash-0731", 0.44, 1.32),
        ("kimi-k3", 3.0, 15.0),
        ("kimi-k3.1-pro", 2.0, 10.0),
        ("kimi-k3", 3.0, 15.0),
        ("kimi-k2.7-code", 0.95, 4.0),
        ("glm-5.3", 1.4, 4.4),
        ("glm-5.2", 1.4, 4.4),
        ("glm-5.2-fast-preview", 2.8, 8.8),
        ("glm-5.3-prime", 2.8, 8.8),
        ("glm-5.1", 1.4, 4.4),
        ("qwen-image-3.0-pro", 0.003, 0.04),
        ("qwen-image-3.0", 0.003, 0.03),
        ("qwen-plus-character", 0.5, 1.4),
        ("qwen-flash-character", 0.05, 0.4),
        ("qwen-plus-character-ja", 0.5, 1.4),
    ],
    OLD_EN_FIXTURE: [
        ("qwen3.7-plus", 0.32, 1.28),
        ("qwen3.7-plus-2026-05-26", 0.4, 1.6),
        ("qwen3.6-plus", 0.5, 3.0),
        ("qwen3.6-plus-2026-04-02", 0.5, 3.0),
        ("qwen3.5-plus", 0.4, 2.4),
        ("qwen3.5-plus-2026-04-20", 0.4, 2.4),
        ("qwen3.5-plus-2026-02-15", 0.4, 2.4),
        ("qwen-plus", 0.4, 1.2),
        ("qwen-plus-latest", 0.4, 1.2),
        ("qwen-plus-2025-12-01", 0.4, 1.2),
        ("qwen-plus-2025-09-11", 0.4, 1.2),
        ("qwen-plus-2025-07-28", 0.4, 1.2),
        ("qwen-plus-2025-07-14", 0.4, 1.2),
        ("qwen-plus-2025-04-28", 0.4, 1.2),
        ("qwen-plus-2025-01-25", 0.4, 1.2),
        ("glm-5.2", 1.4, 4.4),
        ("glm-5.2-fast-preview", 2.8, 8.8),
        ("glm-5.1", 1.4, 4.4),
    ],
}


def test_every_fixture_price_cell_keeps_its_rate():
    walked = {
        name: [
            (
                row.model_id,
                dashscope_detect._rate_in_force(row.input_cell, row.model_id, EN_URL),
                dashscope_detect._rate_in_force(row.output_cell, row.model_id, EN_URL),
            )
            for row in dashscope_detect.international_rows(
                BeautifulSoup((FIXTURES / name).read_text(), "html.parser"), EN_URL
            )
        ]
        for name in FROZEN_CELLS
    }
    assert walked == FROZEN_CELLS
    # the CN page carries no English pricing table, so it adds no price cell
    with pytest.raises(FetchError, match="no pricing tables"):
        list(
            dashscope_detect.international_rows(
                BeautifulSoup((FIXTURES / "textgen-cn.html").read_text(), "html.parser"), CN_URL
            )
        )


# every id `detect_priced` lists on the 2026-11-18 capture, with its built
# row's rates and peak overrides as the scraper at 949e1723 priced them
# (measured 2026-11-26): a grammar change keeps every row here
FROZEN_SCRAPE = {
    "qwen4-max": ({"input": 1.5, "output": 4.5}, []),
    "qwen3.8-max": ({"input": 2.0, "output": 6.0}, []),
    "qwen3.8-max-0902": ({"input": 2.0, "output": 6.0}, []),
    "qwen3.7-max": ({"input": 2.5, "output": 7.5}, []),
    "qwen3.7-max-2026-06-08": ({"input": 2.5, "output": 7.5}, []),
    "qwen3.7-max-2026-05-20": ({"input": 2.5, "output": 7.5}, []),
    "qwen3.7-max-preview": ({"input": 2.5, "output": 7.5}, []),
    "qwen3.7-max-2026-05-17": ({"input": 2.5, "output": 7.5}, []),
    "qwen-max": ({"input": 1.6, "output": 6.4}, []),
    "qwen3.7-plus": ({"input": 0.32, "output": 1.28}, []),
    "qwen3.7-plus-2026-05-26": ({"input": 0.4, "output": 1.6}, []),
    "qwen3.6-plus": ({"input": 0.5, "output": 3.0}, []),
    "qwen3.6-plus-2026-04-02": ({"input": 0.5, "output": 3.0}, []),
    "qwen3.5-plus": ({"input": 0.4, "output": 2.4}, []),
    "qwen3.5-plus-2026-04-20": ({"input": 0.4, "output": 2.4}, []),
    "qwen3.5-plus-2026-02-15": ({"input": 0.4, "output": 2.4}, []),
    "qwen-plus": ({"input": 0.4, "output": 1.2}, []),
    "qwen-plus-latest": ({"input": 0.4, "output": 1.2}, []),
    "qwen-plus-2025-12-01": ({"input": 0.4, "output": 1.2}, []),
    "qwen-plus-2025-07-14": ({"input": 0.4, "output": 1.2}, []),
    "qwen-plus-2025-04-28": ({"input": 0.4, "output": 1.2}, []),
    "qwen-plus-2025-01-25": ({"input": 0.4, "output": 1.2}, []),
    "qwen3.8-flash": ({"input": 0.15, "output": 0.47}, []),
    "qwen3.7-flash": ({"input": 0.03, "output": 0.13}, []),
    "qwen3.7-flash-2026-07-15": ({"input": 0.03, "output": 0.13}, []),
    "qwen3.6-flash": ({"input": 0.25, "output": 1.5}, []),
    "qwen3.6-flash-2026-04-16": ({"input": 0.25, "output": 1.5}, []),
    "qwen3.5-flash": ({"input": 0.1, "output": 0.4}, []),
    "qwen3.5-flash-2026-02-23": ({"input": 0.1, "output": 0.4}, []),
    "qwen-flash": ({"input": 0.05, "output": 0.4}, []),
    "qwen-flash-2025-07-28": ({"input": 0.05, "output": 0.4}, []),
    "qwen3-coder-flash": ({"input": 0.3, "output": 1.5}, []),
    "qwen3-coder-flash-2025-07-28": ({"input": 0.3, "output": 1.5}, []),
    "qwen-mt-plus": ({"input": 2.46, "output": 7.37}, []),
    "qwen-mt-flash": ({"input": 0.16, "output": 0.49}, []),
    "qwen-mt-lite": ({"input": 0.12, "output": 0.36}, []),
    "qwen3.6-35b-a3b": ({"input": 0.375, "output": 2.25}, []),
    "qwen3.6-27b": ({"input": 0.6, "output": 3.6}, []),
    "qwen3.5-397b-a17b": ({"input": 0.6, "output": 3.6}, []),
    "qwen3.5-122b-a10b": ({"input": 0.4, "output": 3.2}, []),
    "qwen3.5-27b": ({"input": 0.3, "output": 2.4}, []),
    "qwen3.5-35b-a3b": ({"input": 0.25, "output": 2.0}, []),
    "deepseek-v4.1-flash-1017": (
        {"input": 0.15, "output": 0.6},
        [
            {
                "rates": {"input": 0.3, "output": 1.2},
                "when": {"window": [0, 1400], "timezone": "UTC"},
            }
        ],
    ),
    "deepseek-v4.1-flash": (
        {"input": 0.15, "output": 0.6},
        [
            {
                "rates": {"input": 0.3, "output": 1.2},
                "when": {"window": [0, 1400], "timezone": "UTC"},
            }
        ],
    ),
    "deepseek-v4-pro-0813": (
        {"input": 0.66, "output": 1.98},
        [
            {
                "rates": {"input": 1.32, "output": 3.96},
                "when": {"window": [0, 1400], "timezone": "UTC"},
            }
        ],
    ),
    "deepseek-v4-flash-0731": (
        {"input": 0.22, "output": 0.66},
        [
            {
                "rates": {"input": 0.44, "output": 1.32},
                "when": {"window": [0, 1400], "timezone": "UTC"},
            }
        ],
    ),
    "kimi-k3": ({"input": 3.0, "output": 15.0}, []),
    "kimi-k3.1-pro": ({"input": 2.0, "output": 10.0}, []),
    "glm-5.3": ({"input": 1.4, "output": 4.4}, []),
    "glm-5.2-fast-preview": ({"input": 2.8, "output": 8.8}, []),
    "glm-5.3-prime": ({"input": 2.8, "output": 8.8}, []),
    "qwen-image-3.0-pro": ({"input": 0.003, "output": 0.04}, []),
    "qwen-image-3.0": ({"input": 0.003, "output": 0.03}, []),
    "qwen-plus-character": ({"input": 0.5, "output": 1.4}, []),
    "qwen-flash-character": ({"input": 0.05, "output": 0.4}, []),
    "qwen-plus-character-ja": ({"input": 0.5, "output": 1.4}, []),
}


def test_every_listed_id_keeps_its_scraped_row(dashscope_cfg, monkeypatch):
    serve_pages(monkeypatch)
    rows = {}
    for model_id in dashscope_detect.detect_priced(dashscope_cfg):
        pricing = dashscope_scrape.scrape(dashscope_cfg, model_id)
        if pricing is None:
            rows[model_id] = None
            continue
        row = store.build_row("dashscope", model_id, pricing, "2026-11-18", EN_URL, VERSION)
        rows[model_id] = (row["rates"], row.get("overrides", []))
    assert rows == FROZEN_SCRAPE


# every id of the 2026-12-22 live capture with an International-scope row,
# at its outcome at 04098aa7 except qwen3.7-plus, which now reads its
# `20% discount` cells, and the five DeepSeek peak ids, which read the
# Monday to Friday schedule note in their own section; rows built with the
# row version and the capture date
LIVE_ROWS = {
    "qwen4-max": ({"input": 1.5, "output": 4.5}, []),
    "qwen3.8-max": ({"input": 2.0, "output": 6.0}, []),
    "qwen3.8-max-0902": ({"input": 2.0, "output": 6.0}, []),
    "qwen3.7-max": ({"input": 2.5, "output": 7.5}, []),
    "qwen3.7-max-2026-06-08": ({"input": 2.5, "output": 7.5}, []),
    "qwen3.7-max-2026-05-20": ({"input": 2.5, "output": 7.5}, []),
    "qwen3.7-max-preview": ({"input": 2.5, "output": 7.5}, []),
    "qwen3.7-max-2026-05-17": ({"input": 2.5, "output": 7.5}, []),
    "qwen-max": ({"input": 1.6, "output": 6.4}, []),
    "qwen3.7-plus": ({"input": 0.32, "output": 1.28}, []),
    "qwen3.7-plus-2026-05-26": ({"input": 0.4, "output": 1.6}, []),
    "qwen3.6-plus": ({"input": 0.5, "output": 3.0}, []),
    "qwen3.6-plus-2026-04-02": ({"input": 0.5, "output": 3.0}, []),
    "qwen3.5-plus": ({"input": 0.4, "output": 2.4}, []),
    "qwen3.5-plus-2026-04-20": ({"input": 0.4, "output": 2.4}, []),
    "qwen3.5-plus-2026-02-15": ({"input": 0.4, "output": 2.4}, []),
    "qwen-plus": ({"input": 0.4, "output": 1.2}, []),
    "qwen-plus-latest": ({"input": 0.4, "output": 1.2}, []),
    "qwen-plus-2025-12-01": ({"input": 0.4, "output": 1.2}, []),
    "qwen-plus-2025-07-14": ({"input": 0.4, "output": 1.2}, []),
    "qwen-plus-2025-04-28": ({"input": 0.4, "output": 1.2}, []),
    "qwen-plus-2025-01-25": ({"input": 0.4, "output": 1.2}, []),
    "qwen3.8-flash": ({"input": 0.15, "output": 0.47}, []),
    "qwen3.7-flash": ({"input": 0.03, "output": 0.13}, []),
    "qwen3.7-flash-2026-07-15": ({"input": 0.03, "output": 0.13}, []),
    "qwen3.6-flash": ({"input": 0.25, "output": 1.5}, []),
    "qwen3.6-flash-2026-04-16": ({"input": 0.25, "output": 1.5}, []),
    "qwen3.5-flash": ({"input": 0.1, "output": 0.4}, []),
    "qwen3.5-flash-2026-02-23": ({"input": 0.1, "output": 0.4}, []),
    "qwen-flash": ({"input": 0.05, "output": 0.4}, []),
    "qwen-flash-2025-07-28": ({"input": 0.05, "output": 0.4}, []),
    "qwen3.8-omni-flash": ({"input": 0.15, "output": 0.47}, []),
    "qwen3.5-omni-plus": ({"input": 1.4, "output": 8.3}, []),
    "qwen3.5-omni-plus-2026-03-15": ({"input": 1.4, "output": 8.3}, []),
    "qwen3.5-omni-flash": ({"input": 0.4, "output": 2.2}, []),
    "qwen3.5-omni-flash-2026-03-15": ({"input": 0.4, "output": 2.2}, []),
    "qwen3-omni-flash": ({"input": 0.43, "output": 1.66}, []),
    "qwen3.5-omni-plus-realtime": ({"input": 2.1, "output": 12.4}, []),
    "qwen3.5-omni-plus-realtime-2026-03-15": ({"input": 2.1, "output": 12.4}, []),
    "qwen3.5-omni-flash-realtime": ({"input": 0.55, "output": 3.3}, []),
    "qwen3.5-omni-flash-realtime-2026-03-15": ({"input": 0.55, "output": 3.3}, []),
    "qwen3-omni-flash-realtime-2025-09-15": ({"input": 0.52, "output": 1.99}, []),
    "qwen3-vl-plus": ({"input": 0.2, "output": 1.6}, []),
    "qwen-vl-ocr": ({"input": 0.07, "output": 0.16}, []),
    "qwen-vl-ocr-2025-11-20": ({"input": 0.07, "output": 0.16}, []),
    "qwen3-coder-flash": ({"input": 0.3, "output": 1.5}, []),
    "qwen3-coder-flash-2025-07-28": ({"input": 0.3, "output": 1.5}, []),
    "qwen-mt-plus": ({"input": 2.46, "output": 7.37}, []),
    "qwen-mt-flash": ({"input": 0.16, "output": 0.49}, []),
    "qwen-mt-lite": ({"input": 0.12, "output": 0.36}, []),
    "qwen4-35b-a3b": ({"input": 0.06, "output": 0.36}, []),
    "qwen3.8-2.4t-a95b": ({"input": 2.0, "output": 6.0}, []),
    "qwen3.8-27b": ({"input": 0.5, "output": 3.0}, []),
    "qwen3.6-35b-a3b": ({"input": 0.375, "output": 2.25}, []),
    "qwen3.6-27b": ({"input": 0.6, "output": 3.6}, []),
    "qwen3.5-397b-a17b": ({"input": 0.6, "output": 3.6}, []),
    "qwen3.5-122b-a10b": ({"input": 0.4, "output": 3.2}, []),
    "qwen3.5-27b": ({"input": 0.3, "output": 2.4}, []),
    "qwen3.5-35b-a3b": ({"input": 0.25, "output": 2.0}, []),
    "deepseek-v4.1-flash-1017": (
        {"input": 0.15, "output": 0.6},
        [
            {
                "rates": {"input": 0.3, "output": 1.2},
                "when": {
                    "window": [100, 400],
                    "days": list(WEEKDAY_DAYS),
                    "timezone": "UTC",
                },
            },
            {
                "rates": {"input": 0.3, "output": 1.2},
                "when": {
                    "window": [600, 1000],
                    "days": list(WEEKDAY_DAYS),
                    "timezone": "UTC",
                },
            },
        ],
    ),
    "deepseek-v4.1-flash-1214": (
        {"input": 0.15, "output": 0.6},
        [
            {
                "rates": {"input": 0.3, "output": 1.2},
                "when": {
                    "window": [100, 400],
                    "days": list(WEEKDAY_DAYS),
                    "timezone": "UTC",
                },
            },
            {
                "rates": {"input": 0.3, "output": 1.2},
                "when": {
                    "window": [600, 1000],
                    "days": list(WEEKDAY_DAYS),
                    "timezone": "UTC",
                },
            },
        ],
    ),
    "deepseek-v4.1-flash": (
        {"input": 0.15, "output": 0.6},
        [
            {
                "rates": {"input": 0.3, "output": 1.2},
                "when": {
                    "window": [100, 400],
                    "days": list(WEEKDAY_DAYS),
                    "timezone": "UTC",
                },
            },
            {
                "rates": {"input": 0.3, "output": 1.2},
                "when": {
                    "window": [600, 1000],
                    "days": list(WEEKDAY_DAYS),
                    "timezone": "UTC",
                },
            },
        ],
    ),
    "deepseek-v4-pro": ({"input": 2.4, "output": 4.8}, []),
    "deepseek-v4-pro-0813": (
        {"input": 0.66, "output": 1.98},
        [
            {
                "rates": {"input": 1.32, "output": 3.96},
                "when": {
                    "window": [100, 400],
                    "days": list(WEEKDAY_DAYS),
                    "timezone": "UTC",
                },
            },
            {
                "rates": {"input": 1.32, "output": 3.96},
                "when": {
                    "window": [600, 1000],
                    "days": list(WEEKDAY_DAYS),
                    "timezone": "UTC",
                },
            },
        ],
    ),
    "deepseek-v4-flash-0731": (
        {"input": 0.22, "output": 0.66},
        [
            {
                "rates": {"input": 0.44, "output": 1.32},
                "when": {
                    "window": [100, 400],
                    "days": list(WEEKDAY_DAYS),
                    "timezone": "UTC",
                },
            },
            {
                "rates": {"input": 0.44, "output": 1.32},
                "when": {
                    "window": [600, 1000],
                    "days": list(WEEKDAY_DAYS),
                    "timezone": "UTC",
                },
            },
        ],
    ),
    "kimi-k3.1-pro": ({"input": 2.0, "output": 10.0}, []),
    "kimi-k3.1-pro-prime": ({"input": 4.0, "output": 20.0}, []),
    "kimi-k3": ({"input": 3.0, "output": 15.0}, []),
    "kimi-k2.7-code": ({"input": 0.95, "output": 4.0}, []),
    "glm-5.4": ({"input": 1.4, "output": 4.4}, []),
    "glm-5.3": ({"input": 1.4, "output": 4.4}, []),
    "glm-5.2": ({"input": 1.4, "output": 4.4}, []),
    "glm-5.2-fast-preview": ({"input": 2.8, "output": 8.8}, []),
    "glm-5.3-prime": ({"input": 2.8, "output": 8.8}, []),
    "glm-5.1": ({"input": 1.4, "output": 4.4}, []),
    "ZHIPU/GLM-5.3": ({"input": 1.4, "output": 4.4}, []),
    "ZHIPU/GLM-5.2": ({"input": 1.4, "output": 4.4}, []),
    "mindlab/macaron-v1-tall": ({"input": 0.45, "output": 2.6}, []),
    "mindlab/macaron-v1.1-venti": ({"input": 1.19, "output": 3.74}, []),
    "mindlab/macaron-v1.1-coding-venti": ({"input": 1.19, "output": 3.74}, []),
    "mindlab/macaron-v1.1-venti-pro": ({"input": 2.0, "output": 10.0}, []),
    "qwen-image-3.0-pro": ({"input": 0.003, "output": 0.04}, []),
    "qwen-image-3.0": ({"input": 0.003, "output": 0.03}, []),
    "happywan-prime": ({"input": 0.0408, "output": 0.068}, []),
    "happywan": ({"input": 0.05, "output": 0.05}, []),
    "qwen-audio-3.1-asr-flash": ({"input": 0.15, "output": 0.47}, []),
    "qwen-audio-3.0-asr-flash": None,
    "qwen-audio-3.1-asr-flash-streaming": ({"input": 0.93, "output": 0.7}, []),
    "qwen-audio-3.0-asr-flash-streaming": None,
    "qwen-audio-3.1-asr-flash-filetrans": ({"input": 0.15, "output": 0.47}, []),
    "qwen-audio-3.0-asr-flash-filetrans": None,
    "qwen-audio-3.1-asr-flash-message": None,
    "qwen-audio-3.1-realtime-plus": ({"input": 0.8, "output": 6.4}, []),
    "qwen-audio-3.1-realtime-flash": ({"input": 0.23, "output": 0.7}, []),
    "qwen-audio-3.0-realtime-plus": ({"input": 0.8, "output": 6.4}, []),
    "qwen-audio-3.0-realtime-flash": ({"input": 0.23, "output": 0.7}, []),
    "qwen3.8-livetranslate-flash-realtime": ({"input": 7.5, "output": 20.0}, []),
    "qwen3.5-livetranslate-flash-realtime": ({"input": 7.5, "output": 20.0}, []),
    "qwen3.5-livetranslate-flash-realtime-2026-05-19": ({"input": 7.5, "output": 20.0}, []),
    "qwen3-livetranslate-flash": ({"input": 1.577, "output": 1.577}, []),
    "qwen3-livetranslate-flash-2025-12-01": ({"input": 1.577, "output": 1.577}, []),
    "qwen-plus-character": ({"input": 0.5, "output": 1.4}, []),
    "qwen-flash-character": ({"input": 0.05, "output": 0.4}, []),
    "qwen-plus-character-ja": ({"input": 0.5, "output": 1.4}, []),
}


def test_live_capture_rows_keep_their_base_outcome_except_promo_and_peak_schedule(
    dashscope_cfg, monkeypatch
):
    serve_pages(monkeypatch, en=LIVE_EN_FIXTURE)
    soup = BeautifulSoup((FIXTURES / LIVE_EN_FIXTURE).read_text(), "html.parser")
    rows = {}
    for model_id in dict.fromkeys(
        row.model_id for row in dashscope_detect.international_rows(soup, EN_URL)
    ):
        pricing = dashscope_scrape.scrape(dashscope_cfg, model_id)
        if pricing is None:
            rows[model_id] = None
            continue
        row = store.build_row("dashscope", model_id, pricing, "2026-12-22", EN_URL, VERSION)
        rows[model_id] = (row["rates"], row.get("overrides", []))
    assert rows == LIVE_ROWS


def test_fixtures_keep_their_priced_ids_and_scraped_rows(dashscope_cfg, monkeypatch):
    old_rows = {
        model_id: ({"input": rate[0], "output": rate[1]}, [])
        for model_id in OLD_EN_PRICED_IDS
        for rate in (OLD_EN_RATES[model_id],)
    }
    cases = [
        ("model-pricing-intl.html", EN_PRICED_IDS, FROZEN_SCRAPE, "2026-11-18"),
        (OLD_EN_FIXTURE, OLD_EN_PRICED_IDS, old_rows, "2026-08-19"),
        (LIVE_EN_FIXTURE, LIVE_EN_PRICED_IDS, LIVE_ROWS, "2026-12-22"),
    ]
    for fixture, expected_ids, expected_rows, date in cases:
        serve_pages(monkeypatch, en=fixture)
        assert dashscope_detect.detect_priced(dashscope_cfg) == expected_ids
        for model_id in expected_ids:
            pricing = dashscope_scrape.scrape(dashscope_cfg, model_id)
            assert pricing is not None
            row = store.build_row("dashscope", model_id, pricing, date, EN_URL, VERSION)
            assert (row["rates"], row.get("overrides", [])) == expected_rows[model_id]


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        # cells the reader prices; no cell holds a discount marker beside a
        # `cach` word, so the promo forms, the plain forms (the `cached`
        # spelling without a marker included) and the audio rows' suffix all
        # keep a rate; an `NN% discount` cell reads only the page shape
        ("Original$0.4 (20% off for a limited time)", 0.32),
        ("List price $1.65 Limited-time 15% off", 1.4025),
        ("Original $0.4 (limited-time 20% discount)", 0.32),
        ("List price $1.6 Limited-time 20% discount", 1.28),
        ("Original$0.4 (20%discount)", 0.32),
        ("Original $0.4 (20% discount)", 0.32),
        ("Original $0.4 (20% discount for a limited time)", 0.32),
        ("Original$0.4 (100% discount for a limited time)", 0.0),
        ("Original $0.4 (20% offer)", 0.32),
        ("Original$0.4 (20%off)", 0.32),
        ("Original$0.4 $0.3 (20% off for a limited time)", 0.3),
        ("$0.3 Original$0.4 (20% off for a limited time)", 0.3),
        ("Original $1,234.5 $1,000.5 (20% off for a limited time)", 1000.5),
        ("List price $1,234.5 Limited-time 20% off", 987.6),
        ("original$0.4 $0.3 (20% off for a limited time)", 0.3),
        ("Original$0.4 (100% off for a limited time)", 0.0),
        ("$0.4", 0.4),
        ("$0.4 cached $0.04", 0.4),
        # a word holding no `cach` stem beside the list amount keeps the
        # charged rate, so a stem shortened to a prefix fails loudly
        ("Original$0.4 $0.3 cash (20% off for a limited time)", 0.3),
        ("Original$0.4 $0.3 cacao (20% off for a limited time)", 0.3),
        # the live audio rows' currency suffix form
        ("0.15 USD/million tokens", 0.15),
        # both currency forms in one plain cell: the first amount still wins
        ("$0.4 0.3 USD/million tokens", 0.4),
        ("$0.15 0.15 USD/million tokens", 0.15),
    ],
)
def test_scrape_rate_in_force_per_cell_form(dashscope_cfg, monkeypatch, cell, expected):
    rows = (
        f"<tr><td>qwen-x</td><td>International</td><td>0&lt;Token≤1M</td>"
        f"<td>{cell}</td><td>$1</td><td>None</td></tr>"
    )
    serve_html(monkeypatch, pricing_table(rows))
    assert rates(dashscope_cfg, "qwen-x") == (expected, 1.0)


@pytest.mark.parametrize(
    "cell",
    [
        # a peak word in the promo prose names a peak rate, not a single rate
        # in force
        "Original$0.4 (20% off for off-peak usage)",
        "Original$0.4 (20% off during peak hours)",
        # two discounts: a peak and an off-peak rate, no single rate in force
        "Original$0.276 (limited-time 60% off for off-peak usage) 20% off during peak hours",
        # two different `discount` markers, and both words with two percents,
        # name no single rate
        "Original$0.4 (20% discount and 30% discount)",
        "Original$0.4 (20% off, a 30% discount)",
        "Original$0.4 (20% discount, a 30% off)",
        # the `NN% discount` marker reads only the one-label, one-amount,
        # one-percent page shape: a second amount, a qualifying word, an `off`
        # marker beside it or a second discount raises
        "Original$0.4 $0.3 (20% discount for a limited time)",
        "Original$0.4 (20% off, a 20% discount)",
        "Original$0.4 $0.3 (20% off, a 20% discount)",
        "Original $0.4 (20% discount on orders above $100)",
        "Original $0.4 (limited-time 20% discount, max $50 credit)",
        "Original $0.4 (limited-time 20% discount) Batch $0.2",
        "Text Input: Original $0.4 Image Input: $0.8 (20% discount)",
        "Original $0.4 (up to 20% discount)",
        "Original $0.4 (up to 20% DISCOUNT)",
        "Original $0.4 $0.3 (20% Discount)",
        # a case-insensitive match also takes these letters for `i`
        "Original $0.4 $0.3 (20% d\N{LATIN SMALL LETTER DOTLESS I}scount)",
        "Original $0.4 (up to 20% d\N{LATIN SMALL LETTER DOTLESS I}scount)",
        "Original $0.4 (20% D\N{LATIN CAPITAL LETTER I WITH DOT ABOVE}SCOUNT)",
        "Original $0.4 (l\N{LATIN SMALL LETTER DOTLESS I}mited-time 20% discount)",
        # a comma in the percent is a decimal mark or a thousands group
        "Original $0.4 (2,5% discount)",
        "Original $0.4 (\N{FULLWIDTH DIGIT TWO}\N{FULLWIDTH DIGIT ZERO}% discount)",
        "Original $0.4 (10-20% discount)",
        "Original $0.4 (20% discount for new users)",
        "Original $0.4 (20% discount from January 5)",
        # a discount marker beside one unlabelled amount: list or charged is unknown
        "$0.4 (20% off for a limited time)",
        "$0.4 (20% discount for a limited time)",
        # three amounts beside a discount marker
        "Original$0.4 $0.35 $0.32 (20% off for a limited time)",
        "Original$0.4 (120% off for a limited time)",
        "Original$0.4 (120% discount for a limited time)",
        # a list label says the amount is not what the page charges, and no
        # marker gives the discount: the cell names no charged rate
        "Original$0.4 (limited time)",
        "List price $0.4",
        # two amounts both labelled as the list: no single charged rate
        "Original$0.4 Original$0.3 (20% off for a limited time)",
        "Original$0.4 Original$0.4 (20% off for a limited time)",
        "Original$0.4 (20% off) Original$0.4",
        # the label names no amount, so which amount is the list is unknown
        "Original price $0.4 $0.3 (20% off for a limited time)",
        # a marked cell carrying a second amount on another priced axis
        "Original$2 (20% off for a limited time) Cache hit input: $0.2",
        "$2 Cache hit input: $0.2 (20% off for a limited time)",
        "Peak $0.3 Off-peak $0.15 (limited-time 50% off)",
        # a marked cell whose second amount is unlabelled: list or charged is
        # unknown
        "$0.3 $0.4 (20% off for a limited time)",
        # the percent runs to the whole token; past 100 there is no rate
        "Original$0.4 (1000% off for a limited time)",
        "Original$0.4 (1,000% off for a limited time)",
        # a percent token split by whitespace is never its trailing fragment
        "Original$0.4 (1 000% off for a limited time)",
        "Original$0.4 (10 00% off for a limited time)",
        "Original$0.4 (1, 000% off for a limited time)",
        "Original$0.4 (1. 000% off for a limited time)",
        "Original$0.4 (1 000% discount for a limited time)",
        "Original$0.4 (1, 000% discount for a limited time)",
        "Original$0.4 ($1 000% discount for a limited time)",
        "Original$0.4 20% discount",
        "Original$0.420% discount for a limited time",
        # a split percent behind a dollar-led fragment
        "Original$0.4 ($1 000% off for a limited time)",
        "Original$0.4 $12 000% off",
        # a percent token that does not start behind the amount: a `$` amount,
        # a separator or a space right before it
        "Original$0.4 20% off for a limited time",
        "Original$0.4 20% off",
        "Original $1,234.5 20% off",
        # a run of whitespace before the percent counts as one space
        "Original$0.4  20% off for a limited time",
        "Original$0.4 (1  000% off for a limited time)",
        "Original$0.4 (1 ,000% off for a limited time)",
        "Original$0.4 ($1.5 000% off for a limited time)",
        # the `discount` word is a marker too: one unlabelled amount names no
        # charged rate
        "$0.4 (50% discount)",
        # a percent followed by another word is no marker, labelled or not
        "Original$0.4 (20% rebate for a limited time)",
        "$0.4 (20% rebate for a limited time)",
        "Original$0.4 (20% discounted tokens)",
        "$0.4 (20% discounted tokens)",
        "Original$0.4 (20% discounts)",
        "$0.4 (20% discounts)",
        # a percent token glued to the end of the amount reads the amount as
        # the percent
        "Original$0.420% off for a limited time",
        # a suffix-form amount beside a dollar amount is read too: the first and
        # third hit the axis guard, the second the peak pair check, the last the
        # equal-list guard
        "Original$2 (20% off for a limited time) Cache hit input: 0.2 USD/million tokens",
        "Original$0.3 Peak 0.15 USD/million tokens (50% off for a limited time)",
        "Original$2 (20% off for a limited time) Cache hit input: 2 USD/million tokens",
        "Original$0.4 0.4 USD/million tokens (20% off for a limited time)",
        # a list label whose amount sits in the suffix form places no list
        # amount, so the charged rate is unknown
        "Original 0.4 USD (20% off)",
        "Original 0.4 USD/million tokens (20% off for a limited time)",
        "List price 0.4 USD/million tokens (20% off for a limited time)",
        # the page's `cached` spelling names another priced axis too
        "Original$0.4 $0.3 cached (20% off for a limited time)",
        "Original$0.4 $0.3 Cached (20% off for a limited time)",
        # the cache axis matches its `cach` stem anywhere in the cell, in any
        # case and inside a longer word, glued or with a separator; each cell
        # below prints that axis beside the list amount, so no single charged
        # rate is read
        "Original$0.4 (20% off for a limited time) CacheHit $0.1",
        "Original$0.4 (20% off for a limited time) cache-hit $0.1",
        "Original$0.4 (20% off for a limited time) Cachehit $0.1",
        "Original$0.4 (20% off for a limited time) xcache $0.1",
        "Original$0.4 (20% off for a limited time) Implicit caching: $0.1",
        "Original$0.4 (20% off for a limited time) Context caching $0.1",
        "Original$0.4 (20% off for a limited time) CACHING $0.1",
        "Original$0.4 (20% off for a limited time) CACHEHIT $0.1",
        "Original$0.4 (20% off for a limited time) cache_read $0.1",
        # a promo cell naming the cache axis raises whatever its amount count:
        # the cache-axis guard fires on the marker and cache stem, so one
        # list-labelled amount beside the marker still raises
        "Cache hit Original$0.1 (20% off for a limited time)",
        "List price $0.1 Limited-time 20% off cache hit",
        "Original$0.4 (20% off for a limited time) context caching discount available",
        "Cache hit Original$0.1 (20% discount for a limited time)",
        "Original$0.4 (20% discount for a limited time) CacheHit $0.1",
        # a zero-amount promo cell naming the cache axis raises rather than
        # reading as unpriced and falling through to a later table
        "20% off cache hit",
        "Original (20% off for a limited time) cache hit",
        "Context caching 50% off",
        "List price -- Limited-time 20% off cache hit",
        "50% discount cache hit",
        "Context caching 50% discount",
        # an amount-shaped suffix token the grammar cannot read beside a
        # readable dollar amount
        "$0.4 1.2.3 USD",
    ],
)
def test_scrape_unreadable_promo_cell_raises(dashscope_cfg, monkeypatch, cell):
    rows = (
        f"<tr><td>qwen-x</td><td>International</td><td>0&lt;Token≤1M</td>"
        f"<td>{cell}</td><td>$1</td><td>None</td></tr>"
    )
    serve_html(monkeypatch, pricing_table(rows))
    with pytest.raises(FetchError, match="qwen-x"):
        dashscope_scrape.scrape(dashscope_cfg, "qwen-x")


# --- the 2026-08-19 page (the `Input price` headers) ------------------------


# the pre-change scraper's output on the 2026-08-19 fixture; qwen3.7-plus
# alone moves, its `List price ... 20% off` cells now record the rate in force
OLD_EN_RATES = {
    "glm-5.1": (1.4, 4.4),
    "glm-5.2": (1.4, 4.4),
    "glm-5.2-fast-preview": (2.8, 8.8),
    "qwen-plus": (0.4, 1.2),
    "qwen-plus-2025-01-25": (0.4, 1.2),
    "qwen-plus-2025-04-28": (0.4, 1.2),
    "qwen-plus-2025-07-14": (0.4, 1.2),
    "qwen-plus-2025-07-28": (0.4, 1.2),
    "qwen-plus-2025-09-11": (0.4, 1.2),
    "qwen-plus-2025-12-01": (0.4, 1.2),
    "qwen-plus-latest": (0.4, 1.2),
    "qwen3-max": None,
    "qwen3-max-2026-01-23": None,
    "qwen3.5-plus": (0.4, 2.4),
    "qwen3.5-plus-2026-02-15": (0.4, 2.4),
    "qwen3.5-plus-2026-04-20": (0.4, 2.4),
    "qwen3.6-plus": (0.5, 3.0),
    "qwen3.6-plus-2026-04-02": (0.5, 3.0),
    "qwen3.7-max": None,
    "qwen3.7-max-2026-05-20": None,
    "qwen3.7-max-2026-06-08": None,
    "qwen3.7-plus": (0.32, 1.28),
    "qwen3.7-plus-2026-05-26": (0.4, 1.6),
}


def test_old_header_fixture_prices_as_before(dashscope_cfg, monkeypatch):
    serve_pages(monkeypatch, en=OLD_EN_FIXTURE)
    assert {model_id: rates(dashscope_cfg, model_id) for model_id in OLD_EN_RATES} == OLD_EN_RATES


def test_scrape_old_fixture_model_absent_returns_none(dashscope_cfg, monkeypatch):
    serve_pages(monkeypatch, en=OLD_EN_FIXTURE)
    assert dashscope_scrape.scrape(dashscope_cfg, "qwen3.8-max") is None


def test_scrape_omni_split_columns_take_first_sub_column(dashscope_cfg, monkeypatch):
    # the omni tables split the input span into text/audio/image and the
    # output span into three modes; the row cells follow the expanded grid,
    # so the first input position is the text rate and the first output
    # position the text-output rate (the base rates)
    html = (
        "<table><tr>"
        "<th>Model ID</th><th>Deployment scope</th>"
        "<th colspan='3'>Input price (per 1 million tokens)</th>"
        "<th colspan='3'>Output price (per 1 million tokens)</th>"
        "<th>Free quota</th></tr>"
        "<tr><th>Text</th><th>Audio</th><th>Image/video</th>"
        "<th>Text Text-only input</th><th>Text Multimodal input</th>"
        "<th>Text + audio Audio only billed</th></tr>"
        "<tr><td>qwen2.5-omni-7b</td><td>International</td>"
        "<td>$0.10</td><td>$6.76</td><td>$0.28</td>"
        "<td>$0.40</td><td>$0.84</td><td>$13.51</td>"
        "<td>1 million tokens</td></tr>"
        "</table>"
    )
    serve_html(monkeypatch, html)
    pricing = dashscope_scrape.scrape(dashscope_cfg, "qwen2.5-omni-7b")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(0.10 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(0.40 / 1e6)


def test_scrape_reads_only_the_tables_own_header_cells(dashscope_cfg, monkeypatch):
    # a nested table inside a header cell must not widen the column grid, which
    # would shift every rate column and leave the row short of its indexes
    html = (
        "<table><tr><td>Model ID</td><td>Deployment scope"
        "<table><tr><td>nested</td></tr></table></td>"
        "<td>Input price (per 1 million tokens)</td>"
        "<td>Output price (per 1 million tokens)</td></tr>"
        "<tr><td>qwen-x</td><td>International</td><td>$0.1</td><td>$0.5</td></tr></table>"
    )
    serve_html(monkeypatch, html)
    pricing = dashscope_scrape.scrape(dashscope_cfg, "qwen-x")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(0.1 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(0.5 / 1e6)


def test_scrape_global_only_scope_returns_none(dashscope_cfg, monkeypatch):
    serve_pages(monkeypatch, en=OLD_EN_FIXTURE)
    assert dashscope_scrape.scrape(dashscope_cfg, "qwen3.7-max") is None


def test_scrape_short_row_falls_through_to_later_tables(dashscope_cfg, monkeypatch):
    header = (
        "<td>Input price (per 1 million tokens)</td><td>Output price (per 1 million tokens)</td>"
    )
    html = (
        "<table><tr><td>Model ID</td><td>Deployment scope</td>"
        f"{header}</tr>"
        "<tr><td>qwen-x</td><td>International</td></tr></table>"
        "<table><tr><td>Model ID</td><td>Deployment scope</td>"
        f"{header}</tr>"
        "<tr><td>qwen-x</td><td>International</td><td>$0.1</td><td>$0.5</td></tr></table>"
    )
    serve_html(monkeypatch, html)
    pricing = dashscope_scrape.scrape(dashscope_cfg, "qwen-x")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(0.1 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(0.5 / 1e6)
    assert pricing.max_tokens_in == pricing.max_tokens_out == 0


def test_scrape_unpriced_row_falls_through_to_later_tables(dashscope_cfg, monkeypatch):
    header = (
        "<td>Input price (per 1 million tokens)</td><td>Output price (per 1 million tokens)</td>"
    )
    html = (
        "<table><tr><td>Model ID</td><td>Deployment scope</td>"
        f"{header}</tr>"
        "<tr><td>qwen-x</td><td>International</td><td>List price --</td><td>--</td></tr></table>"
        "<table><tr><td>Model ID</td><td>Deployment scope</td>"
        f"{header}</tr>"
        "<tr><td>qwen-x</td><td>International</td><td>$0.1</td><td>$0.5</td></tr></table>"
    )
    serve_html(monkeypatch, html)
    pricing = dashscope_scrape.scrape(dashscope_cfg, "qwen-x")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(0.1 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(0.5 / 1e6)


def test_scrape_zero_amount_promo_cell_raises_before_a_later_table(dashscope_cfg, monkeypatch):
    header = (
        "<td>Input price (per 1 million tokens)</td><td>Output price (per 1 million tokens)</td>"
    )
    html = (
        "<table><tr><td>Model ID</td><td>Deployment scope</td>"
        f"{header}</tr>"
        "<tr><td>qwen-x</td><td>International</td>"
        "<td>20% off cache hit</td><td>$1</td></tr></table>"
        "<table><tr><td>Model ID</td><td>Deployment scope</td>"
        f"{header}</tr>"
        "<tr><td>qwen-x</td><td>International</td><td>$0.1</td><td>$0.5</td></tr></table>"
    )
    serve_html(monkeypatch, html)
    with pytest.raises(FetchError, match="qwen-x"):
        dashscope_scrape.scrape(dashscope_cfg, "qwen-x")


@pytest.mark.parametrize("cell", ["List price --", "20% discounted tokens cache hit"])
def test_scrape_zero_amount_cell_without_a_discount_marker_yields_no_rate(
    dashscope_cfg, monkeypatch, cell
):
    rows = (
        "<tr><td>qwen-x</td><td>International</td><td>0&lt;Token≤1M</td>"
        f"<td>{cell}</td><td>$1</td><td>None</td></tr>"
    )
    serve_html(monkeypatch, pricing_table(rows))
    assert rates(dashscope_cfg, "qwen-x") is None


def test_scrape_page_without_pricing_tables_raises_fetch_error(dashscope_cfg, monkeypatch):
    serve_html(monkeypatch, "<table><tr><td>unrelated</td></tr></table>")
    with pytest.raises(FetchError):
        dashscope_scrape.scrape(dashscope_cfg, "qwen3.7-plus")


# --- detection --------------------------------------------------------------


def test_detect_reads_only_the_cn_text_generation_page(dashscope_cfg, monkeypatch):
    # candidates stay on the text-generation page, so a priced image or video
    # model of the pricing page never becomes a chat candidate
    fetched = serve_pages(monkeypatch)
    detected = dashscope_detect.detect(dashscope_cfg)
    assert detected == CN_IDS
    assert fetched == [CN_URL]
    assert "qwen-image-3.0" not in detected


def test_detect_takes_every_id_token_of_a_multi_id_first_cell(dashscope_cfg, monkeypatch):
    html = (
        "<table><tr><td>模型 ID</td><td>上下文</td></tr>"
        "<tr><td>qwen3.7-max 查看快照版本 qwen3.7-max-2026-06-08 qwen3.7-max-preview</td>"
        "<td>1M</td></tr></table>"
    )
    serve_html(monkeypatch, html)
    assert dashscope_detect.detect(dashscope_cfg) == [
        "qwen3.7-max",
        "qwen3.7-max-2026-06-08",
        "qwen3.7-max-preview",
    ]


def test_detect_excludes_resold_first_party_ids(dashscope_cfg, monkeypatch):
    rows = "".join(f"<tr><td>{model_id}</td></tr>" for model_id in ("qwen-x", "glm-5.2"))
    serve_html(monkeypatch, f"<table><tr><td>模型 ID</td></tr>{rows}</table>")
    assert dashscope_detect.detect(dashscope_cfg) == ["qwen-x"]


def test_detect_malformed_page_raises_fetch_error(dashscope_cfg, monkeypatch):
    serve_html(monkeypatch, "<html></html>")
    with pytest.raises(FetchError):
        dashscope_detect.detect(dashscope_cfg)


def test_detect_tables_without_ids_raise_fetch_error(dashscope_cfg, monkeypatch):
    serve_html(monkeypatch, "<table><tr><td>模型 ID</td></tr><tr><td>!!</td></tr></table>")
    with pytest.raises(FetchError, match="model ids"):
        dashscope_detect.detect(dashscope_cfg)


def test_detect_priced_lists_every_international_priced_id(dashscope_cfg, monkeypatch):
    fetched = serve_pages(monkeypatch)
    priced = dashscope_detect.detect_priced(dashscope_cfg)
    assert fetched == [EN_URL]
    assert priced == EN_PRICED_IDS
    assert set(FALSE_REMOVALS) <= set(priced)
    assert set(LIVE_STORED) <= set(priced)
    # first-cell notes (`Current capabilities are equivalent to ...`, `Cache
    # unit price`, `Context cache enjoys a discount`) and tier labels never
    # read as ids
    assert {"Cache", "unit", "price", "2K", "Current", "Context", "cache"}.isdisjoint(priced)


def test_detect_priced_reads_the_old_header_page_too(dashscope_cfg, monkeypatch):
    serve_pages(monkeypatch, en=OLD_EN_FIXTURE)
    priced = dashscope_detect.detect_priced(dashscope_cfg)
    assert "qwen3.7-plus-2026-05-26" in priced
    assert "glm-5.2-fast-preview" in priced
    # Global-only and Hong Kong rows are not the International price
    assert "qwen3.7-max" not in priced
    assert "qwen3-max" not in priced
    # resold first-party ids stay out, as in detect
    assert "glm-5.2" not in priced
    assert "glm-5.1" not in priced


def test_detect_priced_skips_rows_without_both_amounts(dashscope_cfg, monkeypatch):
    rows = (
        "<tr><td>qwen-priced</td><td>International</td><td>0&lt;Token≤1M</td>"
        "<td>$0.1</td><td>$0.4</td><td>None</td></tr>"
        "<tr><td>qwen-free</td><td>International</td><td>0&lt;Token≤1M</td>"
        "<td>Limited Time Free</td><td>$0.4</td><td>None</td></tr>"
        "<tr><td>qwen-global</td><td>Global</td><td>0&lt;Token≤1M</td>"
        "<td>$0.1</td><td>$0.4</td><td>None</td></tr>"
        "<tr><td>qwen-split</td><td>International</td><td>0&lt;Token≤1M</td>"
        "<td>Original$0.2 (60% off off-peak) 20% off peak</td><td>$0.4</td><td>None</td></tr>"
        "<tr><td>qwen-comma</td><td>International</td><td>0&lt;Token≤1M</td>"
        "<td>$0,30</td><td>$0.4</td><td>None</td></tr>"
    )
    serve_html(monkeypatch, pricing_table(rows))
    # an amount the scraper cannot read still lists the model: the scraper
    # raises on its cell, absence must not count it delisted
    assert dashscope_detect.detect_priced(dashscope_cfg) == [
        "qwen-priced",
        "qwen-split",
        "qwen-comma",
    ]


@pytest.mark.parametrize(
    "cell",
    [
        "20% off cache hit",
        "Context caching 50% off",
        "Original (20% off for a limited time) cache hit",
    ],
)
def test_detect_priced_lists_a_cache_marked_promo_cell_without_an_amount(
    dashscope_cfg, monkeypatch, cell
):
    rows = (
        "<tr><td>qwen-x</td><td>International</td><td>0&lt;Token≤1M</td>"
        f"<td>{cell}</td><td>$1</td><td>None</td></tr>"
    )
    serve_html(monkeypatch, pricing_table(rows))
    assert priced_ids(dashscope_cfg) == ["qwen-x"]
    with pytest.raises(FetchError, match="qwen-x"):
        dashscope_scrape.scrape(dashscope_cfg, "qwen-x")


@pytest.mark.parametrize(
    ("input_cell", "output_cell"),
    [
        ("$0,30", "Limited Time Free"),
        ("Limited Time Free", "$0,30"),
        ("$0,30", ""),
    ],
)
def test_detect_priced_lists_a_row_with_one_unreadable_amount_and_one_empty_cell(
    dashscope_cfg, monkeypatch, input_cell, output_cell
):
    rows = (
        "<tr><td>qwen-x</td><td>International</td><td>0&lt;Token≤1M</td>"
        f"<td>{input_cell}</td><td>{output_cell}</td><td>None</td></tr>"
    )
    serve_html(monkeypatch, pricing_table(rows))
    assert priced_ids(dashscope_cfg) == ["qwen-x"]
    with pytest.raises(FetchError, match="qwen-x"):
        dashscope_scrape.scrape(dashscope_cfg, "qwen-x")


@pytest.mark.parametrize(
    "cell",
    [
        "Tier 2 20% off cache hit",
        "Valid until 2026-12-31 20% off cache hit",
    ],
)
def test_detect_priced_lists_a_cache_marker_behind_a_number(dashscope_cfg, monkeypatch, cell):
    rows = (
        "<tr><td>qwen-x</td><td>International</td><td>0&lt;Token≤1M</td>"
        f"<td>{cell}</td><td>$1</td><td>None</td></tr>"
    )
    serve_html(monkeypatch, pricing_table(rows))
    with pytest.raises(FetchError, match="qwen-x"):
        dashscope_scrape.scrape(dashscope_cfg, "qwen-x")
    assert priced_ids(dashscope_cfg) == ["qwen-x"]


@pytest.mark.parametrize(
    ("input_cell", "output_cell"),
    [
        ("$0.1", "$0.4"),
        ("$0.1", "Limited Time Free"),
        ("Limited Time Free", "--"),
        ("$0,30", "Limited Time Free"),
        ("20% off cache hit", "$0.4"),
        ("Tier 2 20% off cache hit", "$0.4"),
        ("$0.4 (20% off for a limited time)", "--"),
        ("Original$0.4 (limited time)", "--"),
        ("Peak $0.3", "Peak $0.9 Off-peak $0.5"),
        ("Peak $0.3 Off-peak $0.15", "$0.9"),
        ("Peak $0.3 Off-peak $0.15", "Limited Time Free"),
        ("0.15 USD/million tokens", "Limited Time Free"),
        ("$0.4 cached $0.04", "$0.1"),
    ],
)
def test_detect_priced_lists_a_row_exactly_when_scrape_refuses_or_prices_it(
    dashscope_cfg, monkeypatch, input_cell, output_cell
):
    rows = (
        "<tr><td>qwen-x</td><td>International</td><td>0&lt;Token≤1M</td>"
        f"<td>{input_cell}</td><td>{output_cell}</td><td>None</td></tr>"
    )
    serve_html(monkeypatch, pricing_table(rows))
    try:
        pricing = dashscope_scrape.scrape(dashscope_cfg, "qwen-x")
    except FetchError:
        scraper_lists = True
    else:
        scraper_lists = pricing is not None
    assert (priced_ids(dashscope_cfg) == ["qwen-x"]) == scraper_lists


def test_scraper_and_detector_share_one_row_price_reader():
    assert dashscope_scrape.read_row_price is dashscope_detect.read_row_price


def test_detect_priced_lists_an_id_when_any_international_row_counts(dashscope_cfg, monkeypatch):
    rows = (
        "<tr><td>qwen-first</td><td>International</td><td>0&lt;Token≤1M</td>"
        "<td>$0.1</td><td>$0.4</td><td>None</td></tr>"
        "<tr><td>qwen-first</td><td>International</td><td>0&lt;Token≤1M</td>"
        "<td>Limited Time Free</td><td>--</td><td>None</td></tr>"
        "<tr><td>qwen-later</td><td>International</td><td>0&lt;Token≤1M</td>"
        "<td>$0.1</td><td>Limited Time Free</td><td>None</td></tr>"
        "<tr><td>qwen-later</td><td>International</td><td>0&lt;Token≤1M</td>"
        "<td>Tier 2 20% off cache hit</td><td>$0.4</td><td>None</td></tr>"
        "<tr><td>qwen-none</td><td>International</td><td>0&lt;Token≤1M</td>"
        "<td>Limited Time Free</td><td>--</td><td>None</td></tr>"
    )
    serve_html(monkeypatch, pricing_table(rows))
    assert priced_ids(dashscope_cfg) == ["qwen-first", "qwen-later"]
    with pytest.raises(FetchError, match="qwen-later"):
        dashscope_scrape.scrape(dashscope_cfg, "qwen-later")


def test_detect_priced_reads_the_usd_suffix_amount_form(dashscope_cfg, monkeypatch):
    # the live audio rows price in the suffix form; either currency form
    # lists the row as priced, and the scraper reads its amount
    rows = (
        "<tr><td>qwen-usd</td><td>International</td><td>0&lt;Token≤1M</td>"
        "<td>0.15 USD/million tokens</td><td>0.4 USD/million tokens</td><td>None</td></tr>"
        "<tr><td>qwen-half</td><td>International</td><td>0&lt;Token≤1M</td>"
        "<td>0.15 USD/million tokens</td><td>Limited Time Free</td><td>None</td></tr>"
    )
    serve_html(monkeypatch, pricing_table(rows))
    assert dashscope_detect.detect_priced(dashscope_cfg) == ["qwen-usd"]
    assert rates(dashscope_cfg, "qwen-usd") == (0.15, 0.4)


def test_detect_priced_raises_when_the_page_prices_no_id(dashscope_cfg, monkeypatch):
    # a header reword the table walk cannot read must not empty the priced
    # set, or every stored id would count absent
    html = (
        "<table><tr><td>Model ID</td><td>Service Deployment Scope</td>"
        "<td>Input cost</td><td>Output cost</td></tr>"
        "<tr><td>qwen-x</td><td>International</td><td>$0.1</td><td>$0.4</td></tr></table>"
    )
    serve_html(monkeypatch, html)
    with pytest.raises(FetchError, match="no priced International rows"):
        dashscope_detect.detect_priced(dashscope_cfg)


def test_detect_priced_raises_without_pricing_tables(dashscope_cfg, monkeypatch):
    serve_html(monkeypatch, "<table><tr><td>unrelated</td></tr></table>")
    with pytest.raises(FetchError, match="no pricing tables"):
        dashscope_detect.detect_priced(dashscope_cfg)


# --- fixtures ---------------------------------------------------------------


def test_fixtures_carry_the_2026_11_18_page_shapes():
    en = (FIXTURES / "model-pricing-intl.html").read_text()
    cn = (FIXTURES / "textgen-cn.html").read_text()
    old = (FIXTURES / OLD_EN_FIXTURE).read_text()
    assert en.startswith(f"<!-- captured 2026-11-18 from {EN_URL} ;")
    assert cn.startswith(f"<!-- captured 2026-11-18 from {CN_URL} ;")
    assert "Input unit price" in en
    assert "Input price" not in en
    assert "Input price" in old
    # the CN page lists official versions only: no snapshot collapsible
    assert "查看快照版本" not in cn


def test_live_fixture_drops_script_elements_and_request_ids():
    live = (FIXTURES / LIVE_EN_FIXTURE).read_text()
    soup = BeautifulSoup(live, "html.parser")
    assert soup.find(["script", "style", "svg"]) is None
    assert not any(token in live for token in ("asid", "traceid", "trid"))
