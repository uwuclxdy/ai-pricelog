from __future__ import annotations

from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from ai_pricelog.config import ProviderCfg
from ai_pricelog.detectors import digitalocean_page as detector
from ai_pricelog.pricing import to_mtok
from ai_pricelog.scrapers import digitalocean_page as scraper
from ai_pricelog.web import FetchError
from conftest import move_last_row_to_second_tbody

PAGE_URL = "https://docs.digitalocean.com/products/inference/details/pricing/"
FIXTURE = Path(__file__).parent / "fixtures" / "digitalocean_page" / "pricing.html"
CAPTURE = Path(__file__).parent / "fixtures" / "digitalocean_page" / "pricing-2026-12-22.html"

EXPECTED_IDS = [
    "claude-fable-5.1",
    "claude-fable-5",
    "claude-haiku-4.5",
    "claude-opus-5",
    "claude-opus-5-fast-mode",
    "claude-opus-4.8",
    "claude-opus-4.8-fast-mode",
    "claude-opus-4.7",
    "claude-opus-4.6",
    "claude-opus-4.5",
    "claude-sonnet-5",
    "claude-sonnet-4.6",
    "claude-sonnet-4.5",
    "trinity-large",
    "gpt-oss-120b",
    "gpt-oss-20b",
    "gpt-6-astra",
    "gpt-6-astra-fast-mode",
    "gpt-6-astra-flex-mode",
    "gpt-5.6-sol",
    "gpt-5.6-sol-fast-mode",
    "gpt-5.6-sol-flex-mode",
    "gpt-5.6-terra",
    "gpt-5.6-terra-fast-mode",
    "gpt-5.6-terra-flex-mode",
    "gpt-5.6-luna",
    "gpt-5.6-luna-fast-mode",
    "gpt-5.6-luna-flex-mode",
    "gpt-5.5",
    "gpt-5.5-fast-mode",
    "gpt-5.5-flex-mode",
    "gpt-5.4",
    "gpt-5.4-fast-mode",
    "gpt-5.4-flex-mode",
    "gpt-5.4-mini",
    "gpt-5.4-mini-fast-mode",
    "gpt-5.4-mini-flex-mode",
    "gpt-5.4-nano",
    "gpt-5.4-nano-flex-mode",
    "gpt-5.4-pro",
    "gpt-5.4-pro-flex-mode",
    "gpt-5.3-codex",
    "gpt-5.3-codex-fast-mode",
    "gpt-5.2",
    "gpt-5.2-fast-mode",
    "gpt-5.2-flex-mode",
    "gpt-5.2-pro",
    "gpt-5",
    "gpt-5-fast-mode",
    "gpt-5-flex-mode",
    "gpt-5-mini",
    "gpt-5-mini-fast-mode",
    "gpt-5-mini-flex-mode",
    "gpt-5-nano",
    "gpt-5-nano-flex-mode",
    "gpt-4.1",
    "gpt-4.1-fast-mode",
    "gpt-4o",
    "gpt-4o-fast-mode",
    "gpt-4o-mini",
    "gpt-4o-mini-fast-mode",
    "o1",
    "o3",
    "o3-fast-mode",
    "o3-flex-mode",
    "o3-mini",
    "qwen3.8-max",
    "qwen-3.5-397b-a17b",
    "deepseek-v4.1-flash",
    "deepseek-v4-pro-0813",
    "deepseek-v4-flash-0731",
    "deepseek-v4-pro",
    "deepseek-v4-flash",
    "deepseek-v3.2",
    "gemma-4",
    "minimax-m2.5",
    "kimi-k3",
    "kimi-k2.6",
    "llama-4-maverick-17b-128e-instruct",
    "ministral-3-14b-instruct",
    "nemotron-3-ultra",
    "nemotron-nano-3-omni",
    "nemotron-nano-12b-v2-vl",
    "mimo-v2.5-pro",
    "glm-5.3",
    "glm-5.3-flash",
    "glm-5.2",
]


def cfg() -> ProviderCfg:
    return ProviderCfg(
        key="digitalocean",
        provider="DigitalOcean",
        detector="digitalocean_page",
        detector_url=PAGE_URL,
        scraper="digitalocean_page",
        scraper_url=PAGE_URL,
    )


def load_soup() -> BeautifulSoup:
    return BeautifulSoup(FIXTURE.read_text(), "html.parser")


def matrix_page(
    header: str = "Serverless Inference",
    body: str = "",
    name: str = "Kimi K3",
) -> BeautifulSoup:
    """a minimal one-row page: the table, the pricing matrix, one data row.

    the default data row prices Standard $3.00/$15.00 with $0.30 cache read;
    `body` replaces the matrix's inner markup for the malformed-shape tests.
    """
    if not body:
        body = (
            '<span class="gen-ai-pricing-matrix-row gen-ai-pricing-matrix-header" role="row">'
            '<span role="columnheader">Processing mode</span>'
            '<span role="columnheader">Prompt length</span>'
            '<span role="columnheader">Input</span>'
            '<span role="columnheader">Output</span>'
            '<span role="columnheader">Cache read</span></span>'
            '<span class="gen-ai-pricing-matrix-row" role="row">'
            '<span role="rowheader">Standard</span>'
            '<span role="rowheader">All prompts</span>'
            '<span role="cell">$3.00</span>'
            '<span role="cell">$15.00</span>'
            '<span role="cell">$0.30</span></span>'
        )
    return BeautifulSoup(
        "<table><thead><tr><th>Model</th>"
        f"<th>{header}</th></tr></thead><tbody><tr><td><a>{name}</a></td>"
        '<td><span class="gen-ai-pricing-matrix-wrap">'
        f'<span class="gen-ai-pricing-matrix" role="table">{body}</span>'
        "</span></td></tr></tbody></table>",
        "html.parser",
    )


def test_detect_serverless_models(monkeypatch):
    monkeypatch.setattr(detector, "fetch_soup", lambda url: load_soup())
    assert detector.detect(cfg()) == EXPECTED_IDS


def test_scrape_claude_opus_5(monkeypatch):
    # the Standard row: $5.00/$25.00 with $0.50 cache read; the Fast Mode
    # row prices the -fast-mode id, never the base
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: load_soup())
    pricing = scraper.scrape(cfg(), "claude-opus-5")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(5.00 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(25.00 / 1e6)
    assert pricing.cache_read_cost_per_token == pytest.approx(0.50 / 1e6)
    assert pricing.mode == "chat"


def test_scrape_claude_opus_5_fast_mode(monkeypatch):
    # the -fast-mode id reads the matrix's Fast Mode row: $10/$50/$1.00
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: load_soup())
    pricing = scraper.scrape(cfg(), "claude-opus-5-fast-mode")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(10.00 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(50.00 / 1e6)
    assert pricing.cache_read_cost_per_token == pytest.approx(1.00 / 1e6)


def test_scrape_mode_row_absent_returns_none(monkeypatch):
    # claude-opus-4.7's matrix carries no Fast Mode row: the -fast-mode id
    # is not among the in-scope rows
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: load_soup())
    assert scraper.scrape(cfg(), "claude-opus-4.7-fast-mode") is None


