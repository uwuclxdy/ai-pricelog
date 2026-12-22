"""mistral_page detector and scraper tests.

the live-page tests serve two captures of 2026-12-22: models-2026-12-22.html
(https://docs.mistral.ai/models) and pricing-2026-12-22.html
(https://docs.mistral.ai/inference/pricing). each was committed with every
whole <script>, <style> and <svg> element dropped (none is read by the
detector or scraper); no other byte changed. pricing.html is the earlier
capture that pins the old per-section layout and glued dollar cells.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from ai_pricelog import web
from ai_pricelog.config import ProviderCfg
from ai_pricelog.detectors import mistral_page
from ai_pricelog.pricing import Pricing
from ai_pricelog.scrapers import mistral_page as mistral_scraper
from ai_pricelog.validate import load_schema_keys

VERSION = load_schema_keys(Path(__file__).resolve().parents[1]).version

FIXTURES = Path(__file__).parent / "fixtures" / "mistral_page"
MODELS_URL = "https://docs.mistral.ai/models"
PRICING_URL = "https://docs.mistral.ai/inference/pricing"

# the detector emits the raw page slugs, models-page order first; the pricing
# page adds nothing not already listed. the scraper's dedup_keys maps a slug
# to the stored spellings (compacted dated tails, dropped ministral
# generation segments).
EXPECTED_IDS = [
    "mistral-multimodal-embed",
    "codestral-embed-25-05",
    "mistral-crash-dynamics-0-1",
    "zai-glm-5-3",
    "zai-glm-5-3-flash",
    "zai-glm-5-4",
    "magistral-medium",
    "magistral-small",
    "ministral-3",
    "ministral-3-14b-25-12",
    "ministral-3-3b-25-12",
    "ministral-3-8b-25-12",
    "mistral-7b",
    "mistral-embed-23-12",
    "mistral-large-4-0",
    "mistral-moderation-26-03",
    "mistral-small-4-0-26-03",
    "ocr-3-25-12",
    "ocr-4-1",
    "timestral",
    "timestral-1-0-123m",
    "timestral-1-0-209m",
    "timestral-1-0-28m",
    "timestral-1-0-5m",
    "voxtral-small-25-07",
    "voxtral-mini-tts-3-1",
    "voxtral-mini-transcribe-3-1",
    "mistral-5-nano",
    "mistral-5-flash",
    "deepseek-v4-flash-1017",
    "mistral-next",
    "voxtral-mini-transcribe-3-0",
    "voxtral-mini-transcribe-realtime-3-1",
    "voxtral-mini-transcribe-realtime-3-0",
    "voxtral-small-transcribe-3-1",
    "voxtral-small-transcribe-3-0",
    "voxtral-mini-tts-3-0",
    "shieldstral-1-0",
    "mathstral-7b-0-1",
    "codestral-25-08",
    "mistral-large-3-25-12",
    "voxtral-mini-transcribe-26-02",
    "voxtral-mini-transcribe-realtime-26-02",
    "voxtral-tts-26-03",
    "mistral-medium-3-5-26-04",
    "ocr-4-0",
    "leanstral-1-5",
    "zai-glm-5-2",
    "mistral-nemo-12b-24-07",
    "mistral-medium-3-25-05",
    "mistral-medium-3-1-25-08",
    "magistral-medium-1-2-25-09",
    "devstral-2-25-12",
    "leanstral-26-03",
    "mistral-small-3-2-25-06",
    "magistral-small-1-2-25-09",
    "mistral-moderation-24-11",
    "mistral-small-creative-25-12",
    "pixtral-large-24-11",
    "mistral-large-2-1-24-11",
    "ocr-2-25-05",
    "devstral-medium-1-0-25-07",
    "devstral-small-1-1-25-07",
    "voxtral-mini-25-07",
    "voxtral-mini-transcribe-25-07",
    "devstral-small-2-25-12",
    "pixtral-12b-24-09",
    "ministral-3b-24-1",
    "ministral-8b-24-1",
    "ocr-25-03",
    "mistral-small-2-0-24-09",
    "codestral-25-01",
    "mistral-small-3-0-25-01",
    "mistral-small-3-1-25-03",
    "devstral-small-1-0-25-05",
    "magistral-medium-1-0-25-06",
    "magistral-small-1-0-25-06",
    "magistral-medium-1-1-25-07",
    "magistral-small-1-1-25-07",
    "mistral-saba-25-02",
    "codestral-mamba-7b-0-1",
    "codestral-24-05",
    "mistral-7b-0-1",
    "mixtral-8x7b-0-1",
    "mistral-medium-1-0-23-12",
    "mistral-7b-0-2",
    "mistral-small-1-0-24-02",
    "mistral-large-1-0-24-02",
    "mixtral-8x22b-0-1-0-3",
    "mistral-7b-0-3",
    "mistral-large-2-0-24-07",
]

# the priced set: the pricing-page slugs in page order. the models index
# still lists older models (devstral-2-25-12, magistral-medium-1-0-25-06,
# ministral-3b-24-1), which the priced set must exclude for absence.
PRICED_IDS = [
    "mistral-multimodal-embed",
    "codestral-embed-25-05",
    "mistral-crash-dynamics-0-1",
    "zai-glm-5-3",
    "zai-glm-5-3-flash",
    "zai-glm-5-4",
    "magistral-medium",
    "magistral-small",
    "ministral-3",
    "ministral-3-14b-25-12",
    "ministral-3-3b-25-12",
    "ministral-3-8b-25-12",
    "mistral-7b",
    "mistral-embed-23-12",
    "mistral-large-4-0",
    "mistral-moderation-26-03",
    "mistral-small-4-0-26-03",
    "ocr-3-25-12",
    "ocr-4-1",
    "timestral",
    "timestral-1-0-123m",
    "timestral-1-0-209m",
    "timestral-1-0-28m",
    "timestral-1-0-5m",
    "voxtral-small-25-07",
    "mistral-5-nano",
    "mistral-5-flash",
    "deepseek-v4-flash-1017",
    "voxtral-mini-transcribe-3-1",
    "voxtral-mini-transcribe-3-0",
    "voxtral-mini-transcribe-realtime-3-1",
    "voxtral-mini-transcribe-realtime-3-0",
    "voxtral-small-transcribe-3-1",
    "voxtral-small-transcribe-3-0",
    "voxtral-mini-tts-3-1",
    "voxtral-mini-tts-3-0",
]

# every token-priced row of the capture's ``Prices /M Tokens`` sections
# (the generalist table's 14 rows): (input, output, cache-read) per 1M tokens;
# None = the cached input cell is ``-``. the embedding table's two rows carry
# input only (output ``-``) and stay unpriced.
TOKEN_PRICED = {
    "mistral-5-nano": (0.105, 0.3, 0.0125),
    "mistral-5-flash": (0.21, 0.6, 0.025),
    "zai-glm-5-4": (1.4, 4.4, 0.18),
    "zai-glm-5-3-flash": (0.15, 0.5, 0.03),
    "deepseek-v4-flash-1017": (0.3, 1.2, 0.007),
    "zai-glm-5-3": (1.4, 4.4, 0.14),
    "mistral-small-4-0-26-03": (0.15, 0.6, None),
    "mistral-large-4-0": (0.7, 2.1, 0.07),
    "ministral-3-14b-25-12": (0.2, 0.2, None),
    "ministral-3-8b-25-12": (0.15, 0.15, None),
    "ministral-3-3b-25-12": (0.1, 0.1, None),
    "mistral-7b": (0.25, 0.25, None),
    "magistral-small": (0.5, 1.5, None),
    "magistral-medium": (2.0, 5.0, None),
}


def make_cfg() -> ProviderCfg:
    return ProviderCfg(
        key="mistral",
        provider="Mistral",
        detector="mistral_page",
        detector_url=MODELS_URL,
        scraper="mistral_page",
        scraper_url=PRICING_URL,
    )


def serve(monkeypatch: pytest.MonkeyPatch, module, pages: dict[str, str]) -> None:
    """serve one html per url; an unserved url fails the test loudly."""
    soups = {url: BeautifulSoup(html, "html.parser") for url, html in pages.items()}

    def fetch(url: str) -> BeautifulSoup:
        if url not in soups:
            raise AssertionError(f"unscripted fetch for {url}")
        return soups[url]

    monkeypatch.setattr(module, "fetch_soup", fetch)


@pytest.fixture
def live_pages(monkeypatch: pytest.MonkeyPatch) -> None:
    serve(
        monkeypatch,
        mistral_page,
        {
            MODELS_URL: (FIXTURES / "models-2026-12-22.html").read_text(encoding="utf-8"),
            PRICING_URL: (FIXTURES / "pricing-2026-12-22.html").read_text(encoding="utf-8"),
        },
    )


@pytest.fixture
def live_pricing(monkeypatch: pytest.MonkeyPatch) -> None:
    serve(
        monkeypatch,
        mistral_scraper,
        {PRICING_URL: (FIXTURES / "pricing.html").read_text(encoding="utf-8")},
    )


@pytest.fixture
def capture_pricing(monkeypatch: pytest.MonkeyPatch) -> None:
    serve(
        monkeypatch,
        mistral_scraper,
        {PRICING_URL: (FIXTURES / "pricing-2026-12-22.html").read_text(encoding="utf-8")},
    )


def test_provider_config_points_at_the_models_page():
    from ai_pricelog import config

    root = Path(__file__).resolve().parents[1]
    providers = config.load_providers(root / "providers.toml")
    mistral = next(p for p in providers if p.key == "mistral")
    assert mistral.detector == "mistral_page"
    assert mistral.detector_url == MODELS_URL
    assert mistral.scraper == "mistral_page"
    assert mistral.scraper_url == PRICING_URL


def test_detect_lists_every_slug_in_page_order(live_pages):
    assert mistral_page.detect(make_cfg()) == EXPECTED_IDS


def test_detect_includes_priced_models_missing_from_models_index(monkeypatch):
    # the models index under-lists; the pricing page carries the priced set
    serve(
        monkeypatch,
        mistral_page,
        {
            MODELS_URL: '<html><body><a href="/models/legacy-only">legacy</a></body></html>',
            PRICING_URL: (FIXTURES / "pricing-2026-12-22.html").read_text(encoding="utf-8"),
        },
    )
    ids = mistral_page.detect(make_cfg())
    assert ids[0] == "legacy-only"
    for priced in ("mistral-5-nano", "zai-glm-5-3", "magistral-small", "ministral-3-14b-25-12"):
        assert priced in ids


def test_detect_emits_raw_slugs(monkeypatch):
    serve(
        monkeypatch,
        mistral_page,
        {
            MODELS_URL: (
                '<html><body><a href="/models/codestral-25-08">c</a>'
                '<a href="/models/ministral-3-14b-25-12">m</a>'
                '<a href="/models/ocr-4-1">o</a></body></html>'
            ),
            PRICING_URL: '<html><body><a href="/models/codestral-25-08">c</a></body></html>',
        },
    )
    assert mistral_page.detect(make_cfg()) == [
        "codestral-25-08",
        "ministral-3-14b-25-12",
        "ocr-4-1",
    ]


def test_detect_priced_lists_only_pricing_slugs(live_pages):
    priced = mistral_page.detect_priced(make_cfg())
    assert priced == PRICED_IDS
    # the models index still lists older models; the priced set excludes them
    for models_only in (
        "devstral-2-25-12",
        "magistral-medium-1-0-25-06",
        "ministral-3b-24-1",
        "mistral-large-3-25-12",
        "codestral-25-08",
    ):
        assert models_only not in priced


def test_detect_priced_raises_when_no_model_links(monkeypatch):
    html = '<html><body><a href="/api">api</a></body></html>'
    serve(monkeypatch, mistral_page, {PRICING_URL: html})
    with pytest.raises(web.FetchError, match="no model links"):
        mistral_page.detect_priced(make_cfg())


def test_detect_raises_when_no_model_links(monkeypatch):
    html = '<html><body><a href="/api">api</a></body></html>'
    serve(monkeypatch, mistral_page, {MODELS_URL: html, PRICING_URL: html})
    with pytest.raises(web.FetchError, match="no model links"):
        mistral_page.detect(make_cfg())


def test_detect_raises_when_pricing_page_has_no_model_links(monkeypatch):
    serve(
        monkeypatch,
        mistral_page,
        {
            MODELS_URL: '<html><body><a href="/models/aaa">A</a></body></html>',
            PRICING_URL: '<html><body><a href="/api">api</a></body></html>',
        },
    )
    with pytest.raises(web.FetchError, match="no model links"):
        mistral_page.detect(make_cfg())


def test_detect_propagates_fetch_error(monkeypatch):
    def boom(url: str) -> BeautifulSoup:
        raise web.FetchError("boom")

    monkeypatch.setattr(mistral_page, "fetch_soup", boom)
    with pytest.raises(web.FetchError, match="boom"):
        mistral_page.detect(make_cfg())


def test_scrape_flagship_prices(live_pricing):
    cfg = make_cfg()
    # 0.05 lands 1 ulp off the round decimal, hence approx
    assert mistral_scraper.scrape(cfg, "mistral-large-3-25-12") == Pricing(
        5e-7, 1.5e-6, "chat", 0, pytest.approx(5e-8, rel=1e-12)
    )
    assert mistral_scraper.scrape(cfg, "mistral-medium-3-5-26-04") == Pricing(
        1.5e-6, 7.5e-6, "chat", 0, 1.5e-7
    )
    assert mistral_scraper.scrape(cfg, "mistral-small-4-0-26-03") == Pricing(
        1.5e-7, 6e-7, "chat", 0, 1.5e-8
    )


def test_scrape_ministral_prices(live_pricing):
    cfg = make_cfg()
    # 0.2 and 0.1 cents per 1M land 1 ulp off the round decimal, hence approx
    assert mistral_scraper.scrape(cfg, "ministral-3-14b-25-12") == Pricing(
        pytest.approx(2e-7, rel=1e-12), pytest.approx(2e-7, rel=1e-12), "chat", 0, 2e-8
    )
    assert mistral_scraper.scrape(cfg, "ministral-3-3b-25-12") == Pricing(
        pytest.approx(1e-7, rel=1e-12), pytest.approx(1e-7, rel=1e-12), "chat", 0, 1e-8
    )


@pytest.mark.parametrize(("model_id", "expected"), TOKEN_PRICED.items(), ids=TOKEN_PRICED.keys())
def test_scrape_capture_prices_every_token_priced_row(capture_pricing, model_id, expected):
    input_rate, output_rate, cache_rate = expected
    assert mistral_scraper.scrape(make_cfg(), model_id) == Pricing(
        pytest.approx(input_rate / 1e6, rel=1e-12),
        pytest.approx(output_rate / 1e6, rel=1e-12),
        "chat",
        0,
        None if cache_rate is None else pytest.approx(cache_rate / 1e6, rel=1e-12),
    )


def test_scrape_capture_leaves_rows_without_a_complete_token_rate_unpriced(capture_pricing):
    cfg = make_cfg()
    # embedding rows carry input only (output "-")
    assert mistral_scraper.scrape(cfg, "codestral-embed-25-05") is None
    assert mistral_scraper.scrape(cfg, "mistral-embed-23-12") is None
    # "Prices as marked" groups: per-page, per-minute and per-character cells
    for model_id in (
        "ocr-4-1",
        "ocr-3-25-12",
        "voxtral-mini-transcribe-3-1",
        "voxtral-small-25-07",
        "voxtral-mini-tts-3-1",
    ):
        assert mistral_scraper.scrape(cfg, model_id) is None
    # moderation and time-series groups carry no price-unit line
    assert mistral_scraper.scrape(cfg, "mistral-moderation-26-03") is None
    assert mistral_scraper.scrape(cfg, "timestral-1-0-5m") is None
    # listed on the models page, absent from the pricing tables
    assert mistral_scraper.scrape(cfg, "mistral-large-3-25-12") is None


_LARGE_3_ROW_ANCHOR = 'href="/models/mistral-large-3-25-12"'


def _pricing_with_row(row: str) -> str:
    """the pricing fixture with `row` inserted before the Large 3 row."""
    text = (FIXTURES / "pricing.html").read_text(encoding="utf-8")
    assert text.count(_LARGE_3_ROW_ANCHOR) == 1
    start = text.rfind("<tr", 0, text.find(_LARGE_3_ROW_ANCHOR))
    return text[:start] + row + text[start:]


def _split_dollar_markup(html: str) -> str:
    """the capture's split dollar markup: `$` and its number in separate nodes."""
    return re.sub(r"\$(?=[0-9])", "$<!-- -->", html)


