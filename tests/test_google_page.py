"""the google scraper's surface contract over the AI Studio markdown twin.

the watched surface is https://aistudio.google.com/docs/pricing.md. the live
fixture `fixtures/google_page/pricing.md` is the capture of 2026-12-22; it
holds no `<script>`, `<style>` or `<svg>` elements, so nothing was dropped.
this file pins the scraper's per-id rates and error paths against that
fixture, plus the detector's lead-in link guard; the detector's id list lives
in test_google_md_page.py.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from ai_pricelog.config import ProviderCfg
from ai_pricelog.detectors import google_page as detector
from ai_pricelog.pricing import Pricing
from ai_pricelog.scrapers import google_page as scraper
from ai_pricelog.web import FetchError

PAGE_URL = "https://aistudio.google.com/docs/pricing.md"
FIXTURE = Path(__file__).parent / "fixtures" / "google_page" / "pricing.md"

PRO_LONG_TIER = (
    {
        "min_tokens": 200_000,
        "input_mtok": 4.0,
        "output_mtok": 18.0,
        "cache_read_mtok": 0.4,
    },
)


def cfg() -> ProviderCfg:
    return ProviderCfg(
        key="google",
        provider="Google",
        detector="google_page",
        detector_url=PAGE_URL,
        scraper="google_page",
        scraper_url=PAGE_URL,
    )


def pricing(
    input_mtok: float,
    output_mtok: float,
    cache_mtok: float | None = None,
    *,
    max_tokens_in: int = 0,
    window_rates: tuple[dict[str, object], ...] = (),
) -> Pricing:
    return Pricing(
        input_cost_per_token=input_mtok / 1e6,
        output_cost_per_token=output_mtok / 1e6,
        mode="chat",
        max_tokens_in=max_tokens_in,
        cache_read_cost_per_token=cache_mtok / 1e6 if cache_mtok is not None else None,
        window_rates=window_rates,
    )


# every detected id of the capture, in page order, with its Standard-tier
# pricing (None where the page names no usable rate)
EXPECTED_PRICING: dict[str, Pricing | None] = {
    "gemini-4-carbon": pricing(4.0, 20.0, 0.20),
    "gemini-4-neon": pricing(3.0, 15.0, 0.15, max_tokens_in=1_000_000),
    "gemini-helium": pricing(1.5, 7.5, 0.075, max_tokens_in=1_000_000),
    "gemini-4-hydrogen": pricing(1.5, 7.5, 0.075, max_tokens_in=1_000_000),
    "gemini-live-1": pricing(0.75, 4.5, 0.0375),
    "gemini-4-live": pricing(0.75, 4.5),
    "gemini-4-live-translate": pricing(3.5, 21.0),
    "gemini-transcribe-1": pricing(1.25, 7.5),
    "gemini-transcribe-live-1": pricing(2.5, 15.0),
    "gemini-3.8-flash": pricing(0.75, 3.75, 0.075),
    "gemini-3.6-flash": pricing(0.75, 3.75, 0.075),
    "gemini-3.5-transcribe": pricing(2.0, 12.0),
    "gemini-3.5-transcribe-live": pricing(3.5, 21.0),
    "gemini-3.5-flash-lite": pricing(0.3, 2.5, 0.03),
    "genie-4": pricing(1.5, 9.0),
    "gemini-omni-1.2-flash": pricing(1.5, 9.0),
    "gemini-3.8-live": pricing(0.75, 4.5),
    "gemini-3.8-live-extended-thinking": pricing(0.75, 4.5),
    "gemini-3.1-flash-live-preview": pricing(0.75, 4.5),
    "gemini-3.5-live-translate-preview": pricing(3.5, 21.0),
    "gemini-3.1-flash-lite": pricing(0.25, 1.5, 0.025),
    "gemini-3.1-pro-preview": pricing(2.0, 12.0, 0.2, window_rates=PRO_LONG_TIER),
    "gemini-3.1-pro-preview-customtools": pricing(2.0, 12.0, 0.2, window_rates=PRO_LONG_TIER),
    "gemini-nano-banana-3": pricing(1.5, 7.5),
    "gemini-nano-banana-2.1": pricing(1.5, 7.5),
    "gemini-3.1-flash-image": pricing(0.5, 3.0),
    "gemini-3.1-flash-lite-image": pricing(0.25, 1.5),
    "gemini-3.8-flash-tts": pricing(0.5, 9.0),
    "gemini-3.8-flash-lite-tts": pricing(0.5, 6.0),
    "gemini-3.1-flash-tts-preview": pricing(1.0, 20.0),
    "gemini-3-flash-preview": pricing(0.5, 3.0, 0.05),
    "gemini-3-pro-image": pricing(2.0, 12.0),
    "gemini-2.5-flash-lite": pricing(0.1, 0.4, 0.01),
    "gemini-2.5-flash-native-audio-preview-12-2025": pricing(0.5, 2.0),
    "gemini-2.5-flash-image": None,
    "gemini-2.5-flash-preview-tts": pricing(0.5, 10.0),
    "gemini-2.5-pro-preview-tts": pricing(1.0, 20.0),
    "gemini-decision-2": None,
    "gemini-decision-1": None,
    "gemini-embedding-2": pricing(0.2, 0.0),
    "gemini-embedding-001": pricing(0.15, 0.0),
    "gemini-robotics-er-2-preview": pricing(1.0, 5.0, 0.1),
    "gemini-robotics-er-2-streaming-preview": pricing(1.0, 5.0),
    "gemma-4": None,
}


@pytest.fixture
def live_page(monkeypatch: pytest.MonkeyPatch) -> None:
    """Serve the fixture bytes through the pair's text fetcher."""
    text = FIXTURE.read_text(encoding="utf-8")
    monkeypatch.setattr(scraper, "fetch_text", lambda url: text)
    monkeypatch.setattr(detector, "fetch_text", lambda url: text)


