"""The page's data: no offer is lost, no price gets another unit, no two models become one."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ai_pricelog import publish, site_data, store

ROOT = Path(__file__).resolve().parents[1]

# each unit the adapter makes of a schema-4 axis, back to that axis and its number
_BACK = {
    "image_input": ("image", 1),
    "audio_input": ("audio", 1),
    "audio_cache_read": ("input_audio_cache", 1),
    "reasoning": ("internal_reasoning", 1),
    "characters": ("input", 1),
    "audio_hours": ("input", 1_000_000 / 3600),
    "audio_output_hours": ("output", 1_000_000 / 3600),
    "images": ("image_output", 1_000_000 / 4175),
    "megapixels": ("image_output", 1_000_000 / 4096),
    "input_images": ("image", 1_000_000),
    "requests": ("request", 1 / 1000),
    "web_fetches": ("fetch", 1 / 1000),
}
# hours of audio at more than $36: the number is in some other unit, so the page states none
_HELD_BACK = {
    "microsoft/azure-llm-speech",
    "microsoft/mai-transcribe-2",
    "microsoft/mai-transcribe-2.5",
}


def stored(prices: dict[str, float], fees: dict[str, float]) -> dict[str, float]:
    """Prices of the page in the axes and numbers of schema 4."""
    back = {}
    for unit, price in prices.items():
        axis, factor = _BACK.get(unit, (unit, 1))
        if unit == "web_searches":
            axis, factor = next(name for name in fees if name.endswith("search")), 1 / 1000
        back[axis] = price * factor
    return back


@pytest.fixture(scope="module")
def built(tmp_path_factory) -> tuple[dict, list[dict]]:
    rows = store.load_shards(ROOT / store.SHARD_DIR)
    out = tmp_path_factory.mktemp("dist")
    flat = publish.build_flat(rows, ROOT, out, 4)
    return site_data.build(rows, ROOT, out), flat["entries"]


def _offers(page: dict) -> dict[tuple[str, str], tuple[dict, dict]]:
    pairs = [
        ((offer["seller"], offer["model_id"]), (model, offer))
        for model in page["models"]
        for offer in model["offers"]
    ]
    assert len(pairs) == len(dict(pairs))
    return dict(pairs)


def test_every_offer_and_every_price_of_the_export_is_on_the_page(built):
    page, entries = built
    offers = _offers(page)
    assert set(offers) == {(entry["source"], entry["model_id"]) for entry in entries}
    held = set()
    for entry in entries:
        _, offer = offers[entry["source"], entry["model_id"]]
        assert ("removed_at" in entry) == ("gone" in offer)
        if "removed_at" in entry:
            continue
        now = offer["history"][-1]
        assert "to" not in now
        numbers = {**entry.get("rates", {}), **entry.get("fees", {})}
        above = {axis: value for axis, value in numbers.items() if value > 0}
        if now.get("no_price") and above:
            held.add(entry["model_id"])
            continue
        back = stored(now.get("prices", {}), entry.get("fees", {}))
        assert {axis: value for axis, value in back.items() if value > 0} == pytest.approx(
            above, rel=1e-6
        )
    assert held == _HELD_BACK


def test_a_model_is_one_model_at_every_seller(built):
    page, _ = built
    offers = _offers(page)
    glm = offers["zai", "glm-5.3"][0]
    assert glm["id"] == "glm-5.3"
    for key in (
        ("novita", "zai-org/glm-5.3"),
        ("cloudflare", "@cf/zai-org/glm-5.3"),
        ("baseten", "glm-53"),
        ("mistral", "zai-glm-5-3"),
        ("openrouter", "z-ai/glm-5.3:batch"),
    ):
        assert offers[key][0] is glm
    assert (
        offers["amazon", "amazon.nova-lite-v1:0"][0]
        is offers["openrouter", "amazon/nova-lite-v1"][0]
    )


def test_the_data_page_shows_one_real_entry_of_the_flat_file(built):
    page, entries = built
    assert page["sample"] in entries


def test_two_models_never_become_one(built):
    page, entries = built
    offers = _offers(page)
    assert offers["zai", "glm-5.3-flash"][0]["id"] == "glm-5.3-flash"
    # one name, two makers
    ids = {
        offers["openrouter", key][0]["id"] for key in ("mongodb/rerank-2.5", "voyageai/rerank-2.5")
    }
    assert ids == {"mongodb-rerank-2.5", "voyageai-rerank-2.5"}
    ids = [model["id"] for model in page["models"]]
    assert len(ids) == len(set(ids))
    for entry in entries:
        if "modality" in entry:
            assert offers[entry["source"], entry["model_id"]][0]["kind"] == entry["modality"]


def _page(tmp_path: Path, rows: list[dict], **catalog: object) -> dict:
    folder = tmp_path / "root" / "data" / "catalog"
    folder.mkdir(parents=True)
    files = {
        "models.json": {"version": 4, "models": catalog.get("models", {})},
        "aliases.json": {"aliases": {}},
        "providers.json": {"providers": {}},
        "billing-rules.json": {"rules": catalog.get("rules", [])},
    }
    for name, content in files.items():
        (folder / name).write_text(json.dumps(content), encoding="utf-8")
    return site_data.build(rows, tmp_path / "root", tmp_path)


def _row(source: str, model_id: str, day: str, rates: dict | None = None, **more) -> dict:
    row = {"schema": 4, "source": source, "model_id": model_id, "observed_at": day}
    return row | ({"rates": rates} if rates is not None else {}) | more


_ZERO = {"input": 0.0, "output": 0.0}
_UNREAD = {"no_price": "not_stated"}


@pytest.mark.parametrize(
    ("model_id", "modality", "rates", "now"),
    [
        ("a/film", "video", _ZERO, _UNREAD),
        ("a/chat", None, _ZERO, _UNREAD),
        ("a/router", None, None, {"no_price": "varies"}),
        ("a/chat:free", None, _ZERO, {"prices": {"input": 0, "output": 0}}),
        ("a-seller-s-own", None, _ZERO, {"prices": {"input": 0, "output": 0}}),
        ("a/voice", "speech", {"input": 15.0, "output": 0.0}, {"prices": {"characters": 15}}),
        ("a/voice:free", "speech", _ZERO, {"prices": {"characters": 0}}),
        ("a/ear", "transcription", {"input": 100.0}, {"prices": {"audio_hours": 0.36}}),
        ("a/ear", "transcription", {"input": 10001.0}, _UNREAD),
        (
            "a/draw",
            "image",
            {"input": 0.0, "image_output": 5.269461},
            {"prices": {"images": 0.022}},
        ),
        ("a/draw", "image", {"image_output": 34.0}, {"prices": {"image_output": 34}}),
        ("a/vector", "embeddings", {"input": 0.02, "output": 0.0}, {"prices": {"input": 0.02}}),
    ],
)
def test_a_price_keeps_its_unit_and_an_unread_one_is_not_free(
    tmp_path, model_id, modality, rates, now
):
    more = {"modality": modality} if modality else {}
    source = "openrouter" if "/" in model_id else "zai"
    page = _page(tmp_path, [_row(source, model_id, "2026-12-01", rates, **more)])
    assert page["models"][0]["offers"][0]["history"] == [{"from": "2026-12-01"} | now]


def test_history_has_a_gap_where_nobody_sold_the_model(tmp_path):
    rates = {"input": 1.0, "output": 2.0}
    rows = [
        _row("zai", "m-1", "2026-01-01", rates),
        _row("zai", "m-1", "2026-02-01", rates, limits={"context": 1000}),
        _row("zai", "m-1", "2026-03-01", rates, removed=True),
        _row("zai", "m-1", "2026-04-01", rates),
        _row("zai", "m-1", "2026-05-01", rates, removed=True),
    ]
    offer = _page(tmp_path, rows)["models"][0]["offers"][0]
    prices = {"input": 1, "output": 2}
    assert offer["history"] == [
        {"from": "2026-01-01", "to": "2026-03-01", "prices": prices},
        {"from": "2026-04-01", "to": "2026-05-01", "prices": prices},
    ]
    assert offer["gone"] == "2026-05-01"


def _offer_models(page: dict) -> dict[tuple[str, str], tuple[str, str | None]]:
    """Every offer keyed by seller and id, with the model it belongs to and its `terms.offer`."""
    return {
        (offer["seller"], offer["model_id"]): (model["id"], (offer.get("terms") or {}).get("offer"))
        for model in page["models"]
        for offer in model["offers"]
    }


def test_a_speed_in_a_sellers_id_is_an_offer_of_the_plain_model(tmp_path):
    rates = {"input": 1.0, "output": 2.0}
    rows = [
        _row("zai", "glm-5.3", "2026-01-01", rates),
        _row("databricks", "glm-5.3-priority", "2026-01-01", rates),
        _row("fireworks", "glm-5.3-flex", "2026-01-01", rates),
        _row("deepseek", "deepseek-v4.1-flash-1017", "2026-01-01", rates),
        _row("fireworks", "deepseek-v4.1-flash-1017-ultra-fast", "2026-01-01", rates),
        _row("digitalocean", "claude-opus-5.6", "2026-01-01", rates),
        _row("digitalocean", "claude-opus-5.6-fast-mode", "2026-01-01", rates),
        _row("zai", "glm-5.2", "2026-01-01", rates),
        _row("zai", "glm-5.2-batch", "2026-01-01", rates),
        _row("zai", "glm-5", "2026-01-01", rates),
        _row("zai", "glm-5-turbo", "2026-01-01", rates),
    ]
    page = _page(tmp_path, rows)
    assert _offer_models(page) == {
        ("zai", "glm-5.3"): ("glm-5.3", None),
        ("databricks", "glm-5.3-priority"): ("glm-5.3", "priority"),
        ("fireworks", "glm-5.3-flex"): ("glm-5.3", "flex"),
        ("deepseek", "deepseek-v4.1-flash-1017"): ("deepseek-v4.1-flash-1017", None),
        ("fireworks", "deepseek-v4.1-flash-1017-ultra-fast"): (
            "deepseek-v4.1-flash-1017",
            "ultrafast",
        ),
        ("digitalocean", "claude-opus-5.6"): ("claude-opus-5.6", None),
        ("digitalocean", "claude-opus-5.6-fast-mode"): ("claude-opus-5.6", "fast"),
        ("zai", "glm-5.2"): ("glm-5.2", None),
        ("zai", "glm-5.2-batch"): ("glm-5.2", "batch"),
        ("zai", "glm-5"): ("glm-5", None),
        ("zai", "glm-5-turbo"): ("glm-5-turbo", None),
    }


def test_a_model_of_its_own_is_not_swallowed(tmp_path):
    rates = {"input": 1.0, "output": 2.0}
    rows = [
        _row("xai", "grok-4", "2026-01-01", rates),
        _row("xai", "grok-4-fast", "2026-01-01", rates),
        _row("baseten", "grok-4-fast", "2026-01-01", rates),
        _row("xai", "grok-5", "2026-01-01", rates),
        _row("baseten", "grok-5-fast", "2026-01-01", rates),
        _row("openrouter", "x-ai/grok-5-fast", "2026-01-01", rates),
        _row("zai", "foo", "2026-01-01", rates),
        _row("cloudflare", "foo-fp8-fast", "2026-01-01", rates),
    ]
    models = {
        "grok-4": {"vendor": "xai", "curated": False, "sources": {"xai": ["grok-4"]}},
        "grok-4-fast": {"vendor": "xai", "curated": False, "sources": {"xai": ["grok-4-fast"]}},
        "grok-5": {"vendor": "xai", "curated": False, "sources": {"xai": ["grok-5"]}},
    }
    page = _page(tmp_path, rows, models=models)
    assert _offer_models(page) == {
        ("xai", "grok-4"): ("grok-4", None),
        ("xai", "grok-4-fast"): ("grok-4-fast", None),
        ("baseten", "grok-4-fast"): ("grok-4-fast", None),
        ("xai", "grok-5"): ("grok-5", None),
        ("baseten", "grok-5-fast"): ("grok-5-fast", None),
        ("openrouter", "x-ai/grok-5-fast"): ("grok-5-fast", None),
        ("zai", "foo"): ("foo", None),
        ("cloudflare", "foo-fp8-fast"): ("foo-fp8-fast", None),
    }


def test_an_embedding_model_is_known_by_the_name_of_its_family(tmp_path):
    rates = {"input": 0.1, "output": 0.0}
    ids = ["bge-large", "bge-multilingual-gemma2", "gte", "gte-priority", "tngtech-chimera"]
    page = _page(tmp_path, [_row("databricks", name, "2026-01-01", rates) for name in ids])
    kinds = {model["id"]: model["kind"] for model in page["models"]}
    assert kinds == {
        "bge-large": "embeddings",
        "bge-multilingual-gemma2": "embeddings",
        "gte": "embeddings",
        "tngtech-chimera": "chat",
    }


def test_an_entry_announced_for_a_later_day_is_not_the_current_price(tmp_path):
    from ai_pricelog import site

    rows = [
        _row("zai", "m-1", "2026-12-01", {"input": 1.0, "output": 2.0}),
        _row("zai", "m-1", "2026-12-29", {"input": 2.0, "output": 4.0}, effective_at="2027-02-01"),
    ]
    page = _page(tmp_path, rows)
    offer = page["models"][0]["offers"][0]
    assert offer["since"] == "2026-12-01"
    assert [entry["from"] for entry in offer["history"]] == ["2026-12-01", "2027-02-01"]
    site.render_site(page, tmp_path / "out")
    plain = (tmp_path / "out" / "index.html").read_text(encoding="utf-8")
    assert "Input 1, Output 2" in plain
    assert "Input 2, Output 4" not in plain


def test_a_rule_names_models_without_digits_and_ignores_plain_words(tmp_path):
    rows = [
        _row("zai", name, "2026-01-01", {"input": 1.0, "output": 1.0})
        for name in ("qwen-mt-plus", "inkling", "muse-spark-open", "free", "auto", "beam")
    ]
    rows.append(_row("zai", "glm-5.3", "2026-01-01", {"input": 1.0, "output": 1.0}))
    rows.append(_row("databricks", "glm-5.3-fast", "2026-01-01", {"input": 1.0, "output": 1.0}))
    rule = {
        "id": "r",
        "provider": "zai",
        "effective": "2026-01-01",
        "statement": (
            "qwen/qwen-mt-plus, thinkingmachines/Inkling and Muse Spark Open retire, "
            "as does glm-5.3-fast; requests are free of charge; the auto and beam stay."
        ),
        "citation": [],
    }
    (built,) = _page(tmp_path, rows, rules=[rule])["rules"]
    assert built["models"] == ["glm-5.3", "inkling", "muse-spark-open", "qwen-mt-plus"]


def test_a_rule_names_the_models_it_means(tmp_path):
    rows = [
        _row("zai", name, "2026-01-01", {"input": 1.0, "output": 1.0})
        for name in ("glm-5.3", "glm-5.3-flash", "glm-5", "deepseek-v4-pro")
    ]

    def rule(text: str, *links: str) -> dict:
        return {
            "id": "r",
            "provider": "zai",
            "effective": "2026-01-01",
            "statement": text,
            "citation": list(links),
        }

    text = "GLM 5.3 Flash is half price, as is DeepSeek V4 Pro, from 5.3 GLM on"
    (built,) = _page(tmp_path, rows, rules=[rule(text, "https://a.b", "javascript:x()")])["rules"]
    assert built["models"] == ["deepseek-v4-pro", "glm-5.3-flash"]
    assert built["links"] == ["https://a.b"]