@pytest.mark.parametrize("split", [False, True], ids=["glued-dollar", "split-dollar"])
def test_scrape_sale_markup_reads_the_rate_in_force(monkeypatch, split):
    # the live Large 4 row (captured 2026-10-18) writes every rate cell as
    # <del>Original price: $1.36</del><ins>Sale price: $0.68</ins>; the
    # charged rate is the sale one, and the row used to scrape as unpriced
    row = (FIXTURES / "large-4-sale-row.html").read_text(encoding="utf-8")
    if split:
        row = _split_dollar_markup(row)
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(row)})
    assert mistral_scraper.scrape(make_cfg(), "mistral-large-4-0") == Pricing(
        input_cost_per_token=pytest.approx(0.68e-6, rel=1e-12),
        output_cost_per_token=pytest.approx(2.09e-6, rel=1e-12),
        mode="chat",
        cache_read_cost_per_token=pytest.approx(0.07e-6, rel=1e-12),
    )


@pytest.mark.parametrize("split", [False, True], ids=["glued-dollar", "split-dollar"])
def test_scrape_two_amounts_without_sale_markup_stay_unpriced(monkeypatch, split):
    # only sale markup names which of two amounts is in force; a bare
    # two-amount cell reads no single rate, as before
    row = (FIXTURES / "large-4-sale-row.html").read_text(encoding="utf-8")
    bare = row.replace("<del", "<span").replace("</del>", "</span>")
    bare = bare.replace("<ins", "<span").replace("</ins>", "</span>")
    assert "<del" not in bare and "<ins" not in bare
    if split:
        bare = _split_dollar_markup(bare)
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(bare)})
    assert mistral_scraper.scrape(make_cfg(), "mistral-large-4-0") is None


