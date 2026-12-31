"""The page: what its script says an offer costs, what an address opens, what a hostile name can do.

The prices are worked out twice: by the page's script under node, and here in python from the
stored rows: the last override that applies wins, a rate it leaves out keeps its base, a window is
two clock readings in UTC. An error has to be made twice to go unseen.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from ai_pricelog import publish, site, site_data, store
from test_site_data import stored

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src" / "ai_pricelog" / "site_assets"
SCHEMA_5 = Path(__file__).with_name("fixtures") / "page_schema5.json"
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

# calls `[[module, function, arguments], ...]`; an argument "$page" is the page's data
_HARNESS = """
import { readFileSync } from 'node:fs';
const { page, hash, calls } = JSON.parse(readFileSync(process.argv[2], 'utf8'));
globalThis.document = { getElementById: () => ({ textContent: JSON.stringify(page) }) };
globalThis.location = { hash };
globalThis.history = { state: null, replaceState(state, title, next) { location.hash = next; } };
globalThis.addEventListener = () => {};
const results = [];
for (const [module, name, args] of calls) {
  const found = (await import(`./${module}`))[name];
  const given = args.map((one) => (one === '$page' ? page : one));
  results.push((typeof found === 'function' ? found(...given) : found) ?? null);
}
console.log(JSON.stringify({ results, hash: location.hash }));
"""


def _node(tmp_path: Path, calls: list[list], page: dict | None = None, hash_: str = "") -> dict:
    node = shutil.which("node")
    if node is None:
        # never a skip: nothing else here runs the page's own arithmetic. a usage
        # error, because a missing interpreter is news of the machine, not a defect
        raise pytest.UsageError("node is required for the page's scripts; install it and re-run")
    folder = tmp_path / "page"
    shutil.copytree(ASSETS, folder, dirs_exist_ok=True)
    (folder / "package.json").write_text('{"type": "module"}', encoding="utf-8")
    (folder / "harness.js").write_text(_HARNESS, encoding="utf-8")
    probe = {"page": page or {}, "hash": hash_, "calls": calls}
    (folder / "probe.json").write_text(json.dumps(probe), encoding="utf-8")
    done = subprocess.run(
        [node, str(folder / "harness.js"), str(folder / "probe.json")],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


@pytest.fixture(scope="module")
def real(tmp_path_factory) -> tuple[dict, dict[tuple[str, str], dict]]:
    rows = store.load_shards(ROOT / store.SHARD_DIR)
    out = tmp_path_factory.mktemp("dist")
    flat = publish.build_flat(rows, ROOT, out, 4)
    entries = {(entry["source"], entry["model_id"]): entry for entry in flat["entries"]}
    return site_data.build(rows, ROOT, out), entries


def _by_hand(
    entry: dict, own: str | None, speed: str, weekday: str, minute: int, tokens: int
) -> dict | None:
    """The rates of a stored row for one request, None where it does not sell at that speed."""
    if own and own != speed:
        return None
    clock = minute // 60 * 100 + minute % 60
    rates, sells = dict(entry["rates"]), own is not None or speed == "standard"
    for override in entry.get("overrides", []):
        when = override.get("when") or {}
        start, end = when.get("window", (0, 2400))
        applies = (
            weekday in when.get("days", DAYS)
            and start <= clock < end
            and tokens > when.get("min_tokens", -1)
            and when.get("mode", speed) == speed
        )
        if applies and "mode" in when:
            sells = True
        if applies and "rates" in override:
            rates = {**entry["rates"], **override["rates"]}
    return {**rates, **entry.get("fees", {})} if sells else None


def _when_offers(when: object) -> set[str]:
    """The speeds a `when` condition asks for."""
    if isinstance(when, list):
        return set().union(*(_when_offers(one) for one in when))
    if isinstance(when, dict) and isinstance(when.get("offer"), str):
        return {when["offer"]}
    return set()


def test_the_script_and_the_stored_rows_agree_on_every_price(real, tmp_path):
    page, entries = real
    speeds = {"standard", "free"}
    for model in page["models"]:
        for offer in model["offers"]:
            if (offer.get("terms") or {}).get("offer"):
                speeds.add(offer["terms"]["offer"])
            for entry in offer["history"]:
                for condition in entry.get("conditions", []):
                    speeds |= _when_offers(condition.get("when"))
    calls, wanted = [], []
    for model in page["models"]:
        for offer in model["offers"]:
            if "gone" in offer or "no_price" in offer["history"][-1]:
                continue
            entry = entries[offer["seller"], offer["model_id"]]
            own = (offer.get("terms") or {}).get("offer")
            whens = [override.get("when") or {} for override in entry.get("overrides", [])]
            edges = {reading for when in whens for reading in when.get("window", [])}
            minutes = {reading // 100 * 60 + reading % 100 for reading in edges}
            minutes = sorted({at % 1440 for edge in minutes for at in (edge, edge - 1)} | {0})
            limits = {when["min_tokens"] for when in whens if "min_tokens" in when}
            sizes = sorted({0} | {size for limit in limits for size in (limit, limit + 1)})
            timed = any("window" in when or "days" in when for when in whens)
            for speed in sorted(speeds):
                for day in DAYS if timed else DAYS[:1]:
                    for minute in minutes:
                        for size in sizes:
                            ask = {"date": page["updated"], "weekday": day, "minute": minute}
                            ask |= {"promptTokens": size, "offer": speed}
                            calls.append(["price.js", "offerPrice", [offer, ask]])
                            by_hand = _by_hand(entry, own, speed, day, minute, size)
                            wanted.append((entry, model["kind"], by_hand))
    assert len(calls) > 5000
    results = _node(tmp_path, calls)["results"]
    for result, (entry, kind, by_hand) in zip(results, wanted, strict=True):
        if by_hand is None:
            assert result is None, entry["model_id"]
            continue
        assert result["exact"] is True
        prices = stored(result["prices"], entry.get("fees", {}))
        if kind != "chat" and any(by_hand.values()):
            by_hand = {axis: value for axis, value in by_hand.items() if value}
        # a free audio model has one price of 0 where the row has several
        if not any(by_hand.values()):
            assert not any(prices.values())
            continue
        assert prices == pytest.approx(by_hand, rel=1e-6), entry["model_id"]


def _offer(page: dict, seller: str, model_id: str) -> dict:
    return next(
        offer
        for model in page["models"]
        for offer in model["offers"]
        if (offer["seller"], offer["model_id"]) == (seller, model_id)
    )


def test_deepseek_costs_twice_as_much_at_its_peak_and_less_in_june(real, tmp_path):
    offer = _offer(real[0], "deepseek", "deepseek-v4-pro")
    # 2026-12-29 is a Tuesday, 2026-12-26 a Saturday
    asked = [("2026-12-29", 120), ("2026-12-29", 300), ("2026-12-26", 120), ("2026-06-01", 120)]
    calls = [
        ["price.js", "offerPrice", [offer, {"date": day, "minute": minute}]]
        for day, minute in asked
    ]
    prices = [result["prices"] for result in _node(tmp_path, calls)["results"]]
    assert [price["input"] for price in prices] == [1.32, 0.66, 0.66, 0.435]
    assert prices[3]["output"] == 0.87


def test_a_name_the_script_has_never_seen_never_changes_a_price_in_silence(tmp_path):
    page = json.loads(SCHEMA_5.read_text(encoding="utf-8"))
    own, other = page["models"][0]["offers"]
    ask, counted = page["models"][1]["offers"][0], page["models"][2]["offers"][0]
    # a Tuesday, then a Saturday before and after noon
    week, morning, noon = {"date": "2026-12-29"}, {"date": "2026-12-26", "minute": 60}, 720
    asked = [
        (own, week),
        (own, week | {"offer": "batch"}),
        (own, week | {"offer": "fast", "promptTokens": 200001}),
        (own, morning),
        (own, morning | {"minute": noon}),
        (other, week),
        (other, week | {"offer": "batch"}),
        (ask, week),
        (counted, week),
    ]
    calls = [["price.js", "offerPrice", [offer, when]] for offer, when in asked]
    results = _node(tmp_path, calls)["results"]
    seen = [
        result and (result["prices"], result["unknown"], result.get("no_price"))
        for result in results
    ]
    plain = {"input": 1, "cache_read": 0.1, "output": 4}
    assert seen == [
        (plain, [], None),
        ({"input": 0.5, "cache_read": 0.05, "output": 2}, [], None),
        ({"input": 2, "cache_read": 0.1, "output": 12}, [], None),
        (plain | {"output": 3}, [], None),
        (plain, [], None),
        ({"input": 0.9, "output": 3.5, "foo_bars": 7}, ["zodiac"], None),
        None,
        ({}, [], "on_request"),
        ({"input": 1, "output": 2}, ["counting"], None),
    ]


def test_a_missing_price_makes_the_cost_unknown_and_never_nothing(tmp_path):
    units = {"cache_read": {"falls_back": "input"}}
    work = {"input": 1_000_000, "cached": 1_000_000, "output": 0}
    calls = [
        ["price.js", "cost", [{"input": 2}, work, units]],
        ["price.js", "cost", [{"input": 2, "cache_read": 0}, work, units]],
        ["price.js", "cost", [{"input": 2}, work | {"output": 1}, units]],
        ["price.js", "cost", [{"output": 2}, work, units]],
    ]
    assert _node(tmp_path, calls)["results"] == [4, 2, None, None]


def test_the_cheapest_seller_is_one_a_reader_can_buy_from(tmp_path):
    def offer(seller: str, price: float | None, **more) -> dict:
        entry = {"prices": {"input": price}} if price is not None else {"no_price": "not_stated"}
        return {"seller": seller, "history": [{"from": "2026-01-01", **entry}], **more}

    ask = {"date": "2026-12-01", "weekday": "tuesday", "minute": 0, "promptTokens": 0}
    ask |= {"hour": "now", "speed": "standard", "main": "input", "units": {}}
    ask |= {"sellers": {"maker": {"maker": "m"}}}
    free, plan = {"terms": {"offer": "free"}}, {"terms": {"plan": "tee"}}
    models = [
        [offer("a", 3), offer("a", 0, **free), offer("b", 1, **plan), offer("c", None)],
        [offer("a", 2), offer("maker", 2.000001)],
        [offer("a", 0, **free)],
    ]
    calls = [
        ["price.js", "sellersOf", [{"maker": "m", "offers": offers}, ask]] for offers in models
    ]
    found = [
        [(one["seller"], one["value"]) for one in result]
        for result in _node(tmp_path, calls)["results"]
    ]
    assert found == [
        [("a", 3), ("c", None)],
        [("maker", 2.000001), ("a", 2)],
        [("a", 0)],
    ]


def test_changes_are_the_differences_between_neighbours(tmp_path):
    def offer(seller: str, *entries: tuple[str, str | None, float]) -> dict:
        history = [
            {"from": start, **({"to": end} if end else {}), "prices": {"input": price}}
            for start, end, price in entries
        ]
        return {"seller": seller, "history": history}

    jumpy = [(f"2026-06-{day:02}", f"2026-06-{day + 1:02}", day % 2 + 1) for day in range(1, 9)]
    page = {
        "models": [
            {
                "id": "m",
                "name": "M",
                "offers": [
                    offer(
                        "a",
                        ("2026-01-01", "2026-02-01", 2),
                        ("2026-02-01", "2026-03-01", 1),
                        ("2026-04-01", None, 1),
                    ),
                    offer("b", ("2026-01-05", None, 2)),
                ],
            },
            {"id": "j", "name": "J", "offers": [offer("a", *jumpy)]},
        ]
    }
    calls = [["changes.js", "changesOf", ["$page", {"often": often}]] for often in (False, True)]
    calm, every = _node(tmp_path, calls, page)["results"]
    seen = [(row["date"], row["type"], row["seller"]) for row in calm if row["model"]["id"] == "m"]
    assert seen == [
        ("2026-04-01", "back", "a"),
        ("2026-03-01", "gone", "a"),
        ("2026-02-01", "cheaper", "a"),
        ("2026-01-05", "seller", "b"),
        ("2026-01-01", "new", "a"),
    ]
    assert [row["type"] for row in calm if row["model"]["id"] == "j"] == []
    marked = [row for row in every if row["model"]["id"] == "j"]
    assert {row["type"] for row in marked} == {"gone", "new", "cheaper", "dearer"}
    assert all(row.get("often") for row in marked)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("#model=zai/glm-5.3", "#/model/glm-5.3"),
        ("#model=openrouter/z-ai/glm-5.3&sort=name", "#/model/glm-5.3"),
        (
            "#model=deepseek/deepseek-v4-pro&day=2026-06-01&mode=fast&peak=1",
            "#/model/deepseek-v4-pro?on=2026-06-01&speed=fast&hour=peak",
        ),
        ("#q=claude", "#/?q=claude"),
        ("#/model/glm-5.3?size=5", "#/model/glm-5.3?size=5"),
    ],
)
def test_an_address_of_the_old_page_still_opens(real, tmp_path, old, new):
    done = _node(tmp_path, [["state.js", "readAddress", []]], real[0], old)
    assert done["hash"] == new


_ASK = {
    "minute": 120,
    "hour": "now",
    "speed": "standard",
    "promptTokens": 0,
    "workload": None,
    "main": "input",
    "units": {},
    "sellers": {},
}


def _hourly(window: list[int], days: list[str], low: float, high: float, **entry) -> dict:
    peak = {"when": {"days": days, "window": window}, "prices": {"input": high}}
    return {"prices": {"input": low}, "conditions": [peak], **entry}


def test_each_day_is_priced_on_its_own_weekday(tmp_path):
    entry = _hourly([100, 400], DAYS[:5], 0.66, 1.32, **{"from": "2026-12-25"})
    offer = {"seller": "a", "history": [entry]}
    calls = [
        ["price.js", "quote", [offer, _ASK | {"date": day}]] for day in ("2026-12-26", "2026-12-28")
    ]
    sat, mon = _node(tmp_path, calls)["results"]
    assert (sat["value"], mon["value"]) == (0.66, 1.32)


def test_a_line_of_the_chart_is_the_price_of_most_hours_whenever_it_is_opened(tmp_path):
    start = {"from": "2026-12-25"}
    peak = {"seller": "a", "history": [_hourly([100, 400], DAYS[:5], 0.66, 1.32, **start)]}
    flat = {"seller": "b", "history": [{"prices": {"input": 1}, **start}]}
    half = {"seller": "a", "history": [_hourly([0, 1200], DAYS, 1, 2, **start)]}
    long = {"seller": "a", "history": [_hourly([0, 1300], DAYS, 1, 2, **start)]}

    def spans(offers: list[dict], **ask) -> list:
        model = {"id": "m", "name": "M", "maker": "a", "kind": "chat", "offers": offers}
        return ["book.js", "modelSpans", [model, _ASK | ask, "cheapest"]]

    calls = [
        spans([peak]),
        spans([peak], minute=720),
        spans([peak], hour="peak"),
        spans([peak], hour="cheap"),
        spans([half]),
        spans([long]),
        # at the peak of one seller the other one is the cheapest
        spans([peak, flat]),
    ]
    results = _node(tmp_path, calls, {"models": []})["results"]
    assert [[(one["value"], one["low"], one["high"]) for one in line] for line in results] == [
        [(0.66, 0.66, 1.32)],
        [(0.66, 0.66, 1.32)],
        [(1.32, 1.32, 1.32)],
        [(0.66, 0.66, 0.66)],
        [(1, 1, 2)],
        [(2, 1, 2)],
        [(0.66, 0.66, 1)],
    ]


def test_peak_hours_are_no_move_of_the_price(tmp_path):
    # the first entry began on a Saturday, which has no peak, the second on a Monday
    peak = ([100, 400], DAYS[:5], 0.15, 0.3)
    first = _hourly(*peak, **{"from": "2026-10-31", "to": "2026-11-02"})
    second = _hourly(*peak, **{"from": "2026-11-02", "to": "2026-12-02"})
    halved = _hourly([100, 400], DAYS[:5], 0.075, 0.15, **{"from": "2026-12-02"})
    still = {"seller": "a", "history": [first, {**second, "to": None}]}
    moved = {"seller": "a", "history": [first, second, halved]}
    # a Thursday and a Saturday, in and out of the peak hours
    asks = [
        _ASK | {"date": date, "minute": minute, "hour": hour}
        for date in ("2026-12-31", "2027-01-02")
        for minute in (150, 750)
        for hour in ("now", "peak", "cheap")
    ]
    calls = [["book.js", "lastMove", [offer, ask]] for offer in (still, moved) for ask in asks]
    results = _node(tmp_path, calls, {"models": []})["results"]
    assert results[: len(asks)] == [None] * len(asks)
    found = [(one["ratio"], one["date"]) for one in results[len(asks) :]]
    assert found == [(0.5, "2026-12-02")] * len(asks)


def test_a_price_flip_no_buyer_ever_saw_is_no_change(tmp_path):
    cover = [
        {"when": {"window": [0, 1500]}, "prices": {"input": 0.15}},
        {"when": {"window": [1500, 2400]}, "prices": {"input": 0.075}},
    ]
    offer = {
        "seller": "a",
        "history": [
            {
                "from": "2026-12-01",
                "to": "2026-12-02",
                "prices": {"input": 0.075},
                "conditions": cover,
            },
            {"from": "2026-12-02", "prices": {"input": 0.15}, "conditions": cover},
        ],
    }
    page = {"models": [{"id": "m", "name": "M", "offers": [offer]}]}
    [rows] = _node(tmp_path, [["changes.js", "changesOf", ["$page", {"often": True}]]], page)[
        "results"
    ]
    assert [(row["date"], row["type"]) for row in rows] == [("2026-12-01", "new")]


def test_a_condition_keeps_the_list_price_of_the_units_it_does_not_name(tmp_path):
    offer = {
        "seller": "a",
        "history": [
            {
                "from": "2026-12-01",
                "prices": {"input": 1, "output": 4},
                "list": {"input": 2, "output": 8},
                "conditions": [
                    {"when": {"input_tokens": {"above": 200000}}, "prices": {"input": 2}}
                ],
            }
        ],
    }
    [found] = _node(
        tmp_path,
        [["price.js", "offerPrice", [offer, {"date": "2026-12-29", "promptTokens": 300000}]]],
    )["results"]
    assert found["prices"] == {"input": 2, "output": 4}
    assert found["list"] == {"input": 2, "output": 8}


def test_a_condition_that_changed_its_terms_is_a_change(tmp_path):
    history = [
        {
            "from": "2026-12-01",
            "to": "2026-12-10",
            "prices": {"input": 1},
            "conditions": [
                {"when": {"offer": "fast"}, "factor": 0.5},
                {"when": {"offer": "batch"}, "list": {"input": 5}},
                {"when": {"region": "eu"}, "prices": {"input": 0.5}},
            ],
        },
        {
            "from": "2026-12-10",
            "prices": {"input": 1},
            "conditions": [
                {"when": {"offer": "fast"}, "factor": 0.8},
                {"when": {"offer": "batch"}, "list": {"input": 9}},
                {"when": {"region": "eu"}, "no_price": "on_request"},
            ],
        },
    ]
    page = {"models": [{"id": "m", "name": "M", "offers": [{"seller": "a", "history": history}]}]}
    [rows] = _node(tmp_path, [["changes.js", "changesOf", ["$page", {"often": True}]]], page)[
        "results"
    ]
    row = next(one for one in rows if one["date"] == "2026-12-10")
    assert row["type"] == "dearer"
    assert [
        (move.get("unit"), move.get("was"), move.get("now"))
        for move in row["moves"]
        if move.get("was") == 0.5
    ] == [
        ("input", 0.5, 0.8),
        ("input", 0.5, None),
    ]
    assert row["list"] == [{"when": {"offer": "batch"}, "was": {"input": 5}, "now": {"input": 9}}]
    assert row["noPrice"] == [{"when": {"region": "eu"}, "now": "on_request"}]


def test_a_plan_offer_is_priced_when_another_speed_is_asked(tmp_path):
    offer = {
        "seller": "a",
        "terms": {"plan": "tee"},
        "history": [{"from": "2026-01-01", "prices": {"input": 2}}],
    }
    ask = {
        "date": "2026-12-01",
        "minute": 0,
        "hour": "now",
        "speed": "batch",
        "promptTokens": 0,
        "workload": None,
        "main": "input",
        "units": {},
        "sellers": {},
    }
    [found] = _node(
        tmp_path, [["price.js", "sellersOf", [{"maker": "m", "offers": [offer]}, ask]]]
    )["results"]
    assert [(one["seller"], one["value"]) for one in found] == [("a", 2)]


def test_the_ruler_holds_a_price_set_by_a_factor(tmp_path):
    peak = {"when": {"offer": "batch"}, "factor": 0.5}
    offer = {
        "seller": "a",
        "history": [
            {"from": "2026-12-01", "prices": {"input": 10, "output": 10}, "conditions": [peak]}
        ],
    }
    page = {"models": [{"id": "m", "name": "M", "maker": "a", "kind": "chat", "offers": [offer]}]}
    [scale] = _node(
        tmp_path,
        [["book.js", "scaleOf", ["chat", {"workload": None, "main": "input", "units": {}}]]],
        page,
    )["results"]
    assert [tick["value"] for tick in scale["ticks"]][:2] == [5, 10]


def test_a_kind_with_one_price_still_has_a_scale(tmp_path):
    offer = {"seller": "a", "history": [{"from": "2026-12-01", "prices": {"video_seconds": 0.02}}]}
    page = {"models": [{"id": "m", "name": "M", "maker": "a", "kind": "video", "offers": [offer]}]}
    ask = {"workload": None, "main": "video_seconds", "units": {}}
    [scale] = _node(tmp_path, [["book.js", "scaleOf", ["video", ask]]], page)["results"]
    assert scale["ticks"][0]["value"] == 0.02


def test_a_hostile_name_stays_a_name(tmp_path):
    page = json.loads(SCHEMA_5.read_text(encoding="utf-8"))
    site.render_site(page, tmp_path)
    text = (tmp_path / "index.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(text, "html.parser")
    assert not soup.find_all("img")
    assert not soup.find_all(href=lambda url: url and url.startswith("javascript:"))
    # the island ends where the page ends it, and holds the data as it was given
    assert json.loads(soup.find(id="page-data").string) == page
    hostile = page["models"][1]["name"]
    assert hostile in [cell.get_text() for cell in soup.find(id="plain").find_all("td")]


def test_the_table_without_javascript_says_what_a_price_is_for_and_when_it_holds(tmp_path):
    units = {
        "input": {"label": "Input", "per": "1M tokens", "tokens": True},
        "web_searches": {"label": "Web searches", "per": "1,000"},
        "foo_bars": {"label": "Foo bars"},
    }
    peak = _hourly([100, 400], DAYS[:5], 0.66, 1.32, **{"from": "2026-12-01"})
    twin = {**peak["conditions"][0], "when": {"days": DAYS[:5], "window": [600, 1000]}}
    batch = {"when": {"offer": "batch"}, "prices": {"input": 0.33}}
    entry = peak | {
        "prices": {"input": 0.66, "web_searches": 0.75, "foo_bars": 7},
        "conditions": [*peak["conditions"], twin, batch],
    }
    model = {"id": "m", "name": "M", "offers": [{"seller": "a", "history": [entry]}]}
    page = {"updated": "2026-12-29", "units": units, "sellers": {"a": {"name": "A"}}}
    site.render_site(page | {"models": [model]}, tmp_path)
    soup = BeautifulSoup((tmp_path / "index.html").read_text(encoding="utf-8"), "html.parser")
    assert soup.find(id="plain").tbody.find_all("td")[2].get_text() == (
        "Input 0.66, Web searches 0.75 per 1,000, Foo bars 7; "
        "Mon-Fri 01:00-04:00 and 06:00-10:00 UTC: Input 1.32"
    )


def test_the_table_without_javascript_lists_every_offer_on_sale(real, tmp_path):
    page, entries = real
    site.render_site(page, tmp_path)
    soup = BeautifulSoup((tmp_path / "index.html").read_text(encoding="utf-8"), "html.parser")
    rows = soup.find(id="plain").tbody.find_all("tr")
    assert len(rows) == len([entry for entry in entries.values() if "removed_at" not in entry])
