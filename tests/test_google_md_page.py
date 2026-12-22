"""the google detector's surface contract over the AI Studio markdown twin.

the watched surface is https://aistudio.google.com/docs/pricing.md. this file
pins the detector's id list against the live fixture, the capture of
2026-12-22 (`fixtures/google_page/pricing.md`; it holds no `<script>`,
`<style>` or `<svg>` elements, so nothing was dropped). the scraper tests
live in test_google_page.py.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from ai_pricelog.config import ProviderCfg
from ai_pricelog.detectors import google_page as detector
from ai_pricelog.web import FetchError

PAGE_URL = "https://aistudio.google.com/docs/pricing.md"
FIXTURE = Path(__file__).parent / "fixtures" / "google_page" / "pricing.md"

# every section carrying a token pricing table, in page order, with the slugs
# the section spells (the `/docs/models/` links' code-span texts, else the
# heading anchor)
EXPECTED_SECTIONS: list[tuple[str, list[str]]] = [
    ("gemini-4-carbon", ["gemini-4-carbon"]),
    ("gemini-4-neon", ["gemini-4-neon"]),
    ("gemini-helium", ["gemini-helium"]),
    ("gemini-4-hydrogen", ["gemini-4-hydrogen"]),
    ("gemini-live-1", ["gemini-live-1"]),
    ("gemini-4-live", ["gemini-4-live"]),
    ("gemini-4-live-translate", ["gemini-4-live-translate"]),
    ("gemini-transcribe-1", ["gemini-transcribe-1"]),
    ("gemini-transcribe-live-1", ["gemini-transcribe-live-1"]),
    ("gemini-3.8-flash", ["gemini-3.8-flash"]),
    ("gemini-3.6-flash", ["gemini-3.6-flash"]),
    ("gemini-3.5-transcribe", ["gemini-3.5-transcribe"]),
    ("gemini-3.5-transcribe-live", ["gemini-3.5-transcribe-live"]),
    ("gemini-3.5-flash-lite", ["gemini-3.5-flash-lite"]),
    ("genie-4", ["genie-4"]),
    ("gemini-omni-1.2-flash", ["gemini-omni-1.2-flash"]),
    (
        "gemini-3.8-live",
        ["gemini-3.8-live", "gemini-3.8-live-extended-thinking", "gemini-3.1-flash-live-preview"],
    ),
    ("gemini-3.5-live-translate-preview", ["gemini-3.5-live-translate-preview"]),
    ("gemini-3.1-flash-lite", ["gemini-3.1-flash-lite"]),
    ("gemini-3.1-pro-preview", ["gemini-3.1-pro-preview", "gemini-3.1-pro-preview-customtools"]),
    ("gemini-nano-banana-3", ["gemini-nano-banana-3"]),
    ("gemini-nano-banana-2.1", ["gemini-nano-banana-2.1"]),
    ("gemini-3.1-flash-image", ["gemini-3.1-flash-image"]),
    ("gemini-3.1-flash-lite-image", ["gemini-3.1-flash-lite-image"]),
    ("gemini-3.8-flash-tts", ["gemini-3.8-flash-tts"]),
    ("gemini-3.8-flash-lite-tts", ["gemini-3.8-flash-lite-tts"]),
    ("gemini-3.1-flash-tts-preview", ["gemini-3.1-flash-tts-preview"]),
    ("gemini-3-flash-preview", ["gemini-3-flash-preview"]),
    ("gemini-3-pro-image", ["gemini-3-pro-image"]),
    ("gemini-2.5-flash-lite", ["gemini-2.5-flash-lite"]),
    ("gemini-2.5-flash-native-audio", ["gemini-2.5-flash-native-audio-preview-12-2025"]),
    ("gemini-2.5-flash-image", ["gemini-2.5-flash-image"]),
    ("gemini-2.5-flash-preview-tts", ["gemini-2.5-flash-preview-tts"]),
    ("gemini-2.5-pro-preview-tts", ["gemini-2.5-pro-preview-tts"]),
    ("gemini-decision-2", ["gemini-decision-2"]),
    ("gemini-decision", ["gemini-decision-1"]),
    ("gemini-embedding-2", ["gemini-embedding-2"]),
    ("gemini-embedding", ["gemini-embedding-001"]),
    ("gemini-robotics-er-2", ["gemini-robotics-er-2-preview"]),
    ("gemini-robotics-er-2-streaming", ["gemini-robotics-er-2-streaming-preview"]),
    ("gemma-4", ["gemma-4"]),
]

OLD_MARKUP_PAGE = """# Gemini Developer API pricing

## Old model  {% id="gemini-old" %}

{% table %}
  * Feature
  * Free Tier
  * Paid Tier, per 1M tokens in USD

  ---

  * Input price
  * Not available
  * $1.00
{% /table %}
"""


def cfg() -> ProviderCfg:
    return ProviderCfg(
        key="google",
        provider="Google",
        detector="google_page",
        detector_url=PAGE_URL,
        scraper="google_page",
        scraper_url=PAGE_URL,
    )


@pytest.fixture
def live_page(monkeypatch: pytest.MonkeyPatch) -> None:
    """Serve the fixture bytes through the detector's text fetcher."""
    text = FIXTURE.read_text(encoding="utf-8")
    monkeypatch.setattr(detector, "fetch_text", lambda url: text)


def test_detect_lists_token_priced_models_in_page_order(live_page):
    assert detector.detect(cfg()) == [slug for _a, slugs in EXPECTED_SECTIONS for slug in slugs]


def test_detect_no_token_tables_raises(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(detector, "fetch_text", lambda url: "no pricing content here\n")
    with pytest.raises(FetchError, match="no token pricing tables"):
        detector.detect(cfg())


def test_detect_old_markup_with_no_new_tables_raises(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(detector, "fetch_text", lambda url: OLD_MARKUP_PAGE)
    with pytest.raises(FetchError, match="no token pricing tables"):
        detector.detect(cfg())