def synthetic_page(section_body: str) -> str:
    return f"# Gemini Developer API pricing\n\n## Model {{#gemini-x}}\n\n{section_body}\n"


def cell(tag: str, text: str) -> str:
    return f"<{tag}>\n\n{text}\n\n</{tag}>"


def price_table(
    rows: list[str],
    header: tuple[str, ...] = ("Feature", "Free Tier", "Paid Tier, per 1M tokens in USD"),
) -> str:
    head = "\n".join(cell("th", name) for name in header)
    body = "\n".join(f"<tr>\n{row}\n</tr>" for row in rows)
    return f"<table>\n<thead>\n<tr>\n{head}\n</tr>\n</thead>\n<tbody>\n{body}\n</tbody>\n</table>"


def row(label: str, value: str, free: str = "Not available") -> str:
    return "\n".join((cell("th", label), cell("th", free), cell("th", value)))


def test_expected_pricing_covers_every_detected_id(live_page):
    assert list(EXPECTED_PRICING) == detector.detect(cfg())


@pytest.mark.parametrize("model_id", list(EXPECTED_PRICING))
def test_scrape_on_the_live_capture_pins_each_detected_id(live_page, model_id):
    assert model_id in detector.detect(cfg())
    assert scraper.scrape(cfg(), model_id) == EXPECTED_PRICING[model_id]


def test_scrape_gemini_3_1_pro_preview_long_context_override(live_page):
    # the "> 200k tokens" tier is the second amount in every cell; it emits
    # one min_tokens override at 200k carrying the long-tier per-1M rates
    assert scraper.scrape(cfg(), "gemini-3.1-pro-preview") == pricing(
        2.0, 12.0, 0.2, window_rates=PRO_LONG_TIER
    )