def _large_4_row(input_cell: str, cached: str = "$0.07", output: str = "$2.09") -> str:
    return (
        "<tr><td><a href='/models/mistral-large-4-0'>Mistral Large 4</a></td>"
        f"<td>{input_cell}</td><td>{cached}</td><td>{output}</td></tr>"
    )


@pytest.mark.parametrize(
    ("input_cell", "expected"),
    [
        ("<del>$8 /1000 Pages</del><ins>$4 /1000 Pages</ins>", None),
        ("<del>$0.10</del><ins>Sale price: Free</ins>", 0.0),
        ("<del>$1,36</del><ins>$0.68</ins>", 0.68e-6),
        ("<del>$1.36</del><ins>Sale price:&nbsp;$0.68</ins>", 0.68e-6),
        ("<del>$1.36</del><ins>Sale price:\xa0$0.68</ins>", 0.68e-6),
        ("<del>$1.36</del><ins>Sale price:\t$0.68</ins>", 0.68e-6),
        ("<del>$1.36</del><ins>Sale price:\n$0.68</ins>", 0.68e-6),
        ("<del>$0.10</del><ins>$0.10 Free</ins>", None),
        ("<del>$0.10</del><ins>was $0.10, now Free</ins>", None),
        ("<del>$1.36</del><ins><ins>$0.68</ins></ins>", 0.68e-6),
        ("<ins>Sale price: $0.68</ins>", None),
        ("<del>$1.36</del><ins>per page $4</ins>", None),
        ("<del>$1.36</del><ins>per&nbsp;page&nbsp;$4</ins>", None),
        ("<del>$1.36</del><ins>Free&nbsp;$0.10</ins>", None),
        ("<del>$1.36</del><ins>Sale price $0.68</ins>", None),
        ("<del>$1.36</del><ins>Sale:$0.68</ins>", 0.68e-6),
        ("<del>$1.36</del><ins>Sale:​$0.68</ins>", 0.68e-6),
    ],
    ids=[
        "non-token-unit-on-sale",
        "free-on-sale",
        "malformed-struck-rate-stays-priced",
        "nbsp-entity-before-rate",
        "nbsp-char-before-rate",
        "tab-before-rate",
        "newline-before-rate",
        "amount-then-free",
        "amount-then-now-free",
        "ins-nested-in-ins",
        "ins-without-del",
        "words-before-the-rate",
        "nbsp-words-before-the-rate",
        "free-then-amount",
        "label-without-colon",
        "colon-glued-label",
        "zwsp-glued-label",
    ],
)
@pytest.mark.parametrize("split", [False, True], ids=["glued-dollar", "split-dollar"])
def test_scrape_sale_cell_follows_the_bare_cell_rule_on_its_rate(
    monkeypatch, input_cell, expected, split
):
    # the sale's rate in force follows the same rule as a bare cell: a
    # non-token unit stays unpriced, Free is a zero rate only when the rate
    # in force names no amount; a rate is taken only after a colon-ended
    # label (a colon or U+200B splits the label from the rate), a nested
    # <ins> is one rate, and an <ins> with no <del> beside it is no sale
    if split:
        input_cell = _split_dollar_markup(input_cell)
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(_large_4_row(input_cell))})
    pricing = mistral_scraper.scrape(make_cfg(), "mistral-large-4-0")
    if expected is None:
        assert pricing is None
    else:
        assert pricing is not None
        assert pricing.input_cost_per_token == pytest.approx(expected, rel=1e-12, abs=0)