def test_scrape_long_context_first_group_standard(monkeypatch):
    # Claude Sonnet 4.5 prices a <= 200K and a > 200K Standard row; the
    # first Standard row is the standard rate, the long-context tier drops
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: load_soup())
    pricing = scraper.scrape(cfg(), "claude-sonnet-4.5")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(3.00 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(15.00 / 1e6)
    assert pricing.cache_read_cost_per_token == pytest.approx(0.30 / 1e6)


def test_scrape_long_context_override(monkeypatch):
    # the > 200K Standard row emits one min_tokens override at 200k; its
    # N/A cache-read cell inherits the base rate, so the override carries no
    # cache_read_mtok
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: load_soup())
    pricing = scraper.scrape(cfg(), "claude-sonnet-4.5")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(3.00 / 1e6)  # base unchanged
    assert pricing.window_rates == (
        {"min_tokens": 200_000, "input_mtok": 6.00, "output_mtok": 22.50},
    )


def test_scrape_deepseek_v4_pro_0813(monkeypatch):
    # the provider-hosted table (Provider | Model | Serverless Inference)
    # prices this DeepSeek row $1.32/$3.96/$0.044
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: load_soup())
    pricing = scraper.scrape(cfg(), "deepseek-v4-pro-0813")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(1.32 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(3.96 / 1e6)
    assert pricing.cache_read_cost_per_token == pytest.approx(0.044 / 1e6)


def test_scrape_flex_mode_row(monkeypatch):
    # gpt-5.4-mini's Flex Mode row prices the -flex-mode id: $0.375/$2.25
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: load_soup())
    pricing = scraper.scrape(cfg(), "gpt-5.4-mini-flex-mode")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(0.375 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(2.25 / 1e6)
    assert pricing.cache_read_cost_per_token == pytest.approx(0.0375 / 1e6)


def test_scrape_no_cache_read_column(monkeypatch):
    # GPT-5.4 pro's matrix has no Cache read column
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: load_soup())
    pricing = scraper.scrape(cfg(), "gpt-5.4-pro")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(30.00 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(180.00 / 1e6)
    assert pricing.cache_read_cost_per_token is None


def test_scrape_link_name_with_cell_suffix(monkeypatch):
    # "MiniMax M2.5 (Public Preview)" keys by the link text "MiniMax M2.5"
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: load_soup())
    pricing = scraper.scrape(cfg(), "minimax-m2.5")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(0.30 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(1.20 / 1e6)
    assert pricing.cache_read_cost_per_token == pytest.approx(0.06 / 1e6)


def test_scrape_unknown_model_returns_none(monkeypatch):
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: load_soup())
    assert scraper.scrape(cfg(), "claude-opus-6") is None


def test_scrape_image_model_out_of_scope(monkeypatch):
    # GPT-image-1 carries a matrix but is an image model: detected ids
    # exclude it and scrape reads it as absent
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: load_soup())
    assert scraper.scrape(cfg(), "gpt-image-1") is None


def test_detect_missing_table_raises(monkeypatch):
    monkeypatch.setattr(
        detector,
        "fetch_soup",
        lambda url: BeautifulSoup(
            "<table><tr><th>GPU</th><th>Price</th></tr></table>", "html.parser"
        ),
    )
    with pytest.raises(FetchError, match="no per-model serverless pricing table"):
        detector.detect(cfg())


def test_detect_table_without_priced_rows_raises(monkeypatch):
    # a serverless table whose rows carry no pricing matrix prices nothing;
    # empty detection is a parse failure, never a quiet empty run
    monkeypatch.setattr(
        detector,
        "fetch_soup",
        lambda url: BeautifulSoup(
            "<table><thead><tr><th>Model</th><th>Serverless Inference</th></tr>"
            "</thead><tbody><tr><td>Flux Schnell</td>"
            "<td>$0.0030 per megapixel</td></tr></tbody></table>",
            "html.parser",
        ),
    )
    with pytest.raises(FetchError, match="no model ids"):
        detector.detect(cfg())


def test_detect_header_wording_drift_still_matches(monkeypatch):
    # the pinned table headers match by folded-cell prefix: the live page
    # appends "USD per 1M tokens unless noted" to the Serverless Inference
    # header since 2026-09-15, and the fold absorbs internal whitespace
    # runs and &/and — all three still locate the serverless tables
    monkeypatch.setattr(
        detector,
        "fetch_soup",
        lambda url: matrix_page(header="Serverless  Inference & USD per 1M tokens unless noted"),
    )
    assert detector.detect(cfg()) == ["kimi-k3"]


def test_malformed_matrix_no_standard_rates_raises(monkeypatch):
    # a matrix whose Standard row carries no input/output amounts is a
    # shape break, never a silent unpriced read
    monkeypatch.setattr(
        scraper,
        "fetch_soup",
        lambda url: matrix_page(
            body='<span class="gen-ai-pricing-matrix-row gen-ai-pricing-matrix-header" role="row">'
            '<span role="columnheader">Processing mode</span>'
            '<span role="columnheader">Prompt length</span>'
            '<span role="columnheader">Input</span>'
            '<span role="columnheader">Output</span></span>'
            '<span class="gen-ai-pricing-matrix-row" role="row">'
            '<span role="rowheader">Standard</span>'
            '<span role="rowheader">All prompts</span>'
            '<span role="cell">N/A</span>'
            '<span role="cell">N/A</span></span>'
        ),
    )
    with pytest.raises(FetchError, match="no per-1M input/output rates"):
        scraper.scrape(cfg(), "kimi-k3")


def test_scrape_input_only_standard_row_prices_output_zero(monkeypatch):
    # Jev's matrix: one Standard row, input $0.042, output N/A, no cache
    # columns. an input-only model bills input tokens only, so the free
    # output reads as a real zero (the litellm convention)
    monkeypatch.setattr(
        scraper,
        "fetch_soup",
        lambda url: matrix_page(
            name="Jev",
            body='<span class="gen-ai-pricing-matrix-row gen-ai-pricing-matrix-header" role="row">'
            '<span role="columnheader">Processing mode</span>'
            '<span role="columnheader">Prompt length</span>'
            '<span role="columnheader">Input</span>'
            '<span role="columnheader">Output</span></span>'
            '<span class="gen-ai-pricing-matrix-row" role="row">'
            '<span role="rowheader">Standard</span>'
            '<span role="rowheader">All prompts</span>'
            '<span role="cell">$0.042</span>'
            '<span role="cell">N/A</span></span>',
        ),
    )
    pricing = scraper.scrape(cfg(), "jev")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(0.042 / 1e6)
    assert pricing.output_cost_per_token == 0.0
    assert pricing.cache_read_cost_per_token is None
    assert pricing.mode == "chat"