def test_scrape_customtools_second_slug_same_section(live_page):
    # the 3.1 Pro Preview section spells two ids; both resolve to the
    # section's Standard rates
    base = scraper.scrape(cfg(), "gemini-3.1-pro-preview")
    customtools = scraper.scrape(cfg(), "gemini-3.1-pro-preview-customtools")
    assert base is not None
    assert base == customtools


def test_scrape_image_model_output_takes_the_first_amount(live_page):
    # the image models' output cell leads with the text rate; the image and
    # per-image amounts that follow are not the output rate
    assert scraper.scrape(cfg(), "gemini-nano-banana-2.1") == pricing(1.5, 7.5)


def test_scrape_embedding_sections_price_input_only(live_page):
    # embeddings bill input tokens only: output rate 0 (litellm convention);
    # the embedding-2 input rate is the Text row, never the Image/Audio/Video
    # per-unit rows
    assert scraper.scrape(cfg(), "gemini-embedding-2") == pricing(0.2, 0.0)
    assert scraper.scrape(cfg(), "gemini-embedding-001") == pricing(0.15, 0.0)


def test_scrape_matches_link_text_not_heading_anchor(live_page):
    # the native-audio section's link text spells the api id; its heading
    # anchor is the shorter page slug and resolves nothing
    assert scraper.scrape(cfg(), "gemini-2.5-flash-native-audio") is None
    assert scraper.scrape(cfg(), "gemini-2.5-flash-native-audio-preview-12-2025") == pricing(
        0.5, 2.0
    )


def test_scrape_per_image_output_returns_none(live_page):
    # the 2.5 Flash Image output cell reads "$0.039 per image*": a per-image
    # unit, not a per-token output rate
    assert "gemini-2.5-flash-image" in detector.detect(cfg())
    assert scraper.scrape(cfg(), "gemini-2.5-flash-image") is None


def test_scrape_no_caching_row_leaves_cache_read_unset(live_page):
    # the transcribe section carries no caching row
    assert scraper.scrape(cfg(), "gemini-3.5-transcribe") == pricing(2.0, 12.0)


def test_scrape_cells_with_no_amount_return_none(live_page):
    # gemma-4's paid cells read "Not available"; the decision models' output
    # cell reads "Not applicable (0 output tokens)" while their input price is
    # $0.10, so the output rate is unpriced and the scrape returns None
    detected = detector.detect(cfg())
    for model_id in ("gemma-4", "gemini-decision-1", "gemini-decision-2"):
        assert model_id in detected, model_id
        assert scraper.scrape(cfg(), model_id) is None, model_id


def test_scrape_unknown_model_returns_none(live_page):
    assert scraper.scrape(cfg(), "gemini-1.5-pro") is None


def test_scrape_dated_step_prices_the_first_amount_on_all_three_axes(live_page):
    # trailing-space and trailing-backslash cell breaks both keep the
    # dated-step cell's first amount as the in-force rate on every axis
    assert scraper.scrape(cfg(), "gemini-3.8-flash") == pricing(0.75, 3.75, 0.075)
    assert scraper.scrape(cfg(), "gemini-robotics-er-2-preview") == pricing(1.0, 5.0, 0.1)


def test_scrape_context_window_comes_from_section_prose(live_page):
    # the Gemini 4 Neon, Helium and Hydrogen sections name a 1M-token
    # context window in prose; the other sections name none
    for model_id in ("gemini-4-neon", "gemini-helium", "gemini-4-hydrogen"):
        result = scraper.scrape(cfg(), model_id)
        assert result is not None
        assert result.max_tokens_in == 1_000_000, model_id
    carbon = scraper.scrape(cfg(), "gemini-4-carbon")
    assert carbon is not None
    assert carbon.max_tokens_in == 0