@pytest.mark.parametrize(
    "input_cell",
    [
        "<del>$1.36</del><ins>$0.68</ins><ins>$0.50</ins>",
        "<del>$1.36</del><ins>Sale price: $0.68 ＄0.5</ins>",
        "<del>$1.36</del><ins>$0.68 $0.50</ins>",
        "<del>$1.36</del><ins>Sale price: $0,68</ins>",
        "<span><del>$1.36</del><ins>$0.68</ins></span> $0.50 batch",
        "<span><del>$1.36</del><ins>$0.68</ins></span> ＄0.50 batch",
        "<span><del>$1.36</del><ins>$0.68</ins></span> $0,50 batch",
        "<del>$1.36<del>$0.50</del></del><ins>$0.68</ins> $0.50",
    ],
    ids=[
        "two-ins-elements",
        "second-dollar-spelling",
        "two-amounts-in-ins",
        "malformed-amount",
        "third-amount-outside-sale-markup",
        "unreadable-third-amount-outside-sale-markup",
        "comma-decimal-third-amount-outside-sale-markup",
        "nested-del-masking-a-surplus",
    ],
)
@pytest.mark.parametrize("split", [False, True], ids=["glued-dollar", "split-dollar"])
def test_scrape_sale_cell_without_one_readable_rate_raises(monkeypatch, input_cell, split):
    # a sale that names no single rate in force fails loud
    if split:
        input_cell = _split_dollar_markup(input_cell)
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(_large_4_row(input_cell))})
    with pytest.raises(web.FetchError) as excinfo:
        mistral_scraper.scrape(make_cfg(), "mistral-large-4-0")
    assert str(excinfo.value).startswith("unreadable rate ")