def test_scrape_input_only_blank_output_cell_prices_zero(monkeypatch):
    # "-" and empty output cells are explicit no-rate statements too: the
    # input-only class covers every cell the page leaves rate-less, while a
    # matrix without the Output column stays a shape break
    monkeypatch.setattr(
        scraper,
        "fetch_soup",
        lambda url: matrix_page(
            name="Jev",
            body='<span class="gen-ai-pricing-matrix-row gen-ai-pricing-matrix-header" role="row">'
            '<span role="columnheader">Processing mode</span>'
            '<span role="columnheader">Prompt length</span>'
            '<span role="columnheader">Input</span>'
            '<span role="columnheader">Output</span></span>'
            '<span class="gen-ai-pricing-matrix-row" role="row">'
            '<span role="rowheader">Standard</span>'
            '<span role="rowheader">All prompts</span>'
            '<span role="cell">$0.042</span>'
            '<span role="cell">-</span></span>',
        ),
    )
    pricing = scraper.scrape(cfg(), "jev")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(0.042 / 1e6)
    assert pricing.output_cost_per_token == 0.0


def test_scrape_missing_output_column_raises(monkeypatch):
    # a matrix whose header drops the Output column is a page-shape break:
    # only an explicit rate-less output cell prices 0.0, a missing column
    # must never silently zero every model on the provider
    monkeypatch.setattr(
        scraper,
        "fetch_soup",
        lambda url: matrix_page(
            name="Jev",
            body='<span class="gen-ai-pricing-matrix-row gen-ai-pricing-matrix-header" role="row">'
            '<span role="columnheader">Processing mode</span>'
            '<span role="columnheader">Prompt length</span>'
            '<span role="columnheader">Input</span></span>'
            '<span class="gen-ai-pricing-matrix-row" role="row">'
            '<span role="rowheader">Standard</span>'
            '<span role="rowheader">All prompts</span>'
            '<span role="cell">$0.042</span></span>',
        ),
    )
    with pytest.raises(FetchError, match="without an 'output' column"):
        scraper.scrape(cfg(), "jev")


def test_detect_input_only_model_emits_id(monkeypatch):
    # the detector emits the input-only model's id from its four-column
    # matrix; the scrape fallback is pinned in
    # test_scrape_input_only_standard_row_prices_output_zero
    monkeypatch.setattr(
        detector,
        "fetch_soup",
        lambda url: matrix_page(
            name="Jev",
            body='<span class="gen-ai-pricing-matrix-row gen-ai-pricing-matrix-header" role="row">'
            '<span role="columnheader">Processing mode</span>'
            '<span role="columnheader">Prompt length</span>'
            '<span role="columnheader">Input</span>'
            '<span role="columnheader">Output</span></span>'
            '<span class="gen-ai-pricing-matrix-row" role="row">'
            '<span role="rowheader">Standard</span>'
            '<span role="rowheader">All prompts</span>'
            '<span role="cell">$0.042</span>'
            '<span role="cell">N/A</span></span>',
        ),
    )
    assert detector.detect(cfg()) == ["jev"]


def test_scrape_input_only_row_loses_to_later_priced_row(monkeypatch):
    # a tiered matrix whose first Standard row is input-only: the later
    # row carrying both rates still prices the model
    monkeypatch.setattr(
        scraper,
        "fetch_soup",
        lambda url: matrix_page(
            name="Tiered Thing",
            body='<span class="gen-ai-pricing-matrix-row gen-ai-pricing-matrix-header" role="row">'
            '<span role="columnheader">Processing mode</span>'
            '<span role="columnheader">Prompt length</span>'
            '<span role="columnheader">Input</span>'
            '<span role="columnheader">Output</span></span>'
            '<span class="gen-ai-pricing-matrix-row" role="row">'
            '<span role="rowheader">Standard</span>'
            '<span role="rowheader">&lt;= 272K tokens</span>'
            '<span role="cell">$1.00</span>'
            '<span role="cell">N/A</span></span>'
            '<span class="gen-ai-pricing-matrix-row" role="row">'
            '<span role="rowheader">Standard</span>'
            '<span role="rowheader">&gt; 272K tokens</span>'
            '<span role="cell">$2.00</span>'
            '<span role="cell">$4.00</span></span>',
        ),
    )
    pricing = scraper.scrape(cfg(), "tiered-thing")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(2.00 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(4.00 / 1e6)


def test_scrape_input_only_mode_row_raises(monkeypatch):
    # a mode row with no output amount is still a shape break: the
    # input-only fallback is a Standard-row class only
    monkeypatch.setattr(
        scraper,
        "fetch_soup",
        lambda url: matrix_page(
            name="Jev",
            body='<span class="gen-ai-pricing-matrix-row gen-ai-pricing-matrix-header" role="row">'
            '<span role="columnheader">Processing mode</span>'
            '<span role="columnheader">Prompt length</span>'
            '<span role="columnheader">Input</span>'
            '<span role="columnheader">Output</span></span>'
            '<span class="gen-ai-pricing-matrix-row" role="row">'
            '<span role="rowheader">Fast Mode</span>'
            '<span role="rowheader">All prompts</span>'
            '<span role="cell">$0.10</span>'
            '<span role="cell">N/A</span></span>',
        ),
    )
    with pytest.raises(FetchError, match="no per-1M input/output rates"):
        scraper.scrape(cfg(), "jev-fast-mode")


def test_malformed_rate_cell_raises(monkeypatch):
    # a rate cell whose text is not a plain dollar amount is a shape break
    monkeypatch.setattr(
        scraper,
        "fetch_soup",
        lambda url: matrix_page(
            body='<span class="gen-ai-pricing-matrix-row gen-ai-pricing-matrix-header" role="row">'
            '<span role="columnheader">Processing mode</span>'
            '<span role="columnheader">Prompt length</span>'
            '<span role="columnheader">Input</span>'
            '<span role="columnheader">Output</span></span>'
            '<span class="gen-ai-pricing-matrix-row" role="row">'
            '<span role="rowheader">Standard</span>'
            '<span role="rowheader">All prompts</span>'
            '<span role="cell">$3.00 per 1M</span>'
            '<span role="cell">$15.00</span></span>'
        ),
    )
    with pytest.raises(FetchError, match="unparseable rate cell"):
        scraper.scrape(cfg(), "kimi-k3")


def test_malformed_matrix_row_cell_count_raises(monkeypatch):
    # a data row with a different cell count than the header is a shape break
    monkeypatch.setattr(
        scraper,
        "fetch_soup",
        lambda url: matrix_page(
            body='<span class="gen-ai-pricing-matrix-row gen-ai-pricing-matrix-header" role="row">'
            '<span role="columnheader">Processing mode</span>'
            '<span role="columnheader">Prompt length</span>'
            '<span role="columnheader">Input</span>'
            '<span role="columnheader">Output</span></span>'
            '<span class="gen-ai-pricing-matrix-row" role="row">'
            '<span role="rowheader">Standard</span>'
            '<span role="cell">$3.00</span>'
            '<span role="cell">$15.00</span></span>'
        ),
    )
    with pytest.raises(FetchError, match="3 cells against 4 columns"):
        scraper.scrape(cfg(), "kimi-k3")


def test_missing_processing_mode_column_raises(monkeypatch):
    # the mode split is load-bearing: a matrix without the Processing mode
    # column is a shape break
    monkeypatch.setattr(
        detector,
        "fetch_soup",
        lambda url: matrix_page(
            body='<span class="gen-ai-pricing-matrix-row gen-ai-pricing-matrix-header" role="row">'
            '<span role="columnheader">Prompt length</span>'
            '<span role="columnheader">Input</span>'
            '<span role="columnheader">Output</span></span>'
            '<span class="gen-ai-pricing-matrix-row" role="row">'
            '<span role="rowheader">All prompts</span>'
            '<span role="cell">$3.00</span>'
            '<span role="cell">$15.00</span></span>'
        ),
    )
    with pytest.raises(FetchError, match="processing mode"):
        detector.detect(cfg())


def test_detect_and_scrape_read_a_second_tbody(monkeypatch):
    # a row moved out of a table's first tbody into a second one must still
    # detect and scrape: the reader owns every tbody, never just the first
    soup = load_soup()
    assert move_last_row_to_second_tbody(soup) > 0
    monkeypatch.setattr(detector, "fetch_soup", lambda url: soup)
    assert detector.detect(cfg()) == EXPECTED_IDS
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: soup)
    for model_id in EXPECTED_IDS:
        assert scraper.scrape(cfg(), model_id) is not None