@pytest.mark.parametrize(
    ("prose", "expected"),
    [
        ("1M-token context window", 1_000_000),
        ("1M token context window", 1_000_000),
        ("context window", 0),
    ],
)
def test_scrape_context_window_reads_hyphen_and_space_wording(monkeypatch, prose, expected):
    body = f"Features a {prose}.\n\n" + price_table(
        [row("Input price", "$1.00"), row("Output price", "$2.00")]
    )
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    result = scraper.scrape(cfg(), "gemini-x")
    assert result is not None
    assert result.max_tokens_in == expected


def test_scrape_equals_pricing_shape(live_page):
    # the Pricing dataclass is the pipeline's contract: field-by-field
    assert scraper.scrape(cfg(), "gemini-3.5-flash-lite") == Pricing(
        input_cost_per_token=0.30 / 1e6,
        output_cost_per_token=2.50 / 1e6,
        mode="chat",
        max_tokens_in=0,
        cache_read_cost_per_token=0.03 / 1e6,
    )


def test_scrape_prefers_the_standard_tier_over_other_tier_lines(monkeypatch):
    # other tier tables appear both before and after Standard, so neither a
    # first-table nor a last-table rule can stand in for the tier-name match
    body = (
        "Batch\n\n"
        + price_table([row("Input price", "$7.77"), row("Output price", "$7.77")])
        + "\n\nPriority\n\n"
        + price_table([row("Input price", "$9.99"), row("Output price", "$9.99")])
        + "\n\nStandard\n\n"
        + price_table(
            [
                row("Input price", "$0.10"),
                row("Output price", "$0.20"),
                row("Context caching price", "$0.01"),
            ]
        )
        + "\n\nFlex\n\n"
        + price_table([row("Input price", "$8.88"), row("Output price", "$8.88")])
    )
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    assert scraper.scrape(cfg(), "gemini-x") == pricing(0.10, 0.20, 0.01)


@pytest.mark.parametrize(
    "label",
    [
        "Batch",
        "Flex",
        "Priority",
        "Contributor",
        "Turbo",
        "Batch API",
        "**Batch**",
        "### Batch",
        "Priority (preview)",
        "Batch:",
        "### Batch:",
        "Batch API.",
        "<b>Batch</b>",
        "<h3>Batch</h3>",
        "> Batch",
        "[Batch](/docs/batch)",
        "Batch API\n(per 1M tokens)",
    ],
)
def test_scrape_no_standard_tier_raises_naming_model(monkeypatch, label):
    body = label + "\n\n" + price_table([row("Input price", "$1.00"), row("Output price", "$2.00")])
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    with pytest.raises(FetchError, match="no Standard tier") as excinfo:
        scraper.scrape(cfg(), "gemini-x")
    assert "gemini-x" in str(excinfo.value)


@pytest.mark.parametrize("label", ["Batch", "Flex", "Priority", "Contributor"])
def test_scrape_tier_label_kept_across_prose_raises_naming_model(monkeypatch, label):
    # a tier label stays attached to its table across an intervening note
    body = f"{label}\n\n> **Note:**\n> This tier is invite-only.\n\n" + price_table(
        [row("Input price", "$1.00"), row("Output price", "$2.00")]
    )
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    with pytest.raises(FetchError, match="no Standard tier") as excinfo:
        scraper.scrape(cfg(), "gemini-x")
    assert "gemini-x" in str(excinfo.value)


def test_scrape_two_unlabelled_token_tables_raises_naming_model(monkeypatch):
    # neither table carries a Standard label, so picking either would price
    # the model from a table the page never marks as Standard
    body = (
        price_table([row("Input price", "$1.00"), row("Output price", "$2.00")])
        + "\n\n"
        + price_table([row("Input price", "$3.00"), row("Output price", "$4.00")])
    )
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    with pytest.raises(FetchError, match="no Standard tier") as excinfo:
        scraper.scrape(cfg(), "gemini-x")
    assert "gemini-x" in str(excinfo.value)