@pytest.mark.parametrize("split", [False, True], ids=["glued-dollar", "split-dollar"])
def test_scrape_sale_cell_inside_an_ins_wrapped_row_reads_its_own_ins(monkeypatch, split):
    # an <ins> around the whole row is no part of the cell's sale markup
    cell = "<del>$1.36</del><ins>$0.68</ins>"
    if split:
        cell = _split_dollar_markup(cell)
    row = "<ins>" + _large_4_row(cell) + "</ins>"
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(row)})
    pricing = mistral_scraper.scrape(make_cfg(), "mistral-large-4-0")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(0.68e-6, rel=1e-12, abs=0)


@pytest.mark.parametrize(
    "input_cell",
    [
        "<del>$ 1.36</del><ins>$ 0.6</ins>8",
        "<del>$ 1.36</del><ins>$ 0.68</ins> <span>/1000 Pages</span>",
        "<del>$ 1.36</del><ins>$ 0.0035</ins> <span>/Min</span>",
        "<del>$ 1.36</del><ins>$ 13</ins> /M Chars",
        "<del>$ 1.36</del><ins>$ 0.68</ins> 0.50",
        "<del>$ 1.36</del><ins>$ 0.68</ins> $",
        "<del>$ 1.36</del><ins>$ 0.68</ins> <span>Sale</span>",
    ],
    ids=[
        "number-continues",
        "per-page-unit-outside",
        "per-minute-unit-outside",
        "per-character-unit-outside",
        "second-bare-number",
        "lone-dollar-sign",
        "plain-text-outside",
    ],
)
def test_scrape_split_sale_cell_with_outside_text_raises(monkeypatch, input_cell):
    # a split-dollar sale prices only when nothing stands outside its
    # <del>/<ins> texts
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(_large_4_row(input_cell))})
    with pytest.raises(web.FetchError) as excinfo:
        mistral_scraper.scrape(make_cfg(), "mistral-large-4-0")
    assert str(excinfo.value).startswith("unreadable rate ")


@pytest.mark.parametrize("column", ["input_cell", "cached", "output"])
@pytest.mark.parametrize(
    "label",
    [
        "Per 1000 Pages: ",
        "per page: ",
        "/Min: ",
        "0.50: ",
        "1:",
        "$: ",
        "$ : ",
        "$\N{ZERO WIDTH SPACE}",
    ],
)
def test_scrape_split_sale_cell_with_an_unknown_label_raises(monkeypatch, label, column):
    # the text before the separator can hold a unit or a second number, so a
    # split-dollar sale prices only behind the page's own sale label
    cells = {"input_cell": "$ 0.68", column: f"<del>$ 1.36</del><ins>{label}$ 0.68</ins>"}
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(_large_4_row(**cells))})
    with pytest.raises(web.FetchError) as excinfo:
        mistral_scraper.scrape(make_cfg(), "mistral-large-4-0")
    assert str(excinfo.value).startswith("unreadable rate ")


@pytest.mark.parametrize("label", ["Sale price: ", "Sale: ", "Sale:\N{ZERO WIDTH SPACE}", ""])
def test_scrape_split_sale_cell_behind_the_sale_label_prices(monkeypatch, label):
    cell = f"<del>$ 1.36</del><ins>{label}$ 0.68</ins>"
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(_large_4_row(cell))})
    pricing = mistral_scraper.scrape(make_cfg(), "mistral-large-4-0")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(0.68e-6, rel=1e-12, abs=0)


@pytest.mark.parametrize("column", ["cached", "output"])
def test_scrape_split_sale_outside_text_raises_in_every_price_column(monkeypatch, column):
    cells = {"input_cell": "$ 0.68", column: "<del>$ 1.36</del><ins>$ 0.6</ins>8"}
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(_large_4_row(**cells))})
    with pytest.raises(web.FetchError) as excinfo:
        mistral_scraper.scrape(make_cfg(), "mistral-large-4-0")
    assert str(excinfo.value).startswith("unreadable rate ")


@pytest.mark.parametrize(
    "input_cell",
    [
        "<del>$ 1.36</del><ins>$ 0.68</ins>",
        "<del>$ 1.36</del>\n<ins>$ 0.68</ins>",
    ],
    ids=["no-outside-text", "whitespace-outside"],
)
def test_scrape_split_sale_cell_without_outside_text_prices(monkeypatch, input_cell):
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(_large_4_row(input_cell))})
    assert mistral_scraper.scrape(make_cfg(), "mistral-large-4-0") == Pricing(
        input_cost_per_token=pytest.approx(0.68e-6, rel=1e-12),
        output_cost_per_token=pytest.approx(2.09e-6, rel=1e-12),
        mode="chat",
        cache_read_cost_per_token=pytest.approx(0.07e-6, rel=1e-12),
    )