def test_a_model_row_in_the_thead_raises(monkeypatch):
    # a model row swallowed into the header vanishes from detect, so the model
    # would delist after two absent runs: the reader raises instead
    soup = matrix_page()
    table = soup.find("table")
    body_row = table.find("tbody").find("tr")
    body_row.extract()
    table.find("thead").append(body_row)
    monkeypatch.setattr(detector, "fetch_soup", lambda url: soup)
    with pytest.raises(FetchError, match="header holds 2 rows"):
        detector.detect(cfg())


def test_an_over_long_rate_cell_raises_instead_of_inf(monkeypatch):
    # this reader keeps its own "$X" fullmatch, so the shared amount grammar's
    # digit bound never sees the cell: a 3,000+ digit run floats to inf and
    # would ship as a price unless the reader refuses it
    monkeypatch.setattr(
        scraper,
        "fetch_soup",
        lambda url: matrix_page(
            body='<span class="gen-ai-pricing-matrix-row gen-ai-pricing-matrix-header" role="row">'
            '<span role="columnheader">Processing mode</span>'
            '<span role="columnheader">Prompt length</span>'
            '<span role="columnheader">Input</span>'
            '<span role="columnheader">Output</span></span>'
            '<span class="gen-ai-pricing-matrix-row" role="row">'
            '<span role="rowheader">Standard</span>'
            '<span role="rowheader">All prompts</span>'
            '<span role="cell">$' + "9" * 5000 + "</span>"
            '<span role="cell">$15.00</span></span>'
        ),
    )
    with pytest.raises(FetchError, match="unparseable rate cell"):
        scraper.scrape(cfg(), "kimi-k3")


def load_capture() -> BeautifulSoup:
    return BeautifulSoup(CAPTURE.read_text(encoding="utf-8"), "html.parser")


def pricing_outcome(
    pricing,
) -> tuple[
    tuple[float, float, float | None],
    tuple[tuple[int, float, float, float | None], ...],
]:
    rates = (
        to_mtok(pricing.input_cost_per_token),
        to_mtok(pricing.output_cost_per_token),
        None
        if pricing.cache_read_cost_per_token is None
        else to_mtok(pricing.cache_read_cost_per_token),
    )
    tiers = tuple(
        (
            entry["min_tokens"],
            entry["input_mtok"],
            entry["output_mtok"],
            entry.get("cache_read_mtok"),
        )
        for entry in pricing.window_rates
    )
    return rates, tiers


PRICE_HEADER = (
    '<span class="gen-ai-pricing-matrix-row gen-ai-pricing-matrix-header" role="row">'
    '<span role="columnheader">Processing mode</span>'
    '<span role="columnheader">Prompt length</span>'
    '<span role="columnheader">Input</span>'
    '<span role="columnheader">Output</span>'
    '<span role="columnheader">Cache read</span></span>'
)


def rate_row(mode: str, prompt: str, input_cell: str, output_cell: str, cache_cell: str) -> str:
    return (
        '<span class="gen-ai-pricing-matrix-row" role="row">'
        f'<span role="rowheader">{mode}</span>'
        f'<span role="rowheader">{prompt}</span>'
        f'<span role="cell">{input_cell}</span>'
        f'<span role="cell">{output_cell}</span>'
        f'<span role="cell">{cache_cell}</span></span>'
    )


def list_price_row(mode: str, prompt: str, rates: tuple[str, str, str]) -> str:
    input_amount, output_amount, cache_amount = rates
    return rate_row(
        f"{mode}, list price",
        prompt,
        f"<del>${input_amount}</del>",
        f"<del>${output_amount}</del>",
        f"<del>${cache_amount}</del>",
    )


def discounted_price_row(mode: str, prompt: str, rates: tuple[str, str, str]) -> str:
    input_amount, output_amount, cache_amount = rates
    return rate_row(
        f"{mode}, discounted price",
        prompt,
        f"<strong>${input_amount}</strong>",
        f"<strong>${output_amount}</strong>",
        f"<strong>${cache_amount}</strong>",
    )


def reverse_discount_rows(soup: BeautifulSoup) -> BeautifulSoup:
    matrix = soup.find("span", class_="gen-ai-pricing-matrix-discount")
    assert matrix is not None
    rows = matrix.find_all("span", class_="gen-ai-pricing-matrix-row", recursive=False)
    data_rows = [
        row for row in rows if "gen-ai-pricing-matrix-header" not in (row.get("class") or [])
    ]
    assert len(data_rows) == 2
    for row in data_rows:
        row.extract()
    for row in reversed(data_rows):
        matrix.append(row)
    return soup