def test_scrape_paid_header_with_trailing_star_is_read(monkeypatch):
    # Contributor tables carry "Paid Tier, per 1M tokens in USD*"; the header
    # still counts as the paid column
    body = price_table(
        [row("Input price", "$1.00"), row("Output price", "$2.00")],
        header=("Feature", "Free Tier", "Paid Tier, per 1M tokens in USD*"),
    )
    page = synthetic_page(body)
    monkeypatch.setattr(scraper, "fetch_text", lambda url: page)
    monkeypatch.setattr(detector, "fetch_text", lambda url: page)
    assert detector.detect(cfg()) == ["gemini-x"]
    assert scraper.scrape(cfg(), "gemini-x") == pricing(1.0, 2.0)


@pytest.mark.parametrize(
    "leadin",
    [
        "*[`gemini-x`](/docs/models/gemini-x)*",
        "Rates for this model.",
        "> **Note:** rates below are standard",
        "[Try it in Google AI Studio](https://aistudio.google.com/prompts/new_chat?model=gemini-x)",
    ],
)
def test_scrape_single_table_under_prose_or_a_link_prices_as_standard(monkeypatch, leadin):
    # a section with one table and no tier label prices from that table even
    # when a model link, a sentence or a note sits right above it
    body = (
        leadin + "\n\n" + price_table([row("Input price", "$1.00"), row("Output price", "$2.00")])
    )
    page = synthetic_page(body)
    monkeypatch.setattr(scraper, "fetch_text", lambda url: page)
    monkeypatch.setattr(detector, "fetch_text", lambda url: page)
    assert detector.detect(cfg()) == ["gemini-x"]
    assert scraper.scrape(cfg(), "gemini-x") == pricing(1.0, 2.0)


def test_scrape_tier_label_kept_across_single_line_prose_raises_naming_model(monkeypatch):
    body = "Batch\n\nThis tier is invite-only.\n\n" + price_table(
        [row("Input price", "$1.00"), row("Output price", "$2.00")]
    )
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    with pytest.raises(FetchError, match="no Standard tier") as excinfo:
        scraper.scrape(cfg(), "gemini-x")
    assert "gemini-x" in str(excinfo.value)


def test_detect_ignores_headings_that_are_not_level_two(monkeypatch):
    # only a `## Title {#anchor}` heading opens a section; a `###` heading
    # inside a section must not split it or become a model id
    body = "### Subsection {#gemini-sub}\n\nRates for this model.\n\n" + price_table(
        [row("Input price", "$1.00"), row("Output price", "$2.00")]
    )
    page = synthetic_page(body)
    monkeypatch.setattr(detector, "fetch_text", lambda url: page)
    monkeypatch.setattr(scraper, "fetch_text", lambda url: page)
    assert detector.detect(cfg()) == ["gemini-x"]
    assert scraper.scrape(cfg(), "gemini-x") == pricing(1.0, 2.0)


def test_scrape_section_without_a_table_raises(monkeypatch):
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page("<table>\n</table>"))
    with pytest.raises(FetchError, match="no pricing table") as excinfo:
        scraper.scrape(cfg(), "gemini-x")
    assert "gemini-x" in str(excinfo.value)


def test_scrape_missing_paid_column_raises(monkeypatch):
    body = price_table([row("Input price", "Free of charge")], header=("Feature", "Free Tier"))
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    with pytest.raises(FetchError, match="no Paid Tier column"):
        scraper.scrape(cfg(), "gemini-x")


def test_scrape_malformed_amount_raises(monkeypatch):
    # a comma-decimal reads no amount and flags malformed: a silent skip
    # would drop a rate the page carries
    monkeypatch.setattr(
        scraper,
        "fetch_text",
        lambda url: synthetic_page(price_table([row("Input price", "$0,14")])),
    )
    with pytest.raises(FetchError, match="unreadable rate") as excinfo:
        scraper.scrape(cfg(), "gemini-x")
    assert "gemini-x" in str(excinfo.value)
    assert "0,14" in str(excinfo.value)