@pytest.mark.parametrize(
    ("input_cell", "expected"),
    [
        ("<del>$1.36</del><ins>$0.6</ins>8", 0.6e-6),
        ("<del>$1.36</del><ins>$0.68</ins> <span>/1000 Pages</span>", 0.68e-6),
        ("<del>$1.36</del><ins>$0.0035</ins> <span>/Min</span>", 0.0035e-6),
        ("<del>$1.36</del><ins>$13</ins> /M Chars", 13e-6),
        ("<del>$1.36</del><ins>$0.68</ins> 0.50", 0.68e-6),
        ("<del>$1.36</del><ins>$0.68</ins> $", 0.68e-6),
        ("<del>$1.36</del><ins>$0.68</ins> <span>Sale</span>", 0.68e-6),
    ],
    ids=[
        "number-continues",
        "per-page-unit-outside",
        "per-minute-unit-outside",
        "per-character-unit-outside",
        "second-bare-number",
        "lone-dollar-sign",
        "plain-text-outside",
    ],
)
def test_scrape_glued_sale_markup_keeps_its_rate_when_outside_text_has_no_dollar_amount(
    monkeypatch, input_cell, expected
):
    # a glued-dollar sale ignores outside text without a dollar amount, as
    # before the split-dollar join
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(_large_4_row(input_cell))})
    pricing = mistral_scraper.scrape(make_cfg(), "mistral-large-4-0")
    assert pricing is not None
    assert pricing.input_cost_per_token == pytest.approx(expected, rel=1e-12, abs=0)


@pytest.mark.parametrize(
    "input_cell",
    [
        "$<!-- -->0.68<!-- -->",
        "<span>$</span><span>0.68</span>",
        "$ 0.68",
    ],
    ids=["separate-text-nodes", "separate-elements", "space-separated"],
)
def test_scrape_split_dollar_cell_prices_as_the_joined_amount(monkeypatch, input_cell):
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(_large_4_row(input_cell))})
    assert mistral_scraper.scrape(make_cfg(), "mistral-large-4-0") == Pricing(
        input_cost_per_token=pytest.approx(0.68e-6, rel=1e-12),
        output_cost_per_token=pytest.approx(2.09e-6, rel=1e-12),
        mode="chat",
        cache_read_cost_per_token=pytest.approx(0.07e-6, rel=1e-12),
    )


@pytest.mark.parametrize(
    ("input_cell", "raises"),
    [
        ("$<!-- -->0.68<!-- --> $<!-- -->0.50", False),
        ("$<!-- -->$<!-- -->0.68", False),
        ("$<!-- -->0.68<!-- --> $", True),
        ("$<!-- -->0.<!-- -->68", False),
        ("<span>$</span><span>0.6</span><span>8</span>", False),
        ("$<!-- -->0.6<span>8</span>", False),
    ],
    ids=[
        "second-amount-stays-unpriced",
        "second-dollar-before-number-stays-unpriced",
        "second-dollar-after-number-raises",
        "number-split-at-dot-stays-unpriced",
        "number-split-across-elements-stays-unpriced",
        "number-split-trailing-digit-stays-unpriced",
    ],
)
def test_scrape_cell_with_a_second_amount_dollar_or_split_number_never_prices_one_part(
    monkeypatch, input_cell, raises
):
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(_large_4_row(input_cell))})
    if raises:
        with pytest.raises(web.FetchError) as excinfo:
            mistral_scraper.scrape(make_cfg(), "mistral-large-4-0")
        assert str(excinfo.value).startswith("unreadable rate ")
    else:
        assert mistral_scraper.scrape(make_cfg(), "mistral-large-4-0") is None


@pytest.mark.parametrize(
    "unit_cell",
    [
        "$<!-- -->4<!-- --> <span>/1000 Pages</span>",
        "$<!-- -->0.0035<!-- --> <span>/Min</span>",
        "$<!-- -->13<!-- --> <span>/M Chars</span>",
    ],
    ids=["per-page", "per-minute", "per-character"],
)
def test_scrape_non_token_unit_cells_stay_unpriced_in_split_markup(monkeypatch, unit_cell):
    serve(monkeypatch, mistral_scraper, {PRICING_URL: _pricing_with_row(_large_4_row(unit_cell))})
    assert mistral_scraper.scrape(make_cfg(), "mistral-large-4-0") is None
    serve(
        monkeypatch,
        mistral_scraper,
        {PRICING_URL: _pricing_with_row(_large_4_row("$0.68", cached=unit_cell))},
    )
    pricing = mistral_scraper.scrape(make_cfg(), "mistral-large-4-0")
    assert pricing is not None
    assert pricing.cache_read_cost_per_token is None
    serve(
        monkeypatch,
        mistral_scraper,
        {PRICING_URL: _pricing_with_row(_large_4_row("$0.68", output=unit_cell))},
    )
    assert mistral_scraper.scrape(make_cfg(), "mistral-large-4-0") is None


def test_scrape_token_priced_tables_beyond_flagship(live_pricing):
    cfg = make_cfg()
    assert mistral_scraper.scrape(cfg, "zai-glm-5-2") == Pricing(1.4e-6, 4.4e-6, "chat", 0, 1.4e-7)
    assert mistral_scraper.scrape(cfg, "codestral-25-08") == Pricing(
        3e-7, pytest.approx(9e-7, rel=1e-12), "chat", 0, 3e-8
    )