CAPTURE_EXPECTED_IDS = [
    "claude-fable-5.2",
    "claude-fable-5.2-fast-mode",
    "claude-fable-5.1",
    "claude-fable-5",
    "claude-haiku-5.5",
    "claude-haiku-4.5",
    "claude-opus-5.6",
    "claude-opus-5.6-fast-mode",
    "claude-opus-5.5",
    "claude-opus-5.5-fast-mode",
    "claude-opus-5",
    "claude-opus-5-fast-mode",
    "claude-opus-4.8",
    "claude-opus-4.7",
    "claude-opus-4.6",
    "claude-opus-4.5",
    "claude-sonnet-5.6",
    "claude-sonnet-5.5",
    "claude-sonnet-5",
    "claude-sonnet-4.6",
    "gpt-oss-120b",
    "gpt-6.3-astra",
    "gpt-6.3-astra-fast-mode",
    "gpt-6.2-astra",
    "gpt-6.2-astra-fast-mode",
    "gpt-6.2-sol",
    "gpt-6.2-sol-fast-mode",
    "gpt-6.1-sol",
    "gpt-6.1-sol-fast-mode",
    "gpt-6.1-sol-flex-mode",
    "gpt-6.1-terra",
    "gpt-6.1-terra-fast-mode",
    "gpt-6-astra",
    "gpt-6-astra-fast-mode",
    "gpt-6-astra-flex-mode",
    "gpt-6-sol",
    "gpt-6-luna",
    "gpt-5.6-sol",
    "gpt-5.6-sol-fast-mode",
    "gpt-5.6-sol-flex-mode",
    "gpt-5.6-terra",
    "gpt-5.6-terra-fast-mode",
    "gpt-5.6-terra-flex-mode",
    "gpt-5.6-luna",
    "gpt-5.6-luna-fast-mode",
    "gpt-5.6-luna-flex-mode",
    "gpt-5.5",
    "gpt-5.5-fast-mode",
    "gpt-5.5-flex-mode",
    "gpt-5.4",
    "gpt-5.4-fast-mode",
    "gpt-5.4-flex-mode",
    "gpt-5.4-mini",
    "gpt-5.4-mini-fast-mode",
    "gpt-5.4-mini-flex-mode",
    "gpt-5.4-nano",
    "gpt-5.4-nano-flex-mode",
    "gpt-5.4-pro",
    "gpt-5.4-pro-flex-mode",
    "gpt-5.3-codex",
    "gpt-5.3-codex-fast-mode",
    "gpt-5.2",
    "gpt-5.2-fast-mode",
    "gpt-5.2-flex-mode",
    "gpt-5.2-pro",
    "gpt-4.1",
    "gpt-4.1-fast-mode",
    "gpt-4o",
    "gpt-4o-fast-mode",
    "gpt-4o-mini",
    "gpt-4o-mini-fast-mode",
    "jev",
    "qwen3.8-max",
    "deepseek-v4.1-flash-1214",
    "deepseek-v4.1-flash-1017",
    "deepseek-v4.1-flash",
    "deepseek-v4-pro-0813",
    "deepseek-v4-flash-0731",
    "minimax-m3.1-flash",
    "minimax-m2.5",
    "kimi-k3.1-pro",
    "kimi-k3",
    "kimi-k2.6",
    "ministral-3-14b-instruct",
    "nvidia-nemotron-3.5-super-vl",
    "beam",
    "inkling-2-small",
    "glm-5.3",
    "glm-5.3-flash",
    "glm-5.2",
]

CAPTURE_PRICES = {
    "claude-fable-5.2": (8.0, 40.0, 0.2),
    "claude-fable-5.2-fast-mode": (16.0, 80.0, 0.4),
    "claude-fable-5.1": (10.0, 50.0, 0.25),
    "claude-fable-5": (10.0, 50.0, 1.0),
    "claude-haiku-5.5": (0.1, 0.5, 0.01),
    "claude-haiku-4.5": (1.0, 5.0, 0.1),
    "claude-opus-5.6": (4.0, 20.0, 0.4),
    "claude-opus-5.6-fast-mode": (8.0, 40.0, 0.8),
    "claude-opus-5.5": (4.0, 20.0, 0.2),
    "claude-opus-5.5-fast-mode": (8.0, 40.0, 0.4),
    "claude-opus-5": (5.0, 25.0, 0.5),
    "claude-opus-5-fast-mode": (10.0, 50.0, 1.0),
    "claude-opus-4.8": (5.0, 25.0, 0.5),
    "claude-opus-4.7": (5.0, 25.0, 0.5),
    "claude-opus-4.6": (5.0, 25.0, 0.5),
    "claude-opus-4.5": (5.0, 25.0, 0.5),
    "claude-sonnet-5.6": (2.0, 10.0, 0.2),
    "claude-sonnet-5.5": (2.0, 10.0, 0.1),
    "claude-sonnet-5": (2.0, 10.0, 0.2),
    "claude-sonnet-4.6": (3.0, 15.0, 0.3),
    "gpt-oss-120b": (0.1, 0.7, None),
    "gpt-6.3-astra": (8.0, 40.0, 0.4),
    "gpt-6.3-astra-fast-mode": (16.0, 80.0, 0.8),
    "gpt-6.2-astra": (8.0, 40.0, 0.4),
    "gpt-6.2-astra-fast-mode": (16.0, 80.0, 0.8),
    "gpt-6.2-sol": (2.0, 10.0, 0.1),
    "gpt-6.2-sol-fast-mode": (4.0, 20.0, 0.2),
    "gpt-6.1-sol": (2.0, 10.0, 0.1),
    "gpt-6.1-sol-fast-mode": (4.0, 20.0, 0.2),
    "gpt-6.1-sol-flex-mode": (1.0, 5.0, 0.05),
    "gpt-6.1-terra": (1.0, 5.0, 0.05),
    "gpt-6.1-terra-fast-mode": (2.0, 10.0, 0.1),
    "gpt-6-astra": (10.0, 50.0, 1.0),
    "gpt-6-astra-fast-mode": (20.0, 100.0, 2.0),
    "gpt-6-astra-flex-mode": (5.0, 25.0, 0.5),
    "gpt-6-sol": (2.0, 10.0, 0.2),
    "gpt-6-luna": (0.1, 0.5, 0.01),
    "gpt-5.6-sol": (5.0, 30.0, 0.5),
    "gpt-5.6-sol-fast-mode": (10.0, 60.0, 1.0),
    "gpt-5.6-sol-flex-mode": (2.5, 15.0, 0.25),
    "gpt-5.6-terra": (2.0, 12.0, 0.2),
    "gpt-5.6-terra-fast-mode": (4.0, 24.0, 0.4),
    "gpt-5.6-terra-flex-mode": (1.0, 6.0, 0.1),
    "gpt-5.6-luna": (0.2, 1.2, 0.02),
    "gpt-5.6-luna-fast-mode": (0.4, 2.4, 0.04),
    "gpt-5.6-luna-flex-mode": (0.1, 0.6, 0.01),
    "gpt-5.5": (5.0, 30.0, 0.5),
    "gpt-5.5-fast-mode": (12.5, 75.0, 1.25),
    "gpt-5.5-flex-mode": (2.5, 15.0, 0.25),
    "gpt-5.4": (2.5, 15.0, 0.25),
    "gpt-5.4-fast-mode": (5.0, 30.0, 0.5),
    "gpt-5.4-flex-mode": (1.25, 7.5, 0.13),
    "gpt-5.4-mini": (0.75, 4.5, 0.075),
    "gpt-5.4-mini-fast-mode": (1.5, 9.0, 0.15),
    "gpt-5.4-mini-flex-mode": (0.375, 2.25, 0.0375),
    "gpt-5.4-nano": (0.2, 1.25, 0.02),
    "gpt-5.4-nano-flex-mode": (0.1, 0.625, 0.01),
    "gpt-5.4-pro": (30.0, 180.0, None),
    "gpt-5.4-pro-flex-mode": (15.0, 90.0, None),
    "gpt-5.3-codex": (1.75, 14.0, 0.175),
    "gpt-5.3-codex-fast-mode": (3.5, 28.0, 0.35),
    "gpt-5.2": (1.75, 14.0, 0.175),
    "gpt-5.2-fast-mode": (3.5, 28.0, 0.35),
    "gpt-5.2-flex-mode": (0.875, 7.0, 0.0875),
    "gpt-5.2-pro": (21.0, 168.0, None),
    "gpt-4.1": (2.0, 8.0, 0.5),
    "gpt-4.1-fast-mode": (3.5, 14.0, 0.875),
    "gpt-4o": (2.5, 10.0, 1.25),
    "gpt-4o-fast-mode": (4.25, 17.0, 2.125),
    "gpt-4o-mini": (0.15, 0.6, 0.075),
    "gpt-4o-mini-fast-mode": (0.25, 1.0, 0.125),
    "jev": (0.042, 0.0, None),
    "qwen3.8-max": (2.0, 6.0, 0.2),
    "deepseek-v4.1-flash-1214": (0.24, 0.96, 0.0048),
    "deepseek-v4.1-flash-1017": (0.3, 1.2, 0.006),
    "deepseek-v4.1-flash": (0.3, 1.2, 0.006),
    "deepseek-v4-pro-0813": (1.32, 3.96, 0.044),
    "deepseek-v4-flash-0731": (0.14, 0.28, 0.028),
    "minimax-m3.1-flash": (0.15, 0.6, 0.015),
    "minimax-m2.5": (0.3, 1.2, 0.06),
    "kimi-k3.1-pro": (2.0, 10.0, 0.2),
    "kimi-k3": (3.0, 15.0, 0.3),
    "kimi-k2.6": (0.95, 4.0, 0.19),
    "ministral-3-14b-instruct": (0.2, 0.2, 0.04),
    "nvidia-nemotron-3.5-super-vl": (0.3, 0.65, 0.06),
    "beam": (0.4, 1.2, 0.04),
    "inkling-2-small": (0.3, 1.0, 0.03),
    "glm-5.3": (1.4, 4.4, 0.26),
    "glm-5.3-flash": (0.15, 0.5, 0.03),
    "glm-5.2": (1.4, 4.4, 0.21),
}