def test_scrape_second_long_tier_raises(monkeypatch):
    # an unmodeled multi-tier cell (two "> N" markers) raises instead of
    # silently dropping a rate
    body = price_table(
        [
            row(
                "Input price",
                "$1.00, prompts <= 200k tokens $2.00, prompts > 200k tokens"
                " $4.00, prompts > 1M tokens",
            )
        ]
    )
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    with pytest.raises(FetchError, match="tiered cell") as excinfo:
        scraper.scrape(cfg(), "gemini-x")
    assert "gemini-x" in str(excinfo.value)


def test_scrape_disagreeing_long_tier_thresholds_raise(monkeypatch):
    # one override carries one min_tokens: cells describing different tiers
    # (input > 200k, output > 100k) raise instead of merging
    body = price_table(
        [
            row("Input price", "$1.00, prompts <= 200k tokens $2.00, prompts > 200k tokens"),
            row("Output price", "$5.00, prompts <= 100k tokens $9.00, prompts > 100k tokens"),
        ]
    )
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    with pytest.raises(FetchError, match="disagree on threshold"):
        scraper.scrape(cfg(), "gemini-x")


def test_scrape_dated_step_with_long_tier_raises(monkeypatch):
    # the cell reads $1.00 through December 31, 2026. $4.00, prompts > 200k
    # tokens. $2.00 starting January 1, 2027: a dated step and a tier sit in
    # one cell, so it lacks the page's tier shape and raises instead of
    # pairing an amount with the wrong tier
    cell_text = (
        "$1.00 through December 31, 2026. $4.00, prompts > 200k tokens."
        " $2.00 starting January 1, 2027."
    )
    body = price_table([row("Input price", cell_text), row("Output price", "$5.00")])
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    with pytest.raises(FetchError, match="tiered cell") as excinfo:
        scraper.scrape(cfg(), "gemini-x")
    message = str(excinfo.value)
    assert "gemini-x" in message
    assert cell_text in message


@pytest.mark.parametrize(
    "input_cell",
    [
        pytest.param(
            "$1.00, prompts <= 200k tokens $2.00, prompts > 200k tokens through",
            id="date-word",
        ),
        pytest.param(
            "$1.00, prompts <= 200k tokens $2.00, prompts > 200k tokens 12/31/2026",
            id="numeric-date",
        ),
        pytest.param(
            "$1.00, prompts <= 200k tokens $2.00, prompts > 200k tokens $3.00",
            id="third-amount",
        ),
        pytest.param(
            "$1.00, prompts <= 200k tokens $2.00, prompts > 200k tokens (promotional rate)",
            id="trailing-prose",
        ),
        pytest.param(
            "$1.00, prompts <= 200k tokens $2.00, prompts > 100k tokens",
            id="different-threshold",
        ),
    ],
)
def test_scrape_tiered_cell_with_extra_text_raises_naming_model_and_cell(monkeypatch, input_cell):
    # a `> N` tiered cell prices only in the page's exact shape: a date word,
    # a numeric date, a third amount, trailing prose or a different N in the
    # two markers is other text and raises naming the model and the cell
    body = price_table([row("Input price", input_cell), row("Output price", "$5.00")])
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    with pytest.raises(FetchError, match="tiered cell") as excinfo:
        scraper.scrape(cfg(), "gemini-x")
    message = str(excinfo.value)
    assert "gemini-x" in message
    assert input_cell in message


@pytest.mark.parametrize("label", ["Input price", "Output price", "Context caching price"])
@pytest.mark.parametrize(
    "marker", ["200,000 tokens", "200000", "0.2M", "200 thousand", "200ktokens"]
)
def test_scrape_tier_marker_spelled_another_way_raises(monkeypatch, label, marker):
    # a marker the shape does not print must not drop the long tier silently
    odd = f"$1.00, prompts <= {marker} $2.00, prompts > {marker}"
    cells = {"Input price": "$1.00", "Output price": "$5.00", "Context caching price": "$0.10"}
    body = price_table([row(name, value) for name, value in (cells | {label: odd}).items()])
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    with pytest.raises(FetchError, match="tiered cell"):
        scraper.scrape(cfg(), "gemini-x")