def test_scrape_free_cells_in_a_token_table_price_zero(monkeypatch):
    # free is a price: a token-section row whose cells read "Free" scrapes
    # as a 0.0 pair, never None
    html = (
        "<section><p>Prices /M Tokens</p><table>"
        "<tr><th>Model</th><th>Input</th><th>Cached input</th><th>Output</th></tr>"
        "<tr><td><a href='/models/free-model'>Free Model</a></td>"
        "<td>Free</td><td>Free</td><td>Free</td></tr>"
        "</table></section>"
    )
    serve(monkeypatch, mistral_scraper, {PRICING_URL: html})
    assert mistral_scraper.scrape(make_cfg(), "free-model") == Pricing(0.0, 0.0, "chat", 0, 0.0)


def test_scrape_ignores_a_model_row_nested_in_a_cell(monkeypatch):
    # a rate table nested inside a cell is not a row of the token table
    html = (
        "<html><body><section><p>Prices /M Tokens</p><table>"
        "<tr><th>Model</th><th>Input</th><th>Cached input</th><th>Output</th></tr>"
        "<tr><td><a href='/models/outer'>Outer</a></td><td>$1</td><td>$0.1</td>"
        "<td><table><tr><td><a href='/models/nested'>Nested</a></td>"
        "<td>$9</td><td>$9</td><td>$9</td></tr></table></td></tr>"
        "</table></section></body></html>"
    )
    serve(monkeypatch, mistral_scraper, {PRICING_URL: html})
    assert mistral_scraper.scrape(make_cfg(), "nested") is None


def test_scrape_accepts_stored_spellings(live_pricing):
    # the detector emits raw slugs; scrape still matches the stored spellings
    # through dedup_keys
    cfg = make_cfg()
    assert mistral_scraper.scrape(cfg, "codestral-2508") == Pricing(
        3e-7, pytest.approx(9e-7, rel=1e-12), "chat", 0, 3e-8
    )
    assert mistral_scraper.scrape(cfg, "ministral-14b-2512") == Pricing(
        pytest.approx(2e-7, rel=1e-12), pytest.approx(2e-7, rel=1e-12), "chat", 0, 2e-8
    )
    assert mistral_scraper.scrape(cfg, "mistral-large-2512") == Pricing(
        5e-7, 1.5e-6, "chat", 0, pytest.approx(5e-8, rel=1e-12)
    )


def test_scrape_cache_read_row_mtok(live_pricing):
    # the domain-knowledge pin: zai-glm-5-2 cache reads cost $0.14 per 1M
    from ai_pricelog import store

    cfg = make_cfg()
    pricing = mistral_scraper.scrape(cfg, "zai-glm-5-2")
    assert pricing is not None
    row = store.build_row(cfg.key, "zai-glm-5-2", pricing, "2026-08-26", cfg.scraper_url, VERSION)
    assert row["rates"]["cache_read"] == 0.14


def test_scrape_non_token_units_return_none(live_pricing):
    cfg = make_cfg()
    assert mistral_scraper.scrape(cfg, "ocr-4-1") is None
    assert mistral_scraper.scrape(cfg, "voxtral-mini-transcribe-26-02") is None
    assert mistral_scraper.scrape(cfg, "voxtral-tts-26-03") is None


def test_scrape_as_marked_section_free_rows_return_none(live_pricing):
    # these "Free" rows sit in the as-marked sections (specialized, labs),
    # which are never per-token priced; the rows stay out for the unit
    # reason, not the zero reason
    cfg = make_cfg()
    assert mistral_scraper.scrape(cfg, "mistral-moderation-26-03") is None
    assert mistral_scraper.scrape(cfg, "leanstral-1-5") is None


def test_scrape_missing_output_return_none(live_pricing):
    assert mistral_scraper.scrape(make_cfg(), "codestral-embed-25-05") is None


def test_scrape_model_absent_from_pricing_return_none(live_pricing):
    # on the models page but has no pricing row
    assert mistral_scraper.scrape(make_cfg(), "mistral-7b-0-3") is None


def test_scrape_propagates_fetch_error(monkeypatch):
    def boom(url: str) -> BeautifulSoup:
        raise web.FetchError("boom")

    monkeypatch.setattr(mistral_scraper, "fetch_soup", boom)
    with pytest.raises(web.FetchError, match="boom"):
        mistral_scraper.scrape(make_cfg(), "mistral-large-3-25-12")


def test_scrape_raises_when_no_token_table(monkeypatch):
    html = (
        "<html><body><section><p>Prices as marked</p><table>"
        "<tr><th>Model</th><th>Input</th><th>Cached input</th><th>Output</th></tr>"
        "</table></section></body></html>"
    )
    serve(monkeypatch, mistral_scraper, {PRICING_URL: html})
    with pytest.raises(web.FetchError, match="no per-token pricing tables"):
        mistral_scraper.scrape(make_cfg(), "mistral-large-3-25-12")