CAPTURE_TIERS = {
    "claude-haiku-5.5": ((100000, 0.5, 2.5, 0.05),),
    "gpt-6.3-astra": ((272000, 16.0, 60.0, 0.8),),
    "gpt-6.2-astra": ((272000, 16.0, 60.0, 0.8),),
    "gpt-6.2-sol": ((272000, 4.0, 15.0, 0.2),),
    "gpt-6.1-sol": ((272000, 4.0, 15.0, 0.2),),
    "gpt-6.1-terra": ((272000, 2.0, 7.5, 0.1),),
    "gpt-6-astra": ((272000, 20.0, 75.0, 2.0),),
    "gpt-6-sol": ((272000, 4.0, 15.0, 0.4),),
    "gpt-6-luna": ((272000, 0.2, 0.75, 0.02),),
    "gpt-5.6-sol": ((272000, 10.0, 45.0, 1.0),),
    "gpt-5.6-terra": ((272000, 4.0, 18.0, 0.4),),
    "gpt-5.6-luna": ((272000, 0.4, 1.8, 0.04),),
    "gpt-5.5": ((272000, 10.0, 45.0, 1.0),),
    "gpt-5.4": ((272000, 5.0, 22.5, 0.5),),
    "gpt-5.4-pro": ((272000, 60.0, 270.0, None),),
}

