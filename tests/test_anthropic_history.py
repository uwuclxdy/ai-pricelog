"""The committed anthropic shard gives the price each Claude model had on a past day.

The days sit on both sides of a price change, so a later row that starts on a
wrong day, or that takes a day from the row that had it right, fails here.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from ai_pricelog import store

ROOT = Path(__file__).resolve().parents[1]

AXES = ("input", "output", "cache_read", "cache_write", "cache_write_1h")

OPUS_4 = (15.0, 75.0, 1.5, 18.75, 30.0)
OPUS_4_5 = (5.0, 25.0, 0.5, 6.25, 10.0)
OPUS_5_5 = (4.0, 20.0, 0.2, 5.0, 8.0)
SONNET_4 = (3.0, 15.0, 0.3, 3.75, 6.0)
SONNET_5 = (2.0, 10.0, 0.2, 2.5, 4.0)
FABLE_5_2 = (8.0, 40.0, 0.2, 10.0, 16.0)

SONNET_4_OVER_200K = ({"min_tokens": 200000}, (6.0, 22.5, 0.6, 7.5, 12.0))
OPUS_4_6_OVER_200K = ({"min_tokens": 200000}, (10.0, 37.5, 1.0, 12.5, 20.0))
OPUS_4_6_FAST = ({"mode": "fast"}, (30.0, 150.0, 3.0, 37.5, 60.0))
OPUS_4_6_FAST_OVER_200K = (
    {"min_tokens": 200000, "mode": "fast"},
    (60.0, 225.0, 6.0, 75.0, 120.0),
)
OPUS_4_8_FAST = ({"mode": "fast"}, (10.0, 50.0, 1.0, 12.5, 20.0))
OPUS_5_5_FAST = ({"mode": "fast"}, (8.0, 40.0, 0.4, 10.0, 16.0))
FABLE_5_2_FAST = ({"mode": "fast"}, (16.0, 80.0, 0.4, 20.0, 32.0))


def _price_on(model_id: str, day: str) -> tuple[dict[str, float], list[dict[str, object]]] | None:
    """The base rates and overrides in force on the day; None when nothing was sold."""
    chain = store.current(store.load_shard(ROOT / "data" / "history", "anthropic"))["intervals"]
    covering = [
        item
        for item in chain[("anthropic", model_id)]
        if item["valid_from"] <= day and (item["valid_to"] is None or day < item["valid_to"])
    ]
    assert len(covering) <= 1
    if not covering or covering[0].get("removed") is True:
        return None
    return covering[0]["rates"], covering[0].get("overrides", [])


@pytest.mark.parametrize(
    ("model_id", "day", "base", "overrides"),
    [
        ("claude-2.0", "2025-07-20", (8.0, 24.0), []),
        ("claude-2.1", "2025-01-01", (8.0, 24.0), []),
        ("claude-3-sonnet-20240229", "2025-07-20", (3.0, 15.0), []),
        ("claude-3-haiku-20240307", "2024-03-13", (0.25, 1.25), []),
        ("claude-3-haiku-20240307", "2025-05-21", (0.25, 1.25, 0.03, 0.3), []),
        ("claude-3-haiku-20240307", "2026-04-19", (0.25, 1.25, 0.03, 0.3, 0.5), []),
        ("claude-3-opus-20240229", "2025-01-01", OPUS_4[:4], []),
        ("claude-3-opus-20240229", "2025-05-22", OPUS_4, []),
        ("claude-3-5-sonnet-20240620", "2025-01-01", SONNET_4[:4], []),
        ("claude-3-5-sonnet-20240620", "2025-05-22", SONNET_4, []),
        ("claude-3-5-sonnet-20241022", "2025-05-22", SONNET_4, []),
        ("claude-3-5-haiku-20241022", "2025-05-22", (0.8, 4.0, 0.08, 1.0, 1.6), []),
        ("claude-3-7-sonnet-20250219", "2025-05-22", SONNET_4, []),
        ("claude-mythos-preview", "2026-04-07", (25.0, 125.0, 2.5, 31.25, 50.0), []),
        ("claude-opus-4", "2025-05-22", OPUS_4, []),
        ("claude-opus-4-1", "2025-08-05", OPUS_4, []),
        ("claude-opus-4-5", "2026-03-10", OPUS_4_5, []),
        ("claude-haiku-4-5", "2025-10-15", (1.0, 5.0, 0.1, 1.25, 2.0), []),
        ("claude-sonnet-4", "2025-08-11", SONNET_4, []),
        ("claude-sonnet-4", "2025-08-12", SONNET_4, [SONNET_4_OVER_200K]),
        ("claude-sonnet-4", "2026-04-29", SONNET_4, [SONNET_4_OVER_200K]),
        ("claude-sonnet-4", "2026-04-30", SONNET_4, []),
        ("claude-sonnet-4-5", "2025-09-29", SONNET_4, [SONNET_4_OVER_200K]),
        ("claude-sonnet-4-5", "2026-04-30", SONNET_4, []),
        ("claude-sonnet-4-6", "2026-03-12", SONNET_4, [SONNET_4_OVER_200K]),
        ("claude-sonnet-4-6", "2026-03-13", SONNET_4, []),
        ("claude-opus-4-6", "2026-02-06", OPUS_4_5, [OPUS_4_6_OVER_200K]),
        (
            "claude-opus-4-6",
            "2026-02-07",
            OPUS_4_5,
            [OPUS_4_6_OVER_200K, OPUS_4_6_FAST, OPUS_4_6_FAST_OVER_200K],
        ),
        ("claude-opus-4-6", "2026-03-13", OPUS_4_5, [OPUS_4_6_FAST]),
        ("claude-opus-4-6", "2026-06-28", OPUS_4_5, [OPUS_4_6_FAST]),
        ("claude-opus-4-6", "2026-06-29", OPUS_4_5, []),
        ("claude-opus-4-7", "2026-05-11", OPUS_4_5, []),
        ("claude-opus-4-7", "2026-07-23", OPUS_4_5, [OPUS_4_6_FAST]),
        ("claude-opus-4-7", "2026-07-24", OPUS_4_5, []),
        ("claude-opus-4-8", "2026-05-28", OPUS_4_5, [OPUS_4_8_FAST]),
        ("claude-opus-4-8", "2026-08-29", OPUS_4_5, [OPUS_4_8_FAST]),
        ("claude-opus-4-8", "2026-09-15", OPUS_4_5, [OPUS_4_8_FAST]),
        ("claude-opus-4-8", "2026-11-29", OPUS_4_5, [OPUS_4_8_FAST]),
        ("claude-opus-4-8", "2026-11-30", OPUS_4_5, []),
        ("claude-opus-4-8", "2026-12-01", OPUS_4_5, []),
        ("claude-opus-5", "2026-07-24", OPUS_4_5, [OPUS_4_8_FAST]),
        ("claude-opus-5", "2026-09-14", OPUS_4_5, [OPUS_4_8_FAST]),
        ("claude-opus-5", "2026-09-15", OPUS_4_5, [OPUS_4_8_FAST]),
        ("claude-opus-5-5", "2026-09-22", OPUS_5_5, [OPUS_5_5_FAST]),
        ("claude-fable-5", "2026-06-09", (10.0, 50.0, 1.0, 12.5, 20.0), []),
        ("claude-mythos-5", "2026-06-09", (10.0, 50.0, 1.0, 12.5, 20.0), []),
        ("claude-fable-5-1", "2026-09-01", (10.0, 50.0, 0.25, 12.5, 20.0), []),
        ("claude-mythos-5-1", "2026-09-01", (10.0, 50.0, 0.25, 12.5, 20.0), []),
        ("claude-fable-5-2", "2026-11-09", FABLE_5_2, [FABLE_5_2_FAST]),
        ("claude-mythos-5-2", "2026-11-09", FABLE_5_2, [FABLE_5_2_FAST]),
        ("claude-sonnet-5", "2026-06-30", SONNET_5, []),
        ("claude-sonnet-5", "2026-09-02", SONNET_5, []),
        ("claude-sonnet-5-5", "2026-10-06", SONNET_5, []),
        ("claude-sonnet-5-5", "2026-10-07", (2.0, 10.0, 0.1, 2.5, 4.0), []),
    ],
)
def test_price_on_a_past_day(model_id, day, base, overrides):
    assert _price_on(model_id, day) == (
        dict(zip(AXES, base, strict=False)),
        [{"when": when, "rates": dict(zip(AXES, rates, strict=True))} for when, rates in overrides],
    )


@pytest.mark.parametrize(
    ("model_id", "day"),
    [
        # the day before a launch
        ("claude-3-haiku-20240307", "2024-03-12"),
        ("claude-opus-4", "2025-05-21"),
        ("claude-opus-4-1", "2025-08-04"),
        ("claude-opus-4-5", "2025-11-23"),
        ("claude-sonnet-4-5", "2025-09-28"),
        ("claude-opus-5", "2026-07-23"),
        ("claude-sonnet-5", "2026-06-29"),
        ("claude-mythos-preview", "2026-04-06"),
        # the day a model was retired, and a later one
        ("claude-2.0", "2025-07-21"),
        ("claude-2.1", "2025-07-21"),
        ("claude-3-sonnet-20240229", "2025-07-21"),
        ("claude-3-haiku-20240307", "2026-04-20"),
        ("claude-3-haiku-20240307", "2026-12-22"),
    ],
)
def test_no_price_before_launch_or_after_retirement(model_id, day):
    assert _price_on(model_id, day) is None