def test_scrape_markerless_group_never_inherits_an_earlier_token_line(monkeypatch):
    # one outer section holds a token group then a marker-less group with the
    # same four-column header; the heading bounds the token line
    html = (
        "<html><body><section>"
        "<h2>Tokens</h2><p>Prices /M Tokens</p><table>"
        "<tr><th>Model</th><th>Input</th><th>Cached input</th><th>Output</th></tr>"
        "<tr><td><a href='/models/one'>One</a></td><td>$1</td><td>$0.1</td><td>$2</td></tr>"
        "</table>"
        "<h2>Other</h2><table>"
        "<tr><th>Model</th><th>Input</th><th>Cached input</th><th>Output</th></tr>"
        "<tr><td><a href='/models/two'>Two</a></td><td>$1</td><td>$0.1</td><td>$2</td></tr>"
        "</table>"
        "</section></body></html>"
    )
    serve(monkeypatch, mistral_scraper, {PRICING_URL: html})
    cfg = make_cfg()
    assert mistral_scraper.scrape(cfg, "one") == Pricing(
        1e-6, 2e-6, "chat", 0, pytest.approx(1e-7, rel=1e-12)
    )
    assert mistral_scraper.scrape(cfg, "two") is None


def test_scrape_as_marked_table_never_inherits_an_earlier_token_line(monkeypatch):
    # no heading sits between the token group and the as-marked line: the
    # as-marked line still stops the earlier token line pricing its table
    html = (
        "<html><body><section>"
        "<h2>Tokens</h2><p>Prices /M Tokens</p><table>"
        "<tr><th>Model</th><th>Input</th><th>Cached input</th><th>Output</th></tr>"
        "<tr><td><a href='/models/one'>One</a></td><td>$1</td><td>$0.1</td><td>$2</td></tr>"
        "</table>"
        "<p>Prices as marked</p><table>"
        "<tr><th>Model</th><th>Input</th><th>Cached input</th><th>Output</th></tr>"
        "<tr><td><a href='/models/two'>Two</a></td><td>$1</td><td>$0.1</td><td>$2</td></tr>"
        "</table>"
        "</section></body></html>"
    )
    serve(monkeypatch, mistral_scraper, {PRICING_URL: html})
    cfg = make_cfg()
    assert mistral_scraper.scrape(cfg, "one") == Pricing(
        1e-6, 2e-6, "chat", 0, pytest.approx(1e-7, rel=1e-12)
    )
    assert mistral_scraper.scrape(cfg, "two") is None


def test_scrape_raises_on_header_mismatch(monkeypatch):
    html = (
        "<html><body><section><p>Prices /M Tokens</p><table>"
        "<tr><th>Model</th><th>Input</th></tr>"
        "</table></section></body></html>"
    )
    serve(monkeypatch, mistral_scraper, {PRICING_URL: html})
    with pytest.raises(web.FetchError, match="no per-token pricing tables"):
        mistral_scraper.scrape(make_cfg(), "mistral-large-3-25-12")


def test_scrape_matches_row_by_exact_slug(monkeypatch):
    html = (
        "<html><body><section><p>Prices /M Tokens</p><table>"
        "<tr><th>Model</th><th>Input</th><th>Cached input</th><th>Output</th></tr>"
        '<tr><td><a href="/models/aaa">A</a></td><td>Free</td><td>Free</td><td>Free</td></tr>'
        '<tr><td><a href="/models/bbb">B</a></td><td>$1</td><td>$0.1</td><td>$2</td></tr>'
        '<tr><td><a href="/models/ccc">C</a></td><td>$4 /1000 Pages</td>'
        "<td>$0.4 /1000 Pages</td><td>$8 /1000 Pages</td></tr>"
        '<tr><td><a href="/models/ddd">D</a></td><td>$1</td><td>Free</td><td>$2</td></tr>'
        "</table></section></body></html>"
    )
    serve(monkeypatch, mistral_scraper, {PRICING_URL: html})
    cfg = make_cfg()
    # 0.1 lands 1 ulp off the round decimal, hence approx
    assert mistral_scraper.scrape(cfg, "bbb") == Pricing(
        1e-6, 2e-6, "chat", 0, pytest.approx(1e-7, rel=1e-12)
    )
    # free is a price: a Free row inside a token section scrapes as a 0.0
    # pair, never None
    assert mistral_scraper.scrape(cfg, "aaa") == Pricing(0.0, 0.0, "chat", 0, 0.0)
    # unit-priced row inside a token section: the cell regex must reject it
    assert mistral_scraper.scrape(cfg, "ccc") is None
    # a Free cached cell is a zero cache-read rate
    assert mistral_scraper.scrape(cfg, "ddd") == Pricing(1e-6, 2e-6, "chat", 0, 0.0)


def test_dedup_keys_compaction():
    from ai_pricelog.scrapers.mistral_page import dedup_keys

    # page slug -> the stored spellings, measured 2026-08-19
    cases = {
        "codestral-25-08": ["codestral-2508"],
        "codestral-25-01": ["codestral-2501"],
        "mistral-medium-3-5-26-04": ["mistral-medium-2604"],
        "mistral-small-4-0-26-03": ["mistral-small-2603"],
        "mistral-large-3-25-12": ["mistral-large-2512"],
        "mistral-large-2-1-24-11": ["mistral-large-2411"],
        "mistral-large-2-0-24-07": ["mistral-large-2407"],
        "pixtral-large-24-11": ["pixtral-large-2411"],
        "devstral-2-25-12": ["devstral-2512"],
        "magistral-medium-1-1-25-07": ["magistral-medium-2507"],
        "ministral-3-14b-25-12": ["ministral-3-14b-2512", "ministral-14b-2512"],
        "ministral-3-3b-25-12": ["ministral-3-3b-2512", "ministral-3b-2512"],
    }
    for slug, tracked in cases.items():
        assert dedup_keys(slug) == tracked, slug


def test_dedup_keys_unchanged_spellings_return_nothing():
    from ai_pricelog.scrapers.mistral_page import dedup_keys

    for slug in ("codestral-2508", "mistral-medium-3-5", "mistral-7b-0-3", "ocr-4-0"):
        assert dedup_keys(slug) == [], slug