FIXTURE_PRICES = {
    "claude-fable-5.1": (10.0, 50.0, 0.25),
    "claude-fable-5": (10.0, 50.0, 1.0),
    "claude-haiku-4.5": (1.0, 5.0, 0.1),
    "claude-opus-5": (5.0, 25.0, 0.5),
    "claude-opus-5-fast-mode": (10.0, 50.0, 1.0),
    "claude-opus-4.8": (5.0, 25.0, 0.5),
    "claude-opus-4.8-fast-mode": (10.0, 50.0, 1.0),
    "claude-opus-4.7": (5.0, 25.0, 0.5),
    "claude-opus-4.6": (5.0, 25.0, 0.5),
    "claude-opus-4.5": (5.0, 25.0, 0.5),
    "claude-sonnet-5": (2.0, 10.0, 0.2),
    "claude-sonnet-4.6": (3.0, 15.0, 0.3),
    "claude-sonnet-4.5": (3.0, 15.0, 0.3),
    "trinity-large": (0.25, 0.9, 0.06),
    "gpt-oss-120b": (0.055, 0.385, None),
    "gpt-oss-20b": (0.05, 0.45, None),
    "gpt-6-astra": (10.0, 50.0, 1.0),
    "gpt-6-astra-fast-mode": (20.0, 100.0, 2.0),
    "gpt-6-astra-flex-mode": (5.0, 25.0, 0.5),
    "gpt-5.6-sol": (4.0, 20.0, 0.4),
    "gpt-5.6-sol-fast-mode": (8.0, 40.0, 0.8),
    "gpt-5.6-sol-flex-mode": (2.0, 10.0, 0.2),
    "gpt-5.6-terra": (2.0, 12.0, 0.2),
    "gpt-5.6-terra-fast-mode": (4.0, 24.0, 0.4),
    "gpt-5.6-terra-flex-mode": (1.0, 6.0, 0.1),
    "gpt-5.6-luna": (0.2, 1.2, 0.02),
    "gpt-5.6-luna-fast-mode": (0.4, 2.4, 0.04),
    "gpt-5.6-luna-flex-mode": (0.1, 0.6, 0.01),
    "gpt-5.5": (5.0, 30.0, 0.5),
    "gpt-5.5-fast-mode": (12.5, 75.0, 1.25),
    "gpt-5.5-flex-mode": (2.5, 15.0, 0.25),
    "gpt-5.4": (2.5, 15.0, 0.25),
    "gpt-5.4-fast-mode": (5.0, 30.0, 0.5),
    "gpt-5.4-flex-mode": (1.25, 7.5, 0.13),
    "gpt-5.4-mini": (0.75, 4.5, 0.075),
    "gpt-5.4-mini-fast-mode": (1.5, 9.0, 0.15),
    "gpt-5.4-mini-flex-mode": (0.375, 2.25, 0.0375),
    "gpt-5.4-nano": (0.2, 1.25, 0.02),
    "gpt-5.4-nano-flex-mode": (0.1, 0.625, 0.01),
    "gpt-5.4-pro": (30.0, 180.0, None),
    "gpt-5.4-pro-flex-mode": (15.0, 90.0, None),
    "gpt-5.3-codex": (1.75, 14.0, 0.175),
    "gpt-5.3-codex-fast-mode": (3.5, 28.0, 0.35),
    "gpt-5.2": (1.75, 14.0, 0.175),
    "gpt-5.2-fast-mode": (3.5, 28.0, 0.35),
    "gpt-5.2-flex-mode": (0.875, 7.0, 0.0875),
    "gpt-5.2-pro": (21.0, 168.0, None),
    "gpt-5": (1.25, 10.0, 0.125),
    "gpt-5-fast-mode": (2.5, 20.0, 0.25),
    "gpt-5-flex-mode": (0.625, 5.0, 0.0625),
    "gpt-5-mini": (0.25, 2.0, 0.025),
    "gpt-5-mini-fast-mode": (0.45, 3.6, 0.045),
    "gpt-5-mini-flex-mode": (0.125, 1.0, 0.0125),
    "gpt-5-nano": (0.05, 0.4, 0.005),
    "gpt-5-nano-flex-mode": (0.025, 0.2, 0.0025),
    "gpt-4.1": (2.0, 8.0, 0.5),
    "gpt-4.1-fast-mode": (3.5, 14.0, 0.875),
    "gpt-4o": (2.5, 10.0, 1.25),
    "gpt-4o-fast-mode": (4.25, 17.0, 2.125),
    "gpt-4o-mini": (0.15, 0.6, 0.075),
    "gpt-4o-mini-fast-mode": (0.25, 1.0, 0.125),
    "o1": (15.0, 60.0, 7.5),
    "o3": (2.0, 8.0, 0.5),
    "o3-fast-mode": (3.5, 14.0, 0.875),
    "o3-flex-mode": (1.0, 4.0, 0.25),
    "o3-mini": (1.1, 4.4, 0.55),
    "qwen3.8-max": (2.0, 6.0, 0.2),
    "qwen-3.5-397b-a17b": (0.55, 3.5, 0.111),
    "deepseek-v4.1-flash": (0.3, 1.2, 0.006),
    "deepseek-v4-pro-0813": (1.32, 3.96, 0.044),
    "deepseek-v4-flash-0731": (0.08, 0.252, 0.0252),
    "deepseek-v4-pro": (0.87, 1.74, 0.174),
    "deepseek-v4-flash": (0.0679, 0.168, 0.0168),
    "deepseek-v3.2": (0.25, 0.8, 0.075),
    "gemma-4": (0.18, 0.5, 0.036),
    "minimax-m2.5": (0.3, 1.2, 0.06),
    "kimi-k3": (2.55, 12.95, 0.285),
    "kimi-k2.6": (0.95, 4.0, 0.19),
    "llama-4-maverick-17b-128e-instruct": (0.25, 0.87, None),
    "ministral-3-14b-instruct": (0.2, 0.2, None),
    "nemotron-3-ultra": (0.9, 1.7, None),
    "nemotron-nano-3-omni": (0.5, 0.9, None),
    "nemotron-nano-12b-v2-vl": (0.2, 0.6, None),
    "mimo-v2.5-pro": (0.4, 1.5, 0.08),
    "glm-5.3": (0.95, 3.4, 0.2),
    "glm-5.3-flash": (0.15, 0.5, 0.03),
    "glm-5.2": (0.7, 2.2, 0.105),
}

FIXTURE_TIERS = {
    "claude-sonnet-4.5": ((200000, 6.0, 22.5, None),),
    "gpt-6-astra": ((272000, 20.0, 75.0, 2.0),),
    "gpt-5.6-sol": ((272000, 8.0, 30.0, 0.8),),
    "gpt-5.6-terra": ((272000, 4.0, 18.0, 0.4),),
    "gpt-5.6-luna": ((272000, 0.4, 1.8, 0.04),),
    "gpt-5.5": ((272000, 10.0, 45.0, 1.0),),
    "gpt-5.4": ((272000, 5.0, 22.5, 0.5),),
    "gpt-5.4-pro": ((272000, 60.0, 270.0, None),),
}


def test_detect_capture_discounted_model_once(monkeypatch):
    monkeypatch.setattr(detector, "fetch_soup", lambda url: load_capture())
    ids = detector.detect(cfg())
    assert ids.count("deepseek-v4.1-flash-1214") == 1
    assert all("list-price" not in model_id for model_id in ids)
    assert all("discounted-price" not in model_id for model_id in ids)


@pytest.mark.parametrize("reverse_rows", [False, True])
def test_scrape_capture_discounted_price_any_row_order(monkeypatch, reverse_rows):
    soup = load_capture()
    if reverse_rows:
        soup = reverse_discount_rows(soup)
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: soup)
    pricing = scraper.scrape(cfg(), "deepseek-v4.1-flash-1214")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(0.24 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(0.96 / 1e6)
    assert pricing.cache_read_cost_per_token == pytest.approx(0.0048 / 1e6)


def test_capture_detects_and_scrapes_pinned_models(monkeypatch):
    monkeypatch.setattr(detector, "fetch_soup", lambda url: load_capture())
    assert detector.detect(cfg()) == CAPTURE_EXPECTED_IDS
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: load_capture())
    prices = {}
    tiers = {}
    for model_id in CAPTURE_EXPECTED_IDS:
        pricing = scraper.scrape(cfg(), model_id)
        assert pricing is not None
        rates, window_rates = pricing_outcome(pricing)
        prices[model_id] = rates
        if window_rates:
            tiers[model_id] = window_rates
    assert prices == CAPTURE_PRICES
    assert tiers == CAPTURE_TIERS


def test_fixture_detects_and_scrapes_pinned_models(monkeypatch):
    monkeypatch.setattr(detector, "fetch_soup", lambda url: load_soup())
    assert detector.detect(cfg()) == EXPECTED_IDS
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: load_soup())
    prices = {}
    tiers = {}
    for model_id in EXPECTED_IDS:
        pricing = scraper.scrape(cfg(), model_id)
        assert pricing is not None
        rates, window_rates = pricing_outcome(pricing)
        prices[model_id] = rates
        if window_rates:
            tiers[model_id] = window_rates
    assert prices == FIXTURE_PRICES
    assert tiers == FIXTURE_TIERS


