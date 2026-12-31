"""The changes page's counts and weekly sums, and the sellers page's share and median price.

Each rule is pinned on a hand-built page whose answer was worked out by hand: a wrong count, week
or median there is a wrong number on the screen.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src" / "ai_pricelog" / "site_assets"

# Calls `[[module, function, arguments], ...]`; "$page" stands for the page's data. A view imports
# the page's modules, which reach for a canvas, a media query and the document at import.
_HARNESS = """
import { readFileSync } from 'node:fs';
const { page, calls } = JSON.parse(readFileSync(process.argv[2], 'utf8'));
globalThis.matchMedia = () => ({ matches: false, addEventListener() {}, removeEventListener() {} });
globalThis.location = { hash: '' };
globalThis.history = { state: null, replaceState() {} };
globalThis.addEventListener = () => {};
globalThis.document = {
  getElementById: (id) => (id === 'page-data' ? { textContent: JSON.stringify(page) } : null),
  createElement: () => ({
    getContext: () => ({ measureText: (text) => ({ width: String(text).length * 6 }) }),
    addEventListener() {}, setAttribute() {}, style: {}, querySelectorAll: () => [],
    querySelector: () => null,
  }),
  addEventListener() {},
  fonts: { ready: Promise.resolve() },
};
const results = [];
for (const [module, name, args] of calls) {
  const found = (await import(`./${module}`))[name];
  results.push(found(...args.map((one) => (one === '$page' ? page : one))) ?? null);
}
console.log(JSON.stringify({ results }));
"""


def _node(tmp_path: Path, calls: list[list], page: dict | None = None) -> list:
    node = shutil.which("node")
    if node is None:
        raise pytest.UsageError("node is required for the page's scripts; install it and re-run")
    folder = tmp_path / "page"
    shutil.copytree(ASSETS, folder, dirs_exist_ok=True)
    (folder / "package.json").write_text('{"type": "module"}', encoding="utf-8")
    (folder / "harness.js").write_text(_HARNESS, encoding="utf-8")
    (folder / "probe.json").write_text(
        json.dumps({"page": page or {"models": [], "updated": "2026-12-29"}, "calls": calls}),
        encoding="utf-8",
    )
    done = subprocess.run(
        [node, str(folder / "harness.js"), str(folder / "probe.json")],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)["results"]


def test_the_thirty_day_counts_follow_the_window_and_the_kinds_of_change(tmp_path):
    rows = [
        {"date": "2026-11-29", "type": "cheaper"},  # 31 days back: outside
        {"date": "2026-11-30", "type": "cheaper"},  # 30 days back: inside
        {"date": "2026-12-30", "type": "dearer"},
        {"date": "2026-12-01", "type": "new"},
        {"date": "2026-12-02", "type": "seller"},  # a new seller of a known model is new
        {"date": "2026-12-03", "type": "back"},
        {"date": "2026-12-04", "type": "gone"},
        {"date": "2026-12-05", "type": "terms"},  # a condition moved, no price
        {"date": "2026-12-06", "type": "gone"},
    ]
    [counts] = _node(tmp_path, [["views/changes.js", "countsOf", [rows, "2026-12-30"]]])
    assert counts == {"all": 8, "cheaper": 1, "dearer": 1, "new": 3, "gone": 2}


def test_each_week_of_the_bars_holds_its_own_seven_days(tmp_path):
    rows = [
        {"date": "2026-12-30", "type": "cheaper"},
        {"date": "2026-12-24", "type": "dearer"},
        {"date": "2026-12-23", "type": "cheaper"},
        {"date": "2026-12-17", "type": "dearer"},
        {"date": "2026-07-02", "type": "cheaper"},
        {"date": "2026-07-01", "type": "cheaper"},
        {"date": "2026-12-31", "type": "cheaper"},
        {"date": "2026-12-30", "type": "new"},
    ]
    [bars] = _node(tmp_path, [["views/changes.js", "weeklyBars", [rows, "2026-12-30"]]])
    assert len(bars) == 26
    assert bars[0] == {"start": "2026-07-02", "end": "2026-07-08", "cheaper": 1, "dearer": 0}
    assert bars[-1] == {"start": "2026-12-24", "end": "2026-12-30", "cheaper": 1, "dearer": 1}
    assert bars[-2] == {"start": "2026-12-17", "end": "2026-12-23", "cheaper": 1, "dearer": 1}
    assert sum(bar["cheaper"] for bar in bars) == 3
    assert sum(bar["dearer"] for bar in bars) == 2


def test_the_biggest_move_ranks_free_changes_above_every_percentage(tmp_path):
    def move(date: str, kind: str, ratio: float) -> dict:
        return {"date": date, "type": kind, "moves": [{"ratio": ratio}]}

    rows = [
        move("2026-12-01", "cheaper", 0.5),
        move("2026-12-10", "dearer", 3),
        move("2026-12-05", "cheaper", 0.1),
        move("2026-12-04", "cheaper", 0),
        move("2026-11-01", "cheaper", 0.01),  # 59 days back: outside
        {"date": "2026-12-20", "type": "terms", "moves": []},
    ]
    [found] = _node(tmp_path, [["views/changes.js", "biggest", [rows, "2026-12-30"]]])
    assert (found["date"], found["moves"][0]["ratio"]) == ("2026-12-04", 0)
    # Of two moves of the same size the newer day stands.
    rows.append(move("2026-12-08", "cheaper", 0))
    [found] = _node(tmp_path, [["views/changes.js", "biggest", [rows, "2026-12-30"]]])
    assert found["date"] == "2026-12-08"


def _prices(price: float) -> dict:
    return {"input": price, "output": price}


def _offer(
    seller: str, price: float, entries: list[tuple[str, str | None, float]] | None = None, **more
) -> dict:
    history = [
        {"from": start, **({"to": end} if end else {}), "prices": _prices(rate)}
        for start, end, rate in (entries or [("2025-01-01", None, price)])
    ]
    return {"seller": seller, "model_id": "x", "history": history, **more}


def _model(name: str, maker: str, *offers: dict) -> dict:
    return {
        "id": name,
        "name": name.upper(),
        "maker": maker,
        "kind": "chat",
        "offers": list(offers),
    }


ARCHIVE = "https://web.archive.org/web/2026/https://r.example/pricing"

SELLERS_PAGE = {
    "page": 1,
    "updated": "2026-12-29",
    "currency": "USD",
    "kinds": {"chat": "Text"},
    "units": {
        "input": {"label": "Input", "per": "1M tokens", "tokens": True},
        "cache_read": {
            "label": "Cached input",
            "per": "1M tokens",
            "tokens": True,
            "falls_back": "input",
        },
        "output": {"label": "Output", "per": "1M tokens", "tokens": True},
    },
    "sellers": {
        "m": {"name": "Maker M", "maker": "m"},
        "m2": {"name": "Maker Two", "maker": "m2"},
        "r": {"name": "Reseller R"},
        "q": {"name": "Reseller Q"},
    },
    "makers": {"m": "Maker M", "m2": "Maker Two", "z": "Maker Z"},
    "rules": [],
    "models": [
        _model(
            "a",
            "m",
            _offer("m", 2),
            _offer("r", 1, url="https://r.example/pricing", seen="2026-12-01"),
        ),
        _model("b", "m", _offer("m", 2), _offer("r", 2, url="https://r.example/pricing")),
        _model(
            "c",
            "m",
            _offer("m", 2),
            _offer(
                "r",
                3,
                [("2025-01-01", "2026-12-20", 3), ("2026-12-20", None, 2.5)],
                url="https://r.example/pricing",
            ),
        ),
        _model("d", "m", _offer("m", 4), _offer("q", 2)),
        _model("e", "m2", _offer("m2", 2), _offer("r", 1, url=ARCHIVE, seen="2026-12-29")),
        _model("f", "z", _offer("r", 1, url=ARCHIVE, seen="2026-12-29"), _offer("q", 2)),
        _model("g", "m", _offer("m", 0), _offer("r", 1, url=ARCHIVE, seen="2026-12-29")),
        _model("h", "m", _offer("m", 2), _offer("r", 0, url="https://r.example/models")),
        _model("i", "m", _offer("m", 2)),
        _model("j", "m", _offer("r", 1, url="https://r.example/models"), _offer("q", 3)),
    ],
}


def test_median_needs_three_models_and_averages_the_middle_two(tmp_path):
    calls = [
        ["views/sellers.js", "medianOf", [values]]
        for values in ([], [0.5], [0.5, 0.4], [3, 1, 2], [4, 1, 3, 2])
    ]
    assert _node(tmp_path, calls) == [None, None, None, 2, 2.5]


def test_the_sellers_table_counts_cheapest_models_and_measures_against_the_maker(tmp_path):
    [rows] = _node(tmp_path, [["views/sellers.js", "sellerRows", []]], SELLERS_PAGE)
    by_key = {row["key"]: row for row in rows}
    # R: 8 models, 6 shared with their makers (not f or j), cheapest at a, e and h, median of
    # [0.5, 1, 1.25, 0.5, 0] (g skipped: the maker's price is 0); one change in the last 30 days.
    assert by_key["r"] == {
        "key": "r",
        "name": "Reseller R",
        "kind": "reseller",
        "models": 8,
        "shared": 6,
        "cheapest": 3,
        "ratio": 0.5,
        "changes30": 1,
        "last": "2026-12-20",
    }
    # Q: 3 models, 1 shared with the maker, cheapest at it, one ratio only, so no median; its last
    # change is the day it first listed a model.
    assert by_key["q"] == {
        "key": "q",
        "name": "Reseller Q",
        "kind": "reseller",
        "models": 3,
        "shared": 1,
        "cheapest": 1,
        "ratio": None,
        "changes30": 0,
        "last": "2025-01-01",
    }
    # M: 7 models, 6 shared with other sellers, cheapest at b (tie goes to the maker), c, g; it is
    # the maker, so no ratio.
    assert by_key["m"]["kind"] == "maker"
    assert (
        by_key["m"]["models"],
        by_key["m"]["shared"],
        by_key["m"]["cheapest"],
        by_key["m"]["ratio"],
    ) == (7, 6, 3, None)
    assert (
        by_key["m2"]["models"],
        by_key["m2"]["shared"],
        by_key["m2"]["cheapest"],
        by_key["m2"]["ratio"],
    ) == (1, 1, 0, None)


def test_the_sellers_price_page_is_the_one_its_offers_cite_most_without_an_archive(tmp_path):
    [r, q] = _node(
        tmp_path, [["views/sellers.js", "pricePage", [key]] for key in ("r", "q")], SELLERS_PAGE
    )
    assert r == "https://r.example/pricing"
    assert q == ""


def test_a_model_not_on_sale_on_the_chosen_day_is_neither_priced_nor_gone(tmp_path):
    page = {
        "updated": "2026-12-29",
        "units": {"input": {"label": "Input", "per": "1M tokens", "tokens": True}},
        "kinds": {"chat": "Text"},
        "sellers": {"a": {"name": "A"}},
        "makers": {"a": "A"},
        "models": [
            {
                "id": "later",
                "name": "Later",
                "maker": "a",
                "kind": "chat",
                "offers": [
                    {
                        "seller": "a",
                        "model_id": "later",
                        "gone": "2026-12-29",
                        "first": "2026-12-15",
                        "history": [
                            {"from": "2026-12-15", "to": "2026-12-28", "prices": {"input": 2}}
                        ],
                    }
                ],
            },
            {
                "id": "batch",
                "name": "Batch",
                "maker": "a",
                "kind": "chat",
                "offers": [
                    {
                        "seller": "a",
                        "model_id": "batch",
                        "terms": {"offer": "batch"},
                        "gone": "2026-12-02",
                        "first": "2026-08-31",
                        "history": [
                            {"from": "2026-08-31", "to": "2026-12-02", "prices": {"input": 2}}
                        ],
                    }
                ],
            },
        ],
    }

    def ask(date: str) -> dict:
        return {
            "date": date,
            "minute": 0,
            "hour": "now",
            "speed": "standard",
            "promptTokens": 0,
            "workload": None,
            "main": "input",
            "units": page["units"],
            "sellers": page["sellers"],
        }

    calls = [
        ["models-table.js", "rowOf", [page["models"][0], ask("2026-06-01"), {}]],
        ["models-table.js", "rowOf", [page["models"][0], ask("2026-12-29"), {}]],
        ["models-table.js", "rowOf", [page["models"][1], ask("2026-11-05"), {}]],
        ["format.js", "ago", ["2027-01-05", "2026-12-29"]],
    ]
    not_yet, gone, batch, ahead = _node(tmp_path, calls, page)
    assert not_yet.get("gone") is None and not_yet.get("shown") is None
    assert gone["gone"] == "2026-12-27" and gone["shown"]["value"] == 2
    assert batch.get("gone") is None and batch.get("shown") is None
    assert ahead == "in 7 d"