@pytest.mark.parametrize(
    "cells",
    [
        {
            "Input price": "$1.00 per image, prompts <= 200k tokens $2.00, prompts > 200k tokens",
            "Output price": "$5.00",
        },
        {
            "Input price": "Not available",
            "Output price": "$5.00, prompts <= 200k tokens $9.00, prompts > 200k tokens until May",
        },
        {
            "Input price": "$1.00",
            "Output price": "Not available",
            "Context caching price": "$0.10, prompts > 200k tokens",
        },
        {
            "Input price": "Free, prompts > 200k tokens",
            "Text input price": "$1.00",
            "Output price": "$5.00",
        },
    ],
    ids=["per-image-input", "unpriced-input", "unpriced-output", "input-fallback"],
)
def test_scrape_odd_tiered_cell_raises_on_an_unpriced_model(monkeypatch, cells):
    # an unpriced cell elsewhere must not hide a tiered cell nobody can read
    body = price_table([row(name, value) for name, value in cells.items()])
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    with pytest.raises(FetchError, match="tiered cell"):
        scraper.scrape(cfg(), "gemini-x")


def test_scrape_tiered_cell_in_the_page_shape_prices_the_long_tier(monkeypatch):
    # the page's tiered shape lists the <= Nk amount first and the > Nk
    # amount second, with the same N twice; the > Nk amount becomes the
    # long-context window rate
    body = price_table(
        [
            row("Input price", "$1.00, prompts <= 200k tokens $2.00, prompts > 200k tokens"),
            row("Output price", "$5.00, prompts <= 200k tokens $9.00, prompts > 200k tokens"),
        ]
    )
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    assert scraper.scrape(cfg(), "gemini-x") == pricing(
        1.0,
        5.0,
        window_rates=({"min_tokens": 200_000, "input_mtok": 2.0, "output_mtok": 9.0},),
    )


def test_scrape_tiered_cell_whitespace_is_folded_before_matching(monkeypatch):
    # the capture breaks tiered cells across lines with trailing spaces; the
    # folded text matches the page's tier shape
    cell_text = "$1.00, prompts <= 200k tokens    \n$2.00, prompts > 200k tokens"
    body = price_table([row("Input price", cell_text), row("Output price", "$5.00")])
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    assert scraper.scrape(cfg(), "gemini-x") == pricing(
        1.0,
        5.0,
        window_rates=({"min_tokens": 200_000, "input_mtok": 2.0},),
    )


def test_scrape_tiered_cache_cell_allows_the_storage_price_suffix(monkeypatch):
    # the cache row's tiered cell carries the optional trailing storage
    # price "$4.50 / 1,000,000 tokens per hour (storage price)" after the
    # tier shape; it stays out of the long-context cache-read rate
    body = price_table(
        [
            row("Input price", "$2.00, prompts <= 200k tokens $4.00, prompts > 200k tokens"),
            row("Output price", "$5.00"),
            row(
                "Context caching price",
                "$0.20, prompts <= 200k tokens $0.40, prompts > 200k"
                " $4.50 / 1,000,000 tokens per hour (storage price)",
            ),
        ]
    )
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    assert scraper.scrape(cfg(), "gemini-x") == pricing(
        2.0,
        5.0,
        0.2,
        window_rates=({"min_tokens": 200_000, "input_mtok": 4.0, "cache_read_mtok": 0.4},),
    )