def test_discounted_price_kind_beside_any_mode(monkeypatch):
    body = (
        PRICE_HEADER
        + list_price_row("Fast Mode", "All prompts", ("0.40", "1.60", "0.02"))
        + discounted_price_row("Fast Mode", "All prompts", ("0.32", "1.28", "0.016"))
    )
    soup = matrix_page(body=body)
    monkeypatch.setattr(detector, "fetch_soup", lambda url: soup)
    assert detector.detect(cfg()) == ["kimi-k3-fast-mode"]
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: soup)
    pricing = scraper.scrape(cfg(), "kimi-k3-fast-mode")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(0.32 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(1.28 / 1e6)
    assert pricing.cache_read_cost_per_token == pytest.approx(0.016 / 1e6)


def test_list_price_row_without_discounted_row_raises(monkeypatch):
    body = PRICE_HEADER + list_price_row("Fast Mode", "All prompts", ("0.40", "1.60", "0.02"))
    soup = matrix_page(body=body)
    monkeypatch.setattr(detector, "fetch_soup", lambda url: soup)
    with pytest.raises(FetchError, match="kimi-k3-fast-mode"):
        detector.detect(cfg())
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: soup)
    with pytest.raises(FetchError, match="kimi-k3-fast-mode") as excinfo:
        scraper.scrape(cfg(), "kimi-k3-fast-mode")
    assert "no discounted price row" in str(excinfo.value)


def test_standard_list_price_row_without_discounted_row_raises(monkeypatch):
    body = PRICE_HEADER + list_price_row("Standard", "All prompts", ("0.30", "1.20", "0.006"))
    soup = matrix_page(body=body)
    monkeypatch.setattr(detector, "fetch_soup", lambda url: soup)
    with pytest.raises(FetchError, match="no discounted price row") as excinfo:
        detector.detect(cfg())
    assert "kimi-k3" in str(excinfo.value)
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: soup)
    with pytest.raises(FetchError, match="no discounted price row") as excinfo:
        scraper.scrape(cfg(), "kimi-k3")
    assert "kimi-k3" in str(excinfo.value)


def test_list_price_row_with_unpaired_prompt_length_raises(monkeypatch):
    body = (
        PRICE_HEADER
        + list_price_row("Standard", "All prompts", ("0.30", "1.20", "0.006"))
        + discounted_price_row("Standard", "All prompts", ("0.24", "0.96", "0.0048"))
        + list_price_row("Standard", "> 272K tokens", ("0.60", "2.40", "0.012"))
    )
    soup = matrix_page(body=body)
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: soup)
    with pytest.raises(FetchError, match="no discounted price row") as excinfo:
        scraper.scrape(cfg(), "kimi-k3")
    assert "kimi-k3" in str(excinfo.value)


def test_unknown_price_kind_after_comma_raises(monkeypatch):
    body = PRICE_HEADER + rate_row(
        "Standard, promo price", "All prompts", "$3.00", "$15.00", "$0.30"
    )
    soup = matrix_page(body=body)
    monkeypatch.setattr(detector, "fetch_soup", lambda url: soup)
    with pytest.raises(FetchError, match="Standard, promo price") as excinfo:
        detector.detect(cfg())
    assert "kimi-k3" in str(excinfo.value)
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: soup)
    with pytest.raises(FetchError, match="Standard, promo price"):
        scraper.scrape(cfg(), "kimi-k3")


@pytest.mark.parametrize("tag", ["del", "s", "strike"])
@pytest.mark.parametrize("mode", ["Standard", "Standard, discounted price"])
def test_struck_rate_cell_without_list_price_label_raises(monkeypatch, tag, mode):
    body = PRICE_HEADER + rate_row(
        mode,
        "All prompts",
        f"<{tag}>$0.30</{tag}>",
        f"<{tag}>$1.20</{tag}>",
        f"<{tag}>$0.006</{tag}>",
    )
    soup = matrix_page(body=body)
    monkeypatch.setattr(detector, "fetch_soup", lambda url: soup)
    with pytest.raises(FetchError, match="kimi-k3"):
        detector.detect(cfg())
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: soup)
    with pytest.raises(FetchError, match="kimi-k3"):
        scraper.scrape(cfg(), "kimi-k3")


@pytest.mark.parametrize(
    "mode",
    [
        "Standard\N{FULLWIDTH COMMA}list price",
        "Standard\N{FULLWIDTH COMMA}discounted price",
        "Standard; list price",
    ],
)
def test_price_kind_without_ascii_comma_raises(monkeypatch, mode):
    body = PRICE_HEADER + rate_row(mode, "All prompts", "$0.30", "$1.20", "$0.006")
    soup = matrix_page(body=body)
    monkeypatch.setattr(detector, "fetch_soup", lambda url: soup)
    with pytest.raises(FetchError) as excinfo:
        detector.detect(cfg())
    assert "kimi-k3" in str(excinfo.value)
    assert mode in str(excinfo.value)
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: soup)
    with pytest.raises(FetchError) as excinfo:
        scraper.scrape(cfg(), "kimi-k3")
    assert "kimi-k3" in str(excinfo.value)
    assert mode in str(excinfo.value)


def test_unpaired_list_price_row_with_blank_mode_slug_names_model(monkeypatch):
    body = PRICE_HEADER + list_price_row("\N{CHECK MARK}", "All prompts", ("0.30", "1.20", "0.006"))
    soup = matrix_page(body=body)
    monkeypatch.setattr(detector, "fetch_soup", lambda url: soup)
    with pytest.raises(FetchError, match="no discounted price row") as excinfo:
        detector.detect(cfg())
    assert "kimi-k3" in str(excinfo.value)
    assert "kimi-k3-" not in str(excinfo.value)


def test_discounted_long_context_rows_emit_discounted_window_rates(monkeypatch):
    body = (
        PRICE_HEADER
        + list_price_row("Standard", "All prompts", ("0.30", "1.20", "0.006"))
        + discounted_price_row("Standard", "All prompts", ("0.24", "0.96", "0.0048"))
        + list_price_row("Standard", "> 272K tokens", ("0.60", "2.40", "0.012"))
        + discounted_price_row("Standard", "> 272K tokens", ("0.48", "1.92", "0.0096"))
    )
    soup = matrix_page(body=body)
    monkeypatch.setattr(scraper, "fetch_soup", lambda url: soup)
    pricing = scraper.scrape(cfg(), "kimi-k3")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(0.24 / 1e6)
    assert pricing.output_cost_per_token == pytest.approx(0.96 / 1e6)
    assert pricing.cache_read_cost_per_token == pytest.approx(0.0048 / 1e6)
    assert pricing.window_rates == (
        {
            "min_tokens": 272_000,
            "input_mtok": 0.48,
            "output_mtok": 1.92,
            "cache_read_mtok": 0.0096,
        },
    )


def test_module_docstrings_describe_discounted_models():
    detector_doc = detector.__doc__ or ""
    scraper_doc = scraper.__doc__ or ""
    for doc in (detector_doc, scraper_doc):
        assert "list price" in doc
        assert "discounted price" in doc
    assert "two rows" in detector_doc
    assert "discounted price row is read" in scraper_doc
