"""The page's data: one model with the offers of every seller, prices by unit.

The only module of the page that knows the store's row schema. The price part of
an offer has the shape of a schema-5 price line, so the script reads names and
conditions it has never seen and a new schema changes this module alone.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from pathlib import Path

from ai_pricelog import models, site_names, store

Row = Mapping[str, object]
Names = Mapping[str, set[str]]
Makers = Mapping[str, set[str]]

# what a page file of this shape is read as: a renamed or retyped key bumps it
PAGE_VERSION = 1

_TOKENS = "1M tokens"
_TOKEN_UNITS = {
    "input": "Input",
    "cache_read": "Cached input",
    "output": "Output",
    "cache_write": "Cache write",
    "cache_write_1h": "Cache write, 1 hour",
    "reasoning": "Reasoning",
    "image_input": "Image input",
    "image_output": "Image output",
    "audio_input": "Audio input",
    "audio_output": "Audio output",
    "audio_cache_read": "Cached audio input",
    "video_input": "Video input",
    "video_output": "Video output",
}
_OTHER_UNITS = {
    "cache_storage": ("Cache storage", "1M tokens per hour"),
    "characters": ("Characters", "1M characters"),
    "requests": ("Requests", "1,000"),
    "web_searches": ("Web searches", "1,000"),
    "web_fetches": ("Web fetches", "1,000"),
    "search_units": ("Searches", "1,000"),
    "pages": ("Pages", "1,000"),
    "images": ("Images", "image"),
    "input_images": ("Input images", "image"),
    "megapixels": ("Megapixels", "megapixel"),
    "input_megapixels": ("Input megapixels", "megapixel"),
    "audio_hours": ("Audio heard", "hour of audio"),
    "audio_output_hours": ("Audio made", "hour of audio"),
    "video_seconds": ("Video", "second of video"),
    "input_video_seconds": ("Input video", "second of video"),
    "megapixel_seconds": ("Megapixel seconds", "megapixel-second"),
}
_FALLS_BACK = {"cache_read": "input", "cache_write_1h": "cache_write", "audio_cache_read": "input"}

_RATE_UNITS = {
    "image": "image_input",
    "audio": "audio_input",
    "input_audio_cache": "audio_cache_read",
    "internal_reasoning": "reasoning",
}
_FEE_UNITS = {
    "web_search": "web_searches",
    "search": "web_searches",
    "request": "requests",
    "fetch": "web_fetches",
}

_FILES = {
    "index.json": "Current price of every model at every seller",
    "index": "Current price of every model, one file per seller",
    "flat-v3.json": "One entry per model and seller, with its dated price history",
    "flat-v2.json": "The same in the older shape, text models only",
    "flat": "One entry per model with its history, one file per seller",
    "history.ndjson": "Every price ever read, one line each",
    "history": "Every price ever read, one file per seller",
    "models.json": "Which ids of which sellers are one model",
    "aliases.json": "Names that point at another model, with their dates",
    "providers.json": "The sellers",
    "billing-rules.json": "Announced billing rules, with their sources",
    "fx-rates.json": "Exchange rates used for prices in other currencies",
}

# above this an hour of audio is a price in some other unit, so none is stated
_MAX_AUDIO_HOUR = 36
# OpenRouter spreads a price per image or per megapixel over this many tokens: Recraft V2 costs
# $0.022 an image and stands there at 5.269461 per 1M (measured 2026-12-31, 49 of 66 image models)
_IMAGE_TOKENS = {"images": 4175, "megapixels": 4096}
# no seller asks this much for 1M tokens of an image: such a rate is a price per image times 1M
_DEAREST_IMAGE_TOKENS = 50


def _words(key: str) -> str:
    text = re.sub(r"[-_]+", " ", key).strip()
    return text[:1].upper() + text[1:]


def _title(key: str) -> str:
    words = [word for word in re.split(r"[-_ ]+", key) if word]
    return " ".join(w.upper() if w in ("ai", "agi") else w[:1].upper() + w[1:] for w in words)


def _number(value: float) -> int | float:
    value = round(float(value), 10)
    return int(value) if value.is_integer() else value


def _https(url: object) -> str | None:
    return url if isinstance(url, str) and url.startswith("https://") else None


def _present(**fields: object) -> dict[str, object]:
    """The fields that say something: an absent key is how the page reads "none"."""
    return {key.rstrip("_"): value for key, value in fields.items() if value not in (None, {}, [])}


# ---------- prices ----------


def _per_image(prices: dict[str, float]) -> dict[str, float]:
    """Prices per image or megapixel that OpenRouter states as a rate per token, as they are."""
    prices = dict(prices)
    if prices.get("image_input", 0) > _DEAREST_IMAGE_TOKENS:
        prices["input_images"] = prices.pop("image_input") / 1_000_000
    made = prices.get("image_output", 0)
    # a rate of whole cents is a rate somebody asks for
    if made and made != round(made, 2) and not {"input", "output"} & prices.keys():
        for unit, tokens in _IMAGE_TOKENS.items():
            price = made * tokens / 1_000_000
            if abs(price - round(price, 5)) < 1e-8:
                del prices["image_output"]
                return {unit: round(price, 5)} | prices
    return prices


def _rates(
    rates: Mapping[str, float],
    fees: Mapping[str, float],
    kind: str,
    heard: str | None,
    relayed: bool,
) -> dict[str, float]:
    """One row's rates by unit name.

    `heard` is the unit an audio model without tokens has; `relayed` says that
    OpenRouter states the rates, which knows no unit but the token.
    """
    prices = {_RATE_UNITS.get(axis, axis): value for axis, value in rates.items()}
    if kind != "chat" and any(prices.values()):
        prices = {unit: value for unit, value in prices.items() if value}
    if heard:
        value = max(prices.values(), default=0)
        prices = {heard: value if heard == "characters" else value * 3600 / 1_000_000}
    if relayed:
        prices = _per_image(prices)
    prices |= {_FEE_UNITS.get(name, name): value * 1000 for name, value in fees.items()}
    return {unit: _number(value) for unit, value in prices.items()}


def _audio_unit(rates: Mapping[str, float], kind: str) -> str | None:
    positive = {axis for axis, value in rates.items() if value}
    if kind == "speech" and positive <= {"output"}:
        return "audio_output_hours" if positive else "characters"
    if kind == "speech" and positive == {"input"}:
        return "characters"
    if kind == "transcription" and positive <= {"input"}:
        return "audio_hours"
    return None


def _when(when: Mapping[str, object]) -> dict[str, object]:
    renamed: dict[str, object] = {}
    for key, value in when.items():
        if key == "mode":
            renamed["offer"] = value
        elif key == "min_tokens":
            renamed["input_tokens"] = {"above": value}
        elif key != "timezone":
            renamed[key] = value
    return renamed


def _entry(item: Row, source: str, model_id: str, kind: str) -> dict[str, object]:
    """One interval as a history entry, without its dates."""
    rates = item.get("rates") or {}
    fees = item.get("fees") or {}
    relayed = source == "openrouter"
    heard = _audio_unit(rates, kind) if relayed else None
    prices = _rates(rates, fees, kind, heard, relayed)
    is_price = any(rates.values()) or (rates and (not relayed or model_id.endswith(":free")))
    if not rates and relayed:
        # a router: what a request costs hangs on the model it is sent to
        return {"no_price": "varies"}
    if not is_price or prices.get("audio_hours", 0) > _MAX_AUDIO_HOUR:
        return {"no_price": "not_stated"}
    conditions = [
        _present(
            when=_when(override.get("when") or {}),
            prices=_rates(override.get("rates") or {}, {}, kind, heard, relayed)
            if override.get("rates")
            else None,
            quota_multiplier=override.get("quota_multiplier"),
        )
        for override in item.get("overrides") or []
    ]
    return _present(prices=prices, conditions=conditions)


def _history(chain: Iterable[Row], source: str, model_id: str, kind: str) -> list[dict]:
    history: list[dict[str, object]] = []
    for item in chain:
        start, end = item["valid_from"], item["valid_to"]
        if item.get("removed") is True or start == end:
            continue
        entry = _entry(item, source, model_id, kind)
        last = history[-1] if history else None
        if last and last.get("to") == start and _priced(last) == entry:
            del last["to"]
            last |= _present(to=end)
        else:
            history.append({"from": start, **_present(to=end), **entry})
    return history


def _priced(entry: Row) -> dict[str, object]:
    return {key: value for key, value in entry.items() if key not in ("from", "to")}


# ---------- which offers are one model ----------


class _Offer:
    """One (source, model_id) of the store on its way to a model."""

    def __init__(self, key: tuple[str, str], partition: store.Partition, entry: Row | None):
        self.source, self.model_id = key
        self.base = partition["priced"].get(key) or partition["newest"][key]
        self.newest = partition["newest"][key]
        self.first = partition["first_seen"][key]
        self.chain = partition["intervals"][key]
        self.modality = self.base.get("modality")
        plain, _, suffix = self.model_id.partition(":")
        if self.source == "openrouter":
            self.terms = {"plan": "tee"} if suffix == "tee" else _present(offer=suffix or None)
        else:
            self.terms = {}
        self.path, _, name = plain.rpartition("/")
        self.maker = _maker((entry or {}).get("vendor"))
        # Bedrock spells its ids `amazon.nova-lite-v1:0`
        lead, dot, rest = name.partition(".")
        if dot and lead.isalpha() and _maker(lead) == self.maker:
            name = rest
        self.name = name.lower()
        self.raw = self.name
        self.norm = re.sub(r"[^a-z0-9]", "", self.name)

    @property
    def live(self) -> bool:
        return self.newest.get("removed") is not True


def _maker(vendor: object) -> str | None:
    if not isinstance(vendor, str) or not vendor or vendor.lower() in site_names.NO_MAKERS:
        return None
    return site_names.MAKER_SPELLINGS.get(vendor.lower(), vendor.lower())


_SPEED_SUFFIXES = (
    ("-ultra-fast", "ultrafast"),
    ("-fast-mode", "fast"),
    ("-highspeed", "highspeed"),
    ("-priority", "priority"),
    ("-batch", "batch"),
    ("-flex", "flex"),
    ("-spot", "spot"),
    ("-fast", "fast"),
)


def _speed_offers(offers: list[_Offer], providers: Mapping[str, Mapping[str, object]]) -> None:
    """A seller's own id for a speed (`glm-5.3-priority`) becomes an offer of the plain model.

    Left alone: an id whose plain form is no model of the data, and an id the model's
    maker or OpenRouter also lists as a model of its own.
    """
    seller_maker = {source: _maker(entry.get("vendor")) for source, entry in providers.items()}
    norms = {offer.norm for offer in offers}
    by_norm: dict[str, list[_Offer]] = defaultdict(list)
    for offer in offers:
        by_norm[offer.norm].append(offer)
    for offer in offers:
        if offer.source == "openrouter":
            continue
        split = next(((s, w) for s, w in _SPEED_SUFFIXES if offer.name.endswith(s)), None)
        if split is None:
            continue
        suffix, word = split
        base = offer.name[: -len(suffix)]
        base_norm = re.sub(r"[^a-z0-9]", "", base)
        if base_norm not in norms:
            continue
        same = by_norm[offer.norm]
        makers = {one.maker for one in same} - {None}
        maker = offer.maker or (next(iter(makers)) if len(makers) == 1 else None)
        if maker is not None and any(
            one.source == maker or seller_maker.get(one.source) == maker for one in same
        ):
            continue
        if any(one.source == "openrouter" and ":" not in one.model_id for one in same):
            continue
        offer.terms = {"offer": word}
        offer.name = base
        offer.norm = base_norm


def _agree(offers: Iterable[_Offer]) -> bool:
    offers = list(offers)
    return all(
        len({getattr(offer, field) for offer in offers} - {None}) < 2
        for field in ("maker", "modality")
    )


def _group(offers: list[_Offer], curated: Mapping[tuple[str, str], str]) -> list[list[_Offer]]:
    """The offers by model. Two that state different makers or modalities never meet."""
    known = {offer.maker for offer in offers} - {None}

    groups: dict[tuple[str, object, object], list[_Offer]] = defaultdict(list)
    by_norm: dict[str, list[_Offer]] = defaultdict(list)
    for offer in offers:
        by_norm[offer.norm].append(offer)
    for norm, same in by_norm.items():
        if _agree(same):
            groups[norm, None, None] = same
            continue
        # what an offer leaves out is filled in where its namesakes say one thing only
        makers = {offer.maker for offer in same} - {None}
        for offer in same:
            maker = offer.maker or (next(iter(makers)) if len(makers) == 1 else None)
            kinds = {o.modality for o in same if maker in (None, o.maker)} - {None}
            kind = offer.modality or (next(iter(kinds)) if len(kinds) == 1 else None)
            groups[norm, maker, kind].append(offer)

    parent = {key: key for key in groups}

    def root(key: tuple) -> tuple:
        while parent[key] != key:
            key = parent[key]
        return key

    def join(one: tuple, other: tuple) -> None:
        one, other = root(one), root(other)
        if one != other and _agree([*groups[one], *groups[other]]):
            groups[one] += groups.pop(other)
            parent[other] = one

    by_entry: dict[str, tuple] = {}
    for key, group in sorted(groups.items(), key=str):
        for offer in list(group):
            entry = curated.get((offer.source, offer.model_id))
            if entry:
                join(by_entry.setdefault(entry, key), key)
    # `zai-glm-5-3` at a seller is `glm-5.3` of Z.AI, once such a model exists
    spellings = {*known, *site_names.MAKER_SPELLINGS}
    for key in sorted((key for key in groups if root(key) == key), key=str):
        name = groups[key][0].name
        for spelling in sorted(spellings, key=len, reverse=True):
            if not name.startswith(f"{spelling}-"):
                continue
            rest = re.sub(r"[^a-z0-9]", "", name[len(spelling) :])
            twins = [k for k in parent if k[0] == rest and root(k) != root(key)]
            twins = [k for k in twins if _maker(spelling) in {o.maker for o in groups[root(k)]}]
            if len({root(k) for k in twins}) == 1:
                join(twins[0], key)
                break
    return [groups[key] for key in sorted(parent, key=str) if parent[key] == key]


def _kind(group: list[_Offer]) -> str:
    stated = [str(offer.modality) for offer in group if offer.modality]
    if stated:
        return stated[0]
    names = "\n".join(offer.name for offer in group)
    return next((kind for word, kind in site_names.KIND_WORDS if re.search(word, names)), "chat")


def _plainness(name: str) -> tuple[int, int, int, str]:
    return len(re.sub(r"[^a-z0-9]", "", name)), -name.count("."), len(name), name


def _page_ids(groups: list[list[_Offer]], curated: Mapping[tuple[str, str], str]) -> list[str]:
    """One address per group, the same on every build of the same data."""
    ids = []
    for group in groups:
        keys = {curated.get((offer.source, offer.model_id)) for offer in group} - {None}
        names = {offer.name for offer in group}
        # `deepseek-v4.1-flash` before a seller's `deepseek-v41-flash`: length counts letters alone
        ids.append(
            min(keys).rpartition("/")[2] if keys else min(names, key=_plainness),
        )
    for front in (True, False):
        count = Counter(ids)
        turn: Counter[str] = Counter()
        for index, group in enumerate(groups):
            page_id = ids[index]
            if count[page_id] < 2:
                continue
            maker = next((offer.maker for offer in group if offer.maker), None)
            turn[page_id] += 1
            if front and maker:
                ids[index] = f"{maker}-{page_id}"
            elif not front and turn[page_id] > 1:
                ids[index] = f"{page_id}-{turn[page_id]}"
    return ids


def _model_name(group: list[_Offer], entry: Row | None, page_id: str) -> str:
    if entry and entry.get("name"):
        return str(entry["name"])
    # the plain offer first: the others carry "(batch)" behind the same name
    for offer in sorted(group, key=lambda offer: (bool(offer.terms), offer.model_id)):
        name = (offer.base.get("provenance") or {}).get("name")
        if offer.source == "openrouter" and name:
            return re.sub(r"^[^:]+: | \((?:batch|free|tee)\)$", "", str(name), flags=re.IGNORECASE)
    return page_id


# ---------- billing rules ----------


def _spelled(text: str) -> str:
    return re.sub(r"[-\s]+", "-", text.lower())


def _plain_ok(text: str, start: int, end: int, ids: set[str], makers: Makers) -> bool:
    """A plain word counts only as an id with a slash or backquotes, or beside its maker."""
    if text[:start].endswith("/") or (text[:start].endswith("`") and text[end:].startswith("`")):
        return True
    around = _spelled(text[max(0, start - 48) : end + 48])
    return any(word in around for page in ids for word in makers.get(page, ()))


def _named_models(text: str, names: Names, makers: Makers) -> list[str]:
    """The models a text names, each where no longer name covers the same place.

    Spaces and hyphens read alike, so whether a hyphen goes on with a name or
    parts two words is asked of the text as it was written.
    """
    pieces = [
        (piece, match.start())
        for match in re.finditer(r"[-\s]+|[^-\s]", text)
        for piece in ["-" if re.fullmatch(r"[-\s]+", match[0]) else match[0].lower()]
    ]
    folded = "".join(piece for piece, _ in pieces)
    spans = []
    for name, ids in names.items():
        at = folded.find(name)
        while at >= 0:
            end = at + len(name)
            before = text[: pieces[at][1]][-2:].lower()
            after = text[pieces[end][1] :][:2].lower() if end < len(pieces) else ""
            start = pieces[at][1]
            stop = pieces[end][1] if end < len(pieces) else len(text)
            if (
                not re.search(r"[a-z0-9]$|[a-z0-9][-_]$|\d\.$", before)
                and not re.match(r"[a-z0-9]|\.\d|[-_][a-z0-9]", after)
                and not (name.isalpha() and not _plain_ok(text, start, stop, ids, makers))
            ):
                spans.append((at, end, ids))
            at = folded.find(name, at + 1)
    found: set[str] = set()
    for start, end, ids in spans:
        if not any(a <= start and end <= b and b - a > end - start for a, b, _ in spans):
            found |= ids
    return sorted(found)


def _rules(rules: Iterable[Row], names: Names, makers: Makers) -> list[dict[str, object]]:
    built = [
        _present(
            id=rule["id"],
            seller=rule["provider"],
            models=_named_models(str(rule["statement"]), names, makers),
            effective=rule["effective"],
            text=rule["statement"],
            links=[url for url in rule.get("citation") or [] if _https(url)],
        )
        for rule in rules
    ]
    return sorted(built, key=lambda rule: (rule["effective"], rule["id"]), reverse=True)


# ---------- the page's data ----------


def _files(out: Path) -> list[dict[str, object]]:
    files: list[dict[str, object]] = []
    for name in ("flat-v3.json", "index.json", "history.ndjson"):
        path = out / name
        if not path.is_file():
            continue
        files.append(_present(path=name, bytes=path.stat().st_size, about=_FILES.get(name)))
        folder = name.split(".")[0].replace("-v3", "")
        paths = sorted((out / folder).glob("*json"))
        if paths:
            files.append(
                {
                    "path": f"{folder}/",
                    "bytes": sum(p.stat().st_size for p in paths),
                    "count": len(paths),
                    "example": str(paths[0].relative_to(out)),
                    "about": _FILES[folder],
                }
            )
    for path in [*sorted((out / "catalog").glob("*.json")), out / "flat-v2.json"]:
        if path.is_file():
            files.append(
                _present(
                    path=str(path.relative_to(out)),
                    bytes=path.stat().st_size,
                    about=_FILES.get(path.name),
                )
            )
    return files


def _sample(out: Path) -> dict[str, object] | None:
    """One real entry of flat-v3.json: the first whose newest interval has conditions."""
    path = out / "flat-v3.json"
    if not path.is_file():
        return None
    entries = json.loads(path.read_text(encoding="utf-8")).get("entries") or []
    with_terms = [entry for entry in entries if "overrides" in (entry.get("intervals") or [{}])[-1]]
    return with_terms[0] if with_terms else (entries[0] if entries else None)


def _units(found: Iterable[str], fees: set[str]) -> dict[str, dict[str, object]]:
    units: dict[str, dict[str, object]] = {
        name: {"label": label, "per": _TOKENS, "tokens": True}
        for name, label in _TOKEN_UNITS.items()
    }
    units |= {name: {"label": label, "per": per} for name, (label, per) in _OTHER_UNITS.items()}
    for name, other in _FALLS_BACK.items():
        units[name]["falls_back"] = other
    for name in sorted(set(found) - set(units)):
        units[name] = _present(label=_words(name), per="1,000" if name in fees else None)
    return units


def _offer(offer: _Offer, kind: str, day: str) -> dict[str, object]:
    history = _history(offer.chain, offer.source, offer.model_id, kind)
    url = (offer.base.get("provenance") or {}).get("url")
    if offer.source == "openrouter":
        url = f"https://openrouter.ai/{offer.model_id.partition(':')[0]}"
    currency = offer.base.get("currency")
    return _present(
        seller=offer.source,
        model_id=offer.model_id,
        terms=offer.terms,
        first=offer.first,
        since=next((entry["from"] for entry in reversed(history) if entry["from"] <= day), None),
        seen=offer.newest["observed_at"],
        gone=None if offer.live else offer.newest["observed_at"],
        url=_https(url),
        currency=currency if currency != "USD" else None,
        facts=dict(offer.base.get("limits") or {}),
        history=history,
    )


def build(rows: list[dict[str, object]], root: Path, out: Path) -> dict[str, object]:
    """Everything the page shows. `out` holds the published files, whose sizes it lists."""

    def catalog(name: str, key: str) -> object:
        path = root / Path(models.MODELS_FILE).parent / name
        return json.loads(path.read_text(encoding="utf-8")).get(key)

    partition = store.current(rows)
    mapping = models.load_models(root / models.MODELS_FILE, allow_missing=False)
    canonical_of: dict[tuple[str, str], str] = {}
    curated: dict[tuple[str, str], str] = {}
    for canonical, entry in mapping.items():
        for source, ids in entry["sources"].items():
            for model_id in ids:
                canonical_of[source, model_id] = canonical
                if entry["curated"]:
                    curated[source, model_id] = canonical
    offers = [
        _Offer(key, partition, mapping.get(canonical_of.get(key, "")))
        for key in sorted(partition["newest"])
    ]
    known = {offer.maker for offer in offers} - {None}
    for offer in offers:
        prefix = _maker(offer.path.rpartition("/")[2])
        if offer.maker is None and prefix in known:
            offer.maker = prefix
    providers = catalog("providers.json", "providers") or {}
    _speed_offers(offers, providers)
    groups = _group(offers, curated)
    page_ids = _page_ids(groups, curated)

    aliases = catalog("aliases.json", "aliases") or {}
    pointed: dict[str, list[dict[str, object]]] = defaultdict(list)
    for alias, spans in aliases.items():
        for span in spans:
            pointed[span["canonical"]].append(
                {"id": alias}
                | _present(
                    from_=span.get("from"), to=span.get("to"), url=_https(span.get("citation"))
                )
            )

    # two models of one maker that a seller gives one name: the plainer id keeps it, the other
    # goes by its id
    titles: dict[str, str] = {}
    taken: set[tuple[str, object]] = set()
    for group, page_id in sorted(
        zip(groups, page_ids, strict=True), key=lambda pair: _plainness(pair[1])
    ):
        keys = [(offer.source, offer.model_id) for offer in group]
        listed = sorted({curated[key] for key in keys if key in curated})
        name = _model_name(group, mapping[listed[0]] if listed else None, page_id)
        maker = next((offer.maker for offer in group if offer.maker), None)
        titles[page_id] = page_id if (name.lower(), maker) in taken else name
        taken.add((name.lower(), maker))

    built = []
    names: dict[str, set[str]] = defaultdict(set)
    updated = max((str(offer.newest["observed_at"]) for offer in offers), default="")
    for group, page_id in sorted(zip(groups, page_ids, strict=True), key=lambda pair: pair[1]):
        kind = _kind(group)
        name = titles[page_id]
        keys = [(offer.source, offer.model_id) for offer in group]
        canonical = sorted({canonical_of[key] for key in keys if key in canonical_of})
        built.append(
            _present(
                id=page_id,
                name=name,
                maker=next((offer.maker for offer in group if offer.maker), None),
                kind=kind,
                aliases=[alias for key in canonical for alias in pointed[key]],
                offers=[_offer(offer, kind, updated) for offer in group],
            )
        )
        known_as = {name, page_id, *(offer.name for offer in group)}
        known_as |= {offer.raw for offer in group}
        known_as |= {str(alias["id"]) for key in canonical for alias in pointed[key]}
        for spelled in known_as:
            names[_spelled(spelled)].add(page_id)

    sources = sorted({offer.source for offer in offers})
    found = {
        unit
        for model in built
        for offer in model["offers"]
        for entry in offer.get("history", [])
        for prices in (entry, *entry.get("conditions", []))
        for unit in prices.get("prices", {})
    }
    fees = {name for row in rows for name in row.get("fees") or {}}
    kinds = Counter(str(model["kind"]) for model in built)
    makers_of = {}
    for model in built:
        maker = str(model.get("maker", ""))
        words = (maker, _title(maker), site_names.MAKER_NAMES.get(maker))
        makers_of[model["id"]] = {_spelled(word) for word in words if word}
    page = {
        "page": PAGE_VERSION,
        "updated": updated,
        "currency": "USD",
        "units": _units(found, fees),
        "kinds": {
            kind: site_names.KIND_NAMES.get(kind, _words(kind)) for kind, _ in kinds.most_common()
        },
        "sellers": {
            source: _present(
                name=providers.get(source, {}).get("name")
                or site_names.SELLER_NAMES.get(source, source),
                maker=_maker(providers.get(source, {}).get("vendor")),
            )
            for source in sources
        },
        "makers": {
            maker: site_names.MAKER_NAMES.get(maker, _title(maker))
            for maker in sorted({str(model["maker"]) for model in built if "maker" in model})
        },
        "models": built,
        "rules": _rules(catalog("billing-rules.json", "rules") or [], names, makers_of),
        "files": _files(out),
    }
    sample = _sample(out)
    if sample:
        page["sample"] = sample
    return page