def test_scrape_tiered_cache_cell_without_storage_price_prices_the_long_tier(monkeypatch):
    # the trailing storage price is optional in the cache row's tiered cell
    body = price_table(
        [
            row("Input price", "$2.00, prompts <= 200k tokens $4.00, prompts > 200k"),
            row("Output price", "$5.00"),
            row("Context caching price", "$0.20, prompts <= 200k tokens $0.40, prompts > 200k"),
        ]
    )
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    assert scraper.scrape(cfg(), "gemini-x") == pricing(
        2.0,
        5.0,
        0.2,
        window_rates=({"min_tokens": 200_000, "input_mtok": 4.0, "cache_read_mtok": 0.4},),
    )


def test_scrape_tiered_storage_price_outside_the_cache_row_raises(monkeypatch):
    # the storage-price suffix belongs to the cache row alone
    cell_text = (
        "$1.00, prompts <= 200k tokens $2.00, prompts > 200k tokens"
        " $3.00 / 1,000,000 tokens per hour (storage price)"
    )
    body = price_table([row("Input price", cell_text), row("Output price", "$5.00")])
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    with pytest.raises(FetchError, match="tiered cell") as excinfo:
        scraper.scrape(cfg(), "gemini-x")
    message = str(excinfo.value)
    assert "gemini-x" in message
    assert cell_text in message


def test_scrape_empty_table_does_not_clear_the_held_tier(monkeypatch):
    # an empty <table> block yields no table and leaves the Batch label held
    # for the section's token table, so the non-Standard table still raises
    body = "Batch\n\n<table>\n</table>\n\n" + price_table(
        [row("Input price", "$1.00"), row("Output price", "$2.00")]
    )
    monkeypatch.setattr(scraper, "fetch_text", lambda url: synthetic_page(body))
    with pytest.raises(FetchError, match="no Standard tier") as excinfo:
        scraper.scrape(cfg(), "gemini-x")
    assert "gemini-x" in str(excinfo.value)


def test_detect_ignores_a_code_span_cross_link_after_the_table(monkeypatch):
    # the id scan stops at the section's first table: a trailing "pair with"
    # code-span link must not emit the cross-linked model, whose scrape would
    # otherwise resolve to the host section's rates
    body = (
        price_table([row("Input price", "$0.10")])
        + "\nPair with [`gemini-other`](/docs/models/gemini-other) for the cheaper tier."
    )
    monkeypatch.setattr(detector, "fetch_text", lambda url: synthetic_page(body))
    assert detector.detect(cfg()) == ["gemini-x"]


def test_scrape_stray_dollar_before_the_amount_returns_none(monkeypatch):
    # `index("$" + amount)` pins the amount's own "$", so a stray "$" earlier
    # in the cell cannot shift where the amount ends and read a per-image
    # rate as a per-token one
    page = synthetic_page(
        price_table(
            [
                row("Input price", "$0.10"),
                row("Output price", "$ (promo) $0.039 per image"),
            ]
        )
    )
    monkeypatch.setattr(scraper, "fetch_text", lambda url: page)
    monkeypatch.setattr(detector, "fetch_text", lambda url: page)
    assert detector.detect(cfg()) == ["gemini-x"]
    assert scraper.scrape(cfg(), "gemini-x") is None


def test_dedup_keys_ga_image_spellings():
    # the page dropped the -preview suffix at GA; the store holds the
    # preview spelling
    assert scraper.dedup_keys("gemini-3.1-flash-image") == ["gemini-3.1-flash-image-preview"]
    assert scraper.dedup_keys("gemini-3-pro-image") == ["gemini-3-pro-image-preview"]


def test_dedup_keys_dated_preview_spellings():
    assert scraper.dedup_keys("gemini-2.5-flash-native-audio-preview-12-2025") == [
        "gemini-live-2.5-flash"
    ]
    assert scraper.dedup_keys("gemini-2.5-flash-lite-preview-09-2025") == ["gemini-2.5-flash-lite"]


def test_dedup_keys_plain_ids_return_nothing():
    for page_id in ("gemini-4-argon", "gemini-2.5-flash-image", "gemini-embedding-001"):
        assert scraper.dedup_keys(page_id) == [], page_id
