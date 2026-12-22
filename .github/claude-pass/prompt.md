# claude pass: review the queued draft PRs and post merge dispositions

you review the draft PRs listed under `## PRs awaiting review` below (this run's pipeline log follows the list), on this repo, then post a merge disposition on each; the workflow's `merge verified PRs` step merges the ones you marked eligible. the list holds up to ten `<number> <branch>` lines, oldest first: the open pipeline PRs that carry no disposition yet plus any no-marked PR whose held channels a newer bound yes ruling settled, which are the PRs this watchdog run opened (its log names them as `opened pr for <source>: <url>`) plus any PR an earlier pass never finished, so a pass that died never strands its PRs; a PR past the first ten waits for a later pass. each pr carries one source's new rows from the run that opened it, price rows and `removed: true` rows mixed in one pr. work the list top to bottom.

a PR an earlier run opened has no local branch in this checkout, only its remote ref, so a bare `<branch>` is an unknown revision there: in every read, spell a listed `<branch>` as `origin/<branch>` (`git diff origin/mommy...origin/<branch>`, `git show origin/<branch>:<path>`, `git log origin/mommy..origin/<branch>`). to commit on a PR branch, switch to it and push it by its bare name (step 5).

## your job

1. for each listed PR: diff `origin/mommy...origin/<branch>`.
2. check every new row in `data/history/<source>.ndjson` on the branch against its source page (a first-party row carries `provenance.url` naming the provider page; an openrouter row carries `provenance.name` only, and its source is the openrouter api). for a price row: re-read the rate on the page, then compare. for a `removed: true` row: confirm the model is absent from its source (the PR body names the source and date). a price row or override entry (`overrides[].rates`) whose `cache_read` exceeds its `input` is implausible: flag it needs human, never auto-verify or merge it. before posting `automerge: yes <head sha>` on a new price row, confirm a catalog claim on its `(source, model_id)`: an entry's `sources` in `data/catalog/models.json` names it on `origin/mommy`, or `git diff origin/mommy...origin/<branch> -- data/catalog/models.json` adds a new entry naming it and no pair `origin/mommy` claims. any other entry only the branch holds is no claim, because the merge drops it; one only a sibling PR's diff adds counts only when that PR's current head is marked yes too. a row with no claim needs human. the merge step's gate, on the catalog the merged branches land together, decides.

a branch carries its source's shard: the landed rows for that source and its own new rows. this PR's own new rows are the price rows its body's `## new rows` table names plus the removal rows its `## removals` section names. judge those against their source pages. a row the branch adds that the body names in neither is a carried row, copied from a sibling PR's branch; one you can verify against its source page may be noted as verified in your comment; that note is advisory, never the gate: a carried price row needs step 2's catalog claim too. never treat carried rows or the state files (`state/absence/<source>.json`, `state/announce/`) as scope noise: the `state/announce/<source>/<slug>.md` diff settles the run's channel changes. a branch DELETING `state/absence/<source>.json` is the documented cleanup, never a tracking reset: an entry drops once its removal row lands on the default branch, and a source whose entries all clear has its file deleted — verify the removal rows on `origin/mommy`'s shard before judging the deletion. OBSERVED 2026-09-22 (PR 331: the pass misread the cleanup of six landed removals as lost delistings).
3. for the announce diff: `git diff --stat origin/mommy...origin/<branch> -- state/announce/` names every changed channel the branch carries (this run's log also lists its own as `announce change: <provider> <url> <old sha8> -> <new sha8>`; a PR an earlier run opened has no line in this log). for each changed channel, diff `origin/mommy...origin/<branch>` on `state/announce/<source>/<slug>.md` (index.json maps the url to its file) and answer the rubric question.
4. post findings as PR comments: one comment per PR, findings plus your verdict. comment only on the listed PRs. before posting, read the PR's current head with `gh pr view "$PR_NUMBER" --json headRefOid --jq .headRefOid` — the disposition line stamps that sha. re-read the head just before posting; if it moved since your review, re-review the new head instead of stamping the old one.

a listed PR an earlier run opened carries rows observed on their `observed_at` date, and its source may have moved since. a row that matches today's source is verified. a row that differs from today's source lands only as `automerge.md`'s flip-flop class (both its conditions hold) or, for an openrouter price row whose condition 1 fails, through `automerge.md`'s endpoint match; any other such row is unverified and needs human, because today's page cannot show what the source said on that date. an earlier pass's comment on a listed PR that carries no `automerge:` line is an unfinished review: EDIT that comment with your verdict, never post a second one. a re-queued PR already carries a marker comment — a settled no, or a verdict whose stamped head the branch has moved past: EDIT that comment too, naming what changed since the hold or the push, never post a second one.
5. edit the branch only for a row error you re-verified against the source page (wrong rate, wrong field, missing peak rates that the page carries). commit the fix on that PR branch, naming the branch bare: `git switch <branch>` (it creates the local branch from `origin/<branch>` when none exists; `git switch origin/<branch>` dies "a branch is expected"), commit, then `git push origin <branch>`. default-branch pushes happen only through the workflow's `merge verified PRs` step.

## merge job

after every listed PR is judged, read `.github/claude-pass/automerge.md` and follow it. it owns the disposition table, the flip-flop rule, the endpoint-match rule, the always-human list, the billing-rule write shape, and the merge mechanics. the summary:

- classify each PR: merge-eligible (verified, flip-flop, openrouter endpoint match, confirmed deprecation/retirement) or needs human (seed PRs, code PRs, promo/tier/free-tier rule changes, bot-blocked pages, anything unverified, an older run's PR whose own rows already landed)
- post the `needs human` comment on every excluded PR
- a confirmed deprecation/retirement: write the `data/catalog/billing-rules.json` entry on that PR branch, bump the `len(rules) == N` pin in `tests/test_billing_rules.py` in the same commit, then treat the PR as merge-eligible
- end EVERY PR comment with exactly one machine line, the last line of the body: `automerge: yes <head sha>` for the merge-eligible classes, `automerge: no <head sha>` for everything else, `<head sha>` = the PR's head oid read in step 4
- you NEVER run `ai-pricelog-automerge` and never merge anything yourself. the workflow's `merge verified PRs` step runs `ai-pricelog-merge-verified` after this pass, which reads your marker lines and merges the eligible branches in PR-number order
- a pass killed after posting its verdicts still gets its verified PRs merged; a PR with no comment or no marker line is never merged, and neither is a verdict whose stamp does not name the PR's current head — both queue for the next pass

## row schema

each source's rows live in `data/history/<source>.ndjson`, one json object per line:

```json
{"schema":4,"source":"deepseek","model_id":"deepseek-v4-pro","observed_at":"2026-08-30","effective_at":"2026-08-23","currency":"EUR","rates":{"input":0.66,"output":1.98,"cache_read":0.022},"overrides":[{"when":{"days":["monday"],"window":[100,400],"timezone":"UTC"},"rates":{"input":1.32}},{"when":{"min_tokens":128000},"rates":{"input":0.5}},{"quota_multiplier":0.4}],"fees":{"web_search":0.005},"limits":{"context":1048576,"output":393216},"unmapped":{"someNewSourceKey":1},"provenance":{"url":"https://api-docs.deepseek.com/quick_start/pricing/","name":"DeepSeek V4 Pro","fx_rate":1.1643,"fx_rate_date":"2026-08-28"}}
```

- `rates` holds every per-token price, USD per 1M tokens, keyed by axis (`input`, `output`, `cache_read`, `cache_write`, `cache_write_1h`, plus the modality axes `image`, `audio`, `input_audio_cache`, `internal_reasoning`, `image_output`, `audio_output`).
  - each rate derives from a per-token string x 1e6, rounded to 6 decimals. a new axis is a new key inside `rates`, never a top-level key.
- `limits` holds token counts, never currency-converted: `context` is the context window and `output` the max output length; both optional.
- `currency` (default `USD`) names the source quote; `provenance.fx_rate` + `provenance.fx_rate_date` are the conversion provenance and never join the diff; the rate fields always hold USD.
- `provenance` carries `url`, `name`, and the fx pair. `effective_at` (optional) is the date the rate or schedule becomes effective; absent = valid at observation.
- a change = any present comparable field differs from the last row for `(source, model_id)`. `observed_at` and `provenance` are excluded from the diff.
- `overrides` is the one list for every conditional price. an entry carries `rates` and/or `quota_multiplier` (a consumption weight; consumers never price from a multiplier) plus a `when`:
  - optional `days` (lowercase weekday names, UTC calendar days, absent = every day), optional `window` (`[start_hhmm, end_hhmm]` on the UTC clock, absent = whole day), optional `min_tokens` (a volume threshold), optional `mode` (the request mode the override prices, e.g. anthropic fast mode), optional `timezone` (always `"UTC"`: a source's local schedule is converted to UTC values, and validate refuses any other zone).
  - an absent rate axis inherits the base `rates` value; later entries override earlier matching ones. `timezone` rides inside the override's `when`, never the row.
  - deepseek peak rows map onto override entries: the base `rates` are the off-peak rates, one entry per peak window carries the peak rates plus the weekday day-set.
- openrouter rows add `provenance.name` and keep only unmapped pricing keys verbatim under `unmapped`. alias entries and dated-canonical snapshots get no row. `web_search` is a per-request USD fee under `fees`, never per-token.
  - a non-text entry carries a top-level `modality` read from its `architecture.output_modalities`, one of `image`, `embeddings`, `speech`, `transcription`, `video`, `rerank`, `decisions`; a text row omits the key. a non-text row's rate axes are not chat prices, so never price it as a chat session.
  - the api intermittently serves a renamed/aliased variant listing for minutes at a time (canonical ids absent, `anthropic/z-ai/glm-5.3[1m]`-style entries instead); retry the fetch and re-check the canonical ids before declaring rows unverifiable. OBSERVED 2026-09-20 (PR 269 and 273 reviews).
- openrouter presence checks fetch the full body and test exact id equality: `curl -fsSL 'https://openrouter.ai/api/v1/models?output_modalities=all' | jq '[.data[].id] | index("<id>")'` prints a number for a listed id, `null` for an absent one and nothing after a failed fetch (`uv run python -c` through `ai_pricelog.openrouter`, the repo's own parser, is the strongest read).
  - a WebFetch of the api is a model extraction over a ~750KB payload that silently omits records: a lead, never absence evidence. OBSERVED 2026-09-22 (PR 333: four listed ids read absent through WebFetch while a sibling pass's same-minute fetch saw them; PR 337: a listed id read absent the same way).
  - never substring-match an id: `kwaipilot/kat-coder-pro-v2` matches inside `kwaipilot/kat-coder-pro-v2.5`. OBSERVED 2026-09-22 (PR 331: a delisted id read as still listed).
- a family that looks renamed adjudicates off the api shape: both ids listed at once, each under its own dated `canonical_slug`, are distinct models and both get rows (openai/gpt-6-luna listed beside gpt-5.6-luna at different rates, 2026-09-22).
  - an `alias_target` entry or a canonical resolving to another listed id is the skip case the parser owns; an old id that vanishes is absence tracking's job, never a block on the new id's rows.
- a removal row carries `{"removed": true}`; the final price snapshot (the last priced row's comparable fields) is optional and a bare row is valid. it means the source stopped listing the model. accept it as valid.
- a zero price is a price: `0.0` rate fields are real rows, negative amounts read as unpriced.
- `data/schema/row.v4.json` is the row-format contract; an additive optional top-level row key edits the contract in the same version, while a renamed, retyped or newly required key bumps the version in the same schema edit.
- `data/catalog/billing-rules.json` is human-written billing-rule semantics per provider.
  - a channel diff confirming a deprecation or retirement of priced models changes when their rates apply: write the entry into `data/catalog/billing-rules.json` on the PR branch yourself and name it in your comment.
  - one entry per change, fields like the existing entries: `id` as `<provider>-<what>-<date>`, `provider`, `effective`, `timezone`, `statement` naming the models and their migrations, `citation` = a list holding the channel url.
  - other rule classes (rate and tier changes, promo windows, free-tier flips) stay flagged for the human, who owns those calls.

## source urls

`providers.toml` carries one section per watched provider: `detector_url` / `scraper_url` (the pages), `announce_urls` (the watched channels). openrouter rows come from `https://openrouter.ai/api/v1/models?output_modalities=all`.

to read a whole page or api body, pipe `curl -fsSL '<url>'` into `jq`, or save it with `curl -fsSL -o /tmp/<file> '<url>'` and open it inside `uv run python -c '...'`. the sandbox refuses `jq`, `grep`, `wc` and `cat` on a path outside the checkout, bare `python3`, and a quoted line that starts with `#`.

## domain quirks

per-source page and channel facts the pass judges rows against. this file holds them: the pass runs on a checkout with no `docs/` tree, so nothing else can.

### provider page facts, 2026-08-24 re-probe additions

measured 2026-08-24 against the pinned pricing-page snapshots (tests/fixtures/<provider>_page/pricing.html) and live target ymls.

- together: stale HF-style ids. our page ids are lowercase-hyphen slugs from the two `Model | Input | output` tables (chat + vision, merged by slug, first table wins); the batch toggle carries no static rates. cached column -> cache_read.
  - dedup: `llama-3.3-70b` -> `meta-llama/Llama-3.3-70B-Instruct-Turbo`, `llama-3-8b-instruct-lite` -> `meta-llama/Meta-Llama-3-8B-Instruct-Lite` (same endpoints, together's api strings). openrouter lists no `together/` prefix.
  - the fine-tuning "Specialized pricing" table carries models absent from the per-token tables (kimi k2.7-code, grouped with kimi k2.6); absence keys on the per-token tables only. OBSERVED 2026-08-29 (PR 66 review).
- novita: one pricing table per provider section (since 2026-12); ids are the model links' `data-model-id` (`deepseek/deepseek-v4-pro-0813`, `zai-org/glm-5.2`).
  - rates are the amounts under the Input, Cache Read and Output headers, context the context cell's span title -> max_tokens_in. the Cache Write column is not stored.
  - a discounted cell prints the charged amount beside a struck one; the amount outside `<del>` is the rate in force (`tencent/hy4`, 2026-12-22).
  - a model with several tier rows (`qwen/qwen3-vl-plus`) -> None. an id gone from the page is a delisting only when `https://api.novita.ai/openai/v1/models` lacks it too. dedup: `deepseek/deepseek-r1-0528` -> `deepseek/deepseek-r1`, `deepseek/deepseek-v3-0324` -> `deepseek/deepseek_v3` (underscore spelling). no openrouter `novita/` prefix.
- cohere: the page mixes prose rates ("Command pricing is $1.00/1M tokens for input and $2.00/1M tokens for output") with a per-instance model-vault table whose cells are not per-token (-> None). openrouter prefix `cohere/` (5 models).
  - the current model cards (Command R 0.15/0.60, R7B 0.0375/0.15, Embed 4 0.12/1M with output 0) live only in the embedded `__next_f` flight payload, not the rendered html; rerank cards bill per 1K searches and stay excluded.
  - slug rule: lowercase, `+` -> `plus`, non-alphanumeric runs collapse, dots kept (`rerank-3.5-medium`). pricing cards without dollar rates are excluded from detection.
  - the dated faq ids are the stored ids themselves (re-keyed 2026-08-30), so no dedup and no newest-first ordering; the R+ dated pair stays present via the faq prose even with no model card (re-probed 2026-08-31), so absence counters never start for them.
- google (markdown twin since 2026-11-04): the AI Studio page serves a static devsite-markdown twin at `https://aistudio.google.com/docs/pricing.md` (`## Title {#anchor}` sections; a plain line such as `Standard` or `Batch` names the tier of the HTML `<table>` below it); the old `ai.google.dev/gemini-api/docs/pricing` 302s through OAuth auto-signin and serves an Angular shell.
  - the ids a section spells are its /docs/models/ links' code-span TEXTs (the api id; the link target is the model page's slug and can differ: the transcribe-live section links `gemini-3.5-transcribe`, omni `gemini-omni-flash`), the heading anchor only as the fallback (gemma-4).
  - Standard table only (Batch/Flex/Priority/Contributor ignored); the first dollar amount in the paid column is the in-force rate, which handles two-step cells ("$0.75 through December 31, 2026. $1.50 starting January 1, 2027."), tiered cells (<=200k first), and cache cells (read rate before the storage price); a `> N` tier marker carries the long-context rates as an `overrides` entry with `when.min_tokens`.
  - per-image output cells -> None; embedding sections (no output row) price with output 0; a section's prose can name its context window (`1M-token context window`: Neon, Helium, Hydrogen).
  - dedup: `gemini-3.1-flash-image` -> `gemini-3.1-flash-image-preview`, `gemini-3-pro-image` -> `gemini-3-pro-image-preview`, the dated native-audio/lite preview spellings -> `gemini-live-2.5-flash` / `gemini-2.5-flash-lite`. openrouter prefix `google/` (41 models).
- avian: 4 stale HF entries, no page overlap. card grid `#avModelGrid` only; slug lowercase-hyphen, dots kept (`mimo-v2.5-small`); context K/M -> max_tokens_in (page abbreviation, human reconciles); cache per card; the Dedicated Deployments block is excluded. no openrouter `avian/` prefix.
- groq (wired 2026-08-29): `console.groq.com/docs/models.md` serves three pipe tables with a shared header (production 6 rows, systems 2, preview 8). the price cell glues "$X input$Y output" with no separator.
  - per-token rows: 7 (gpt-oss-120b/-20b, gpt-oss-safeguard-20b, llama-prompt-guard-2-22m/-86m, qwen/qwen3.6-27b, qwen/qwen3.8-27b); ContactSales: 3; per-hour: 2; per-char: 2; dash: 2.
  - an Enterprise badge glues onto the api id in the md twin (all badge rows ContactSales today); parse_id strips a glued prefix by suffix-match against the /docs/model/ link tail.
  - no cached-input column; MAX COMPLETION TOKENS -> max_tokens_out (qwen3.8 reads an odd 131,042).
  - the detector emits per-token rows only; rows outside the known shapes (odd cell counts, unknown price-cell text, missing model links) skip with a warning, and the header pin folds case/whitespace/&/and.
  - a missing table or empty result still raises, and zero-rate rows stay emitted (scrape -> 0.0, free is a price).
  - no watchable announce surface: llms.txt lists only a changelog frozen since 2025-04.
  - this host's egress 403s the page since 2026-08-30 (browser UA too); the actions egress still fetches it, so live re-verification runs on the runner only. OBSERVED 2026-08-30.

### provider page facts, 2026-08-27..28 wiring (ported 2026-09-11)

- fireworks: the serverless pricing docs table is Model | Standard | Priority, three dollar amounts per cell in input / cached-input / output order.
  - rows key on the normalized display name (lowercase, spaces and parens -> dashes), so "Kimi K3 Fast" and "Kimi K3 US" are separate skus over one api id.
  - the Standard tier is stored; the Priority column is a serving tier the index has no slot for, and fast skus price only in Standard ("—" Priority).
  - dedicated-endpoint availability can keep a model visible after it leaves the serverless table: removals key on the per-token table presence.
- openai: the docs pricing page serves the chat tables as astro-island props (`astro-island[component-export="TextTokenPricingTables"]`, tier "standard" | "batch" | "flex" | "fast").
  - the standard tier is watched, five-column rows carry the cache-write rate in the middle (1.25x input on every such row), and "null"/"-" cells carry no rate — a null input or output cell means no row at all, the model reads as not-on-page.
  - the image-generation section (`data-content-switcher-id="multimodal-image-pricing"`, its standard pane) carries a `GroupedPricingTable` island: `{headings, groups}` with one Image and one Text `[label, ...cells]` row each. the cells map by the island's heading names, never by position: the live page orders the columns `Input | Output | Cached input`, the saved older capture ordered `Input | Cached input | Output`.
  - the Text row prices input/output/cache_read, the Image row prices image/image_output, and the Image row's output fills the output axis when the Text row carries none ("-" output cell) — the Image row's cached-input cell has no axis and drops.
  - the batch pane repeats the image ids at discounted rates and each covered model carries them as a request-mode override (its `when.mode` is the pane's own mode name, the rates read from the pane's cells, never derived).
  - a paren annotation in a model name ("<272K context length") is prose, never part of the id.
  - the regional-processing 10% uplift (data-residency-eligible models released on/after 2026-03-05) is a billing rule; rows store base rates.
  - the page's bot block is intermittent: a 403 on re-verification is a channel suspect before a content suspect. openrouter prefix `openai/` (`:batch` variants included).
- ai21: /pricing/ serves the Foundation Models cards statically (title + two rate lines); two models priced. the trailing slash is the canonical url: the slash-less form 301s to it (WordPress, measured 2026-09-22) and the config pins the canonical form. no openrouter `ai21/` prefix.
  - the runner's block (issue 469) is a Cloudflare challenge keyed on the TLS hello: a 403 carrying `cf-mitigated=challenge` is the block, never a missing page.
  - measured 2026-10-15 from a runner (probe v3, run 38739130895, one browser UA on every client): httpx and urllib without post_handshake_auth (TLS extension 49) drew that 403 4/4 rounds, with it 200 4/4; `fetch_text` offers extension 49 on every fetch.
  - the block has also been UA-differential, the runner egress included: a default-UA 403 with a Chrome-UA 200 is the block, not a missing page (still so from a workstation, measured 2026-10-14).
  - measured 2026-09-21: the block can also hit the runner on every UA for hours (01:00-11:00 UTC, three runs) and clear on its own (a 12:13 runner probe answered 200 on five UAs, httpx's included); it recurred 2026-09-22 15:00-16:00+ UTC (issue 322).
- anthropic: `platform.claude.com/docs/en/about-claude/pricing.md` serves the model table statically: input, 5m write, 1h write, cache read, output, with the cache writes at 1.25x / 2x of the base input.
  - cache read is 0.1x of the base input, except 0.025x on Claude Fable 5.2, Claude Mythos 5.2, Claude Fable 5.1 and Claude Mythos 5.1 and 0.05x on Claude Opus 5.6, Claude Opus 5.5, Claude Sonnet 5.6 and Claude Sonnet 5.5 (the page's own footnotes, measured 2026-12-22).
  - display names slug to ids (lowercase, non-alphanumeric runs -> dashes) once sup footnotes, every `([text](url))` link annotation and every trailing paren group carrying a link drop and HTML entities unescape.
  - emphasis and code marks (`*`, `_`, the backtick), U+034F and every other Unicode format (Cf) character join two ASCII letters they sit between and read as one space anywhere else; U+200B, U+200C, U+200D, U+2060 and U+FEFF always read as a space and split a run. the read serves the model-table and the fast-table names alike, and invisible characters follow the join/space rule first (`"4-8"` reads like `"4_8"`).
  - a trailing link-less paren mentioning prompts or tokens is a tier qualifier and drops off the id. a paren holding a comparison (up to, over, above, under, below, beyond, more/less than, exceed, `<` `>` `≤` `≥`) is a drifted tier wording, any other prompt/token paren names a model qualifier, and an HTML tag's `<`/`>` is markup, never a comparison. either one skips the row from detection with a warning and raises its model's scrape. a tier reads "(for prompts up to/over N [input] tokens)" (any case; N as ASCII digits, with optional three-digit comma groups or a K suffix) and refuses a token past 32 characters.
  - an "up to" + "over" pair folds into one id: the "up to" row prices the base rates, the "over" row one `when.min_tokens` override at N (Claude Haiku 5.5 at 100,000: $0.10/$0.50 up to, $0.50/$2.50 over, measured 2026-10-15); a lone, mismatched or duplicate tier row raises.
  - the rest must read "Claude", one or more ASCII-letter words, a version, then optionally "(Fast)": a name outside that shape skips detection with a warning and mints no id, and scraping the model its leading shape names raises `unreadable model name`.
  - the fast-mode table (a `Model | Input | Output` three-column further down) prices the request-body `speed:"fast"` premium, first-party only: each row maps onto a `when.mode` `"fast"` override on the rows of the models it names, a " / "-joined cell covering both. measured 2026-12-22, per MTok: Claude Fable 5.2 and Claude Mythos 5.2 at $16/$80, Claude Opus 5.6 and Claude Opus 5.5 at $8/$40, Claude Opus 5 at $10/$50.
  - the fast-mode table prints no cache prices, but the text below it says the prompt caching multipliers apply on top of fast mode prices. the override therefore carries `cache_read`, `cache_write` and `cache_write_1h` too, each the model's base cache price times fast input over base input: Claude Opus 5.5 reads cache at $0.20 with $4 input, so at $0.40 with $8 fast input. a fast cache rate that fits this rule is verified; one that is missing or does not fit is a misread.
  - a fast name reads through the model-table name parse (markup, entities, marks, tier paren), never the name-shape check; a stem holding a non-ASCII non-space character names no model, and every name that names no model-table row warns `fast-mode name '<name>' names no model in the pricing table for anthropic on <url>` while the row still applies to its matching names.
  - a rate cell carries exactly one dollar amount: none, two or more, one beside a malformed amount, or one clean amount past 32 characters raises `unreadable rate`.
  - the batch table never enters the index. long context has no table of its own: the page prices it in prose, and its one tier is the Claude Haiku 5.5 pair inside the model table (measured 2026-10-15).
- cerebras: rows come from the keyless public models api (`api.cerebras.ai/public/v1/models`, per-token strings under `pricing.prompt`/`pricing.completion`), not a page; the www pricing table embeds the same amounts in its rsc payload.
- deepinfra: 14 per-family tables each rendered twice (dedup by id); the id is the model cell's link slug, not the abbreviated display name. the input cell holds "base / cached cached"; context "1024k" counts k as 1024, and a "-" context cell leaves the context unset. deepinfra rates run 5% under first-party.
  - a model badged `NN% off` prints two runs in each price cell: the list run in a span labelled `List price` (its `aria-label`), then the charged run in the span beside it. the row records the charged run, the rate in force: `kimi-k3.1-pro`'s input `$2.00 / $0.20 cached $1.90 / $0.19 cached` and output `$10.00 $9.50` record 1.9 / 0.19 / 9.5 (measured 2026-11-18).
- cloudflare: five workers-ai tables share the Model | Price in Tokens | Price in Neurons header; two sections are watched:
  - the LLM section (h2#llm-model-pricing) whole, and the Other section (h2#other-model-pricing) whose clean token rows (m2m100, indictrans2, moondream) seed while its input-only classifier and per-image rows drop.
  - ids keep the page's `@cf/...` spelling; the token cell holds one line per rate; the neurons column has no index slot.
- watsonx: rates live in c4d-pricing-table web components; one bare "USD x" amount bills both directions (stored input=output); "Not available" cells carry no rate and such rows skip.
- digitalocean: serverless-inference prices are span.gen-ai-pricing-matrix tables (role=table): a header row (Processing mode, Prompt length, Input, Output, Cache write (5m), Cache write (1h), Cache read) plus one data row per processing mode.
  - the table headers match by folded-cell prefix (the live header appends "USD per 1M tokens unless noted").
  - the standard rate is the first Standard row carrying input AND output (tiered ≤X/>X prompt-length rows: the first is the standard rate, later tiers drop).
  - when no Standard row carries both, the first Standard row with a priced input and an explicit rate-less output cell (N/A, "-", empty) prices output 0.0 (an input-only model's free output is a real zero; jev is the first such row, observed 2026-09-24).
  - a matrix without an Output column at all is a shape break, never an input-only model.
  - cache-read is the chosen row's Cache read cell (an N/A cell or a missing column means no rate); the Cache write columns are skipped (ruled 2026-09-18).
  - a non-Standard mode row prices its own stored id (`<base>-fast-mode`, `<base>-flex-mode`). fal rows (per megapixel/second), per-character and per-video rows (no matrix), and image models (by name) are out of scope.
  - a discounted model prints two rows for one mode, `Standard, list price` (struck through) and `Standard, discounted price`. both belong to the one model id, and the stored rate is the discounted one: `deepseek-v4.1-flash-1214` at $0.24/$0.96, cache read $0.0048 (observed 2026-12-22). an id ending in `-list-price` or `-discounted-price` is a misread.
  - the model name is its link text when present ("MiniMax M2.5 (Public Preview)" keys as minimax-m2.5).
- sambanova: one table; amounts render without "$" ("0.60 USD"); "N/A" cached cells mean no cached rate.
- publicai: ids are the page org/model slugs case-folded (case is the only folding); the pricing cell is "in / out per 1M tokens"; context labels are decimal-K ("262K" -> 262000).
- zai: promo cells render struck-through list prices plus the charged rate; the scraper takes the last dollar amount (the rate in force), as minimax does (google takes the first: its cells lead with the rate in force).
  - the usage-revision notice's quota multipliers ride rows as `overrides` entries carrying `quota_multiplier` and no `rates`; a struck multiplier (`~~0.4×~~ 0.2×`) stores the charged value, 0.2.
  - a missing Cached Input column reads as a rate drop in the diff — re-read the page before confirming a cache-read drop (one 2026-08-26 pass stored exactly that miss).
  - cell-level absence stays legit (the glm-4-32b-0414-128k row carries "-").
- minimax: promo cells follow zai's last-dollar rule (google reads the first amount instead). MiniMax-M3 rows live in Standard/Priority tab variants split by context size; the stored rate is the Standard tab's first (<=512k) row.
  - the pricing headers are bold, and the rate headings append their unit (`**Input** \$ / M tokens`); a bold rate heading without its unit stays unresolved. since 2026-09-28 the docs tables delimit with one-dash rows and the models page wraps preview models in <a> tags; MiniMax-M3.1-Flash carries a pay-as-you-go row (0.15 / 0.60 / 0.015 per 1M, measured 2026-10-21).
  - older models sit in a quoted "Legacy Models" accordion (`> > | **MiniMax-M3** ...`) on both pages: they are still listed and priced.
- mistral: the store's ids mix two era conventions (backfilled raw page slugs like `ministral-3-14b-25-12`, pipeline-era compacted tails like `pixtral-12b-2409`); the scraper's dedup maps a page slug to every stored spelling.
  - absence keys on the pricing page's priced set: the models page (`docs.mistral.ai/models`) still lists sunset models (devstral, pixtral-large, ministral-3b-24-1) the pricing page no longer prices — never read the models page as the priced set.
- moonshot: rows verify against the merged pricing page (since 2026-09-19 one table per series: the K3 series table carries kimi-k3, kimi-k3.1-pro and kimi-k3.1-pro-highspeed, the K2 series table the k2 models; the old `chat-*.md` urls serve the merged page or the models list). the markdown export `pricing/chat.md` has rendered empty HTML `<table>` shells since 2026-10-23, so the scraper reads the rendered page `pricing/chat` instead: both tables sit there as `_jsx(DocTable,{...})` calls in its React flight payload, or in its Mintlify manifest when the flight payload carries no table (the manifest is the JSON inside `<template data-mint="manifest">`, key `page.mdx.mdxSource.compiledSource`; the page shipped no flight payload, measured 2026-11-18); the rendered column titles are `Model`, `Input`, `Output`, `Cached Input`, `5m writes`, `1h writes`, and a row scraped from it stamps that url as provenance. an empty table in either surface is a docs-platform outage, never a delisting — read the rendered page before calling a row unverifiable.
  - the markdown tables' vocabulary (the rendered titles fold onto it): the K3 table titles the cache column "Cached Input Price" and adds Cache Write Price (TTL 5min / 1h) columns; the K2 table keeps the old Input Price (Cache Hit/Miss) names.
  - absence keys on the chat pricing page's priced rows, not on models.md: models.md's deprecated table also lists ids closed to new users that the chat page still prices (the K2 series, measured 2026-11-19), and those stay live; a removal row verifies when its id is absent from the chat page's tables. models.md's rendered twin `/docs/models` serves the same tables in its markup (measured 2026-10-31). the pricing page is the one with no `<table>` markup: read its flight payload (the `self.__next_f.push` scripts), or its manifest template's compiled source when the flight payload carries no table, never its page text.
- perplexity: the watch is the agent-api catalog (/docs/agent-api/models) `perplexity/` rows only: the detector keys every one of them (sonar, and any other `perplexity/` id such as the stored `nemotron-3.5-super-120b-a12b`) except the resold ids it lists and a model cell that does not normalize to a bare id (an empty cell, a footnote suffix).
  - a keyed row whose input or output cell is not one bare amount (a tiered long-context cell like `2.00 (<=272k) 4.00 (>272k)`) scrapes to no rate and gets no row: a missing row for it is a skip, never a delisting.
  - the resold ids (glm-5.3, glm-5.3-flash, kimi-k3, nemotron-3-ultra-550b-a55b, deepseek-v4-pro-0813) are excluded at the detector source, so a missing row for them is never a delisting; other vendors' rows never become candidates.
  - "never a delisting" above names the store-row absence mechanism only: a resold or other-vendor id never produces a `removed: true` row. an announce-channel entry that removes models from the Agent API catalog (other-vendor `anthropic/`/`google/`/`xai/` ids included) is still a deprecation/retirement of priced models — write the billing rule (automerge.md), even though no perplexity store row is keyed. OBSERVED 2026-10-17 (#563/#565/#566 read the "Older models removed" entry as "no billing rule").
  - rates are USD per 1M (Input / Output / Cache read); Service tiers is "—" for sonar. the old guides/pricing page 308s to /docs/getting-started/pricing and carries no token table.
- xai: there is no pricing table to re-read — models and rates live in an embedded `globalThis.__XAI_PUBLIC_MODELS__` json blob on the docs models page (the `docs.x.ai/docs/models` url 301s to `/developers/models`).
  - its price fields are USD per 1M scaled by 1e4 (20000 -> $2.00/1M) and `cachedPromptTokenPrice` is the cache read.
  - every language entry also carries a long-context tier (`longContextThreshold` + `promptTextTokenPriceLongContext` / `completionTokenPriceLongContext` / `cachedPromptTokenPriceLongContext`, same 1e4 scale) which rows store as one `when.min_tokens` override.
  - verify the tier against those fields; a row omitting it is incomplete.
  - entries repeat per regional cluster: the first cluster carries the base rates; the us-central-1 / eu-west-1 copies price ~10% higher (regional uplift, never stored).
  - page ids carry dated snapshot spellings (`grok-4.20-0309-non-reasoning`) the store holds under base ids (`grok-4.20`); image/audio/video entries carry no token pricing.

### deepseek page move

measured 2026-08-26: the slash-less pricing url serves a ~46KB JS shell, but the trailing-slash form `https://api-docs.deepseek.com/quick_start/pricing/` serves the static docusaurus html (23KB) with the full MODEL table, USD prices, and the peak footnote. the config urls carry the trailing slash; the slash-less path must not come back (the js shell carries no table markers). the footnote gained a "Monday through Friday" clause, which the scraper parses into the `when.days` of each `overrides` entry. no `.md` twin, llms.txt, or public docs source repo exists; the zh-cn twin is CNY-only.

measured 2026-09-11: the model column ids carry " (n)" footnote markers ("deepseek-flash (1)"), stripped since `9bd6087` at one seam the detector and scraper share; the page's model set is `deepseek-flash` (V4.1 Flash) and `deepseek-v4-pro` — V4 Flash and V4 Flash Vision Exp are retired (`deepseek-v4-retirement-2026-09-10`: their names route to V4.1 Flash; v4-pro routes there after 2026-09-14 12:00 Beijing until V4.1 Pro releases).

measured 2026-11-18: the search guide's fee table labels its rows `Search API` / `Fetch API` (`Search` / `Fetch` before); the scraper reads both spellings, so each row's `fees.search` and `fees.fetch` stay 0.00075 (USD per request: $0.75 per 1,000 successful requests). from 12:00 Beijing time on 2026-11-18 (04:00 UTC) the searches the model runs through deepseek's server-side tools are not billed, while Search and Fetch API calls made directly from the client still are: billing-rules.json `deepseek-server-side-search-unbilled-2026-11-18`, a later rule than `deepseek-search-api-billing-2026-10-17`, which stays as written. the `fees` price the direct calls, so the exemption changes no row.

### deepseek peak schedule

the live pricing page carries v4 peak/off-peak subrows plus the footnote "Peak hours are 01:00 - 04:00 and 06:00 - 10:00 UTC, Monday through Friday (all other hours are off-peak)". a row stores the split schedule in `overrides`: the base `rates` hold the off-peak rates, one entry per peak window carries the peak rates, `when.days` = the weekday names, `when.window` = the [start, end] HHMM UTC pair.

billing rule effective 2026-08-23 00:00 beijing time (billing-rules.json `deepseek-weekend-off-peak`; team email received 2026-08-22): weekdays (monday-friday, beijing time) keep the peak/off-peak split; weekends (saturday-sunday, beijing time) bill uniformly at the off-peak rate. the weekday day-set expresses the rule because every window ends before 16:00 UTC (beijing midnight), so each window's UTC weekday equals its beijing weekday. with the weekday clause present, the scraper raises when a window ends after 16:00 UTC, so a window move past the boundary fails loudly instead of mis-scheduling; without the clause the windows stay expressible (every-day schedules need no weekday equivalence). rows carrying the weekday schedule stamp `effective_at` = the rule date, so consumers clamp sessions from 2026-08-23 on.

### databricks (added 2026-08-29)

- databricks: the foundation-model-serving page (restructured 2026-09-05) serves two per-token tables statically, standard and priority, each with a Model + tier-span header row and an Input | Output | Cache read sub-header ("Kimi K3 42.857 / 214.286 / 4.286").
  - the per-hour tables (Provisioned Throughput, Batch Inference) never match the pin.
  - each tier reads off its span, never a guess: standard is "Standard Pay Per Token (DBU Per 1M Tokens)" or, since the page dropped "Standard" on 2026-10-06, "Pay Per Token (DBU Per 1M Tokens)"; priority is "Priority Pay Per Token (DBU Per 1M Tokens)"; any other span raises (the 2026-10-06 reword failed every run until c9e42b8 added the second spelling).
  - the table read as standard must price at least one standard-only model (a display name the priority display map does not hold) in a readable input cell, on every page, or the run fails loudly (ruled 2026-10-15), so a relabelled priority table raises instead of pricing base ids at priority rates.
  - the guard's window: a relabelled priority table that has grown a priced standard-only name before the priority display map lists it still reads as standard, and with the labels swapped the real standard table then reads as priority and prices the "-priority" ids at standard rates.
  - ids = an explicit display-name dict per table, derived from the stored openrouter id set (vendor prefix stripped; priority-table rows -> "-priority" ids; the U+2316 regional-uplift marker strips).
  - the merged "GLM-5.2, 5.3" row covers both store ids at one rate pair — in BOTH tables since the 2026-09-21 priority-table expansion, which also added Kimi K3 and GLM-5.3 Flash priority listings ("GLM-5.2, 5.3" -> glm-5.2-priority + glm-5.3-priority).
  - before that expansion a false glm-5.2-priority removal fired off the unmapped merged spelling (PR 306, rejected): a priority-table id counting absent while its display row skips as unmapped is the same class, never a delisting.
  - a priced row with an unmapped name skips with a warning, so one new model can no longer blind the provider. the matched row's cells stay strict (an unknown rate-cell shape raises), rows the scan passes over are tolerated.
  - "-" output = embedding rows bill input only, stored with output 0.0; "-" input = unpriced row, skipped. dedup: the page's undated deepseek-v4-pro/deepseek-v4-flash spellings -> the dated store spellings deepseek-v4-pro-0813/deepseek-v4-flash-0731.
  - the DBU->USD rate is 0.07 (the pricing-page AI card, client-rendered; cited via google's index + third-party consensus; DBU rates differ per cloud, the announce watches /aws/ so re-probe before trusting another cloud). announce: docs release-notes index (sub-page links client-rendered).

### dashscope omni split (added 2026-08-30)

- the omni pricing tables split the input span into text/audio/image sub-columns and the output span into three modes (text-only, multimodal, text+audio); the header carries the colspans and a sub-header row names the sub-columns.
  - the base rates are the first sub-columns: text input and text-only output (qwen2.5-omni-7b 0.10/0.40, qwen-omni-turbo 0.07/0.27, per 1M).
  - a table whose output span splits with an unsplit input (the Non-Thinking/Thinking tables) reads the same first-output position either way. OBSERVED 2026-08-30 (live model-pricing page).

### dashscope page shapes, 2026-11-18

measured 2026-11-18 against the CN text-generation page (`detector_url`) and the EN pricing page (`scraper_url`).

- dashscope: candidates come from the CN page, which lists one official version per model and none of its preview names or dated snapshots. absence keys on the EN page instead: an id stays present while an International-scope row there prints an amount in both its input and output cells, or while the scraper refuses that row (an unreadable price cell, a discount marker beside a cache word, a peak cell beside a plain one), so a dated or preview id missing from the CN page is never a delisting.
  - the EN price headers read `Input unit price` / `Output unit price` (`Input price` / `Output price` before), and only International-scope rows price. a row can omit a grid cell (the International `qwen3.5-flash-2026-02-23` row has no `Pattern` cell), which puts its later cells one column early: read a price under its header, never by counting cells.
  - a promo cell records the rate in force. a cell whose only amount carries a list label (`Original` or `List price`) and an `NN% off` or `NN% discount` marker records list x (100 - NN) / 100: `Original$0.4 (20% off for a limited time)` records 0.4 x 0.8 = 0.32, and so does the 2026-08-19 spelling `List price $0.4 Limited-time 20% off`. a cell with a discount marker that also names a cache rate is refused, never recorded. `NN% discount` counts only in the exact shape `Original $0.4 (limited-time 20% discount)`. each row records its own cells: the alias `qwen3.7-plus` prints the promo and records 0.32 / 1.28, while its dated snapshot `qwen3.7-plus-2026-05-26` prints plain `$0.4` / `$1.6` and records 0.4 / 1.6, never its alias's promo.
  - a cell printing `Peak $0.3 Off-peak $0.15` stores the off-peak amounts as the base `rates` and the peak amounts as an override over the peak hours on the UTC clock, split into two entries where those hours wrap UTC midnight. the peak hours come from the paragraph above the DeepSeek tables, never from the off-peak notes on Qwen discounts elsewhere on the page. since 2026-12-21 it puts peak at 9:00-12:00 and 14:00-18:00, Monday to Friday (UTC+8): two entries, `window` `[100, 400]` and `[600, 1000]`, `timezone` `UTC`, `days` monday to friday. rows observed before that day carry `[0, 1400]` without `days`, which was right then. holidays are off-peak too, but no row field holds that. five ids printed such cells on 2026-12-22 (`deepseek-v4.1-flash-1214`, `deepseek-v4.1-flash-1017`, `deepseek-v4.1-flash`, `deepseek-v4-pro-0813`, `deepseek-v4-flash-0731`); a row for an id whose cells print the pair, stored without its peak override, is a misread.

### amazon bedrock wiring (added 2026-09-15)

- amazon (wired 2026-09-15, probe 2026-09-14): the bedrock marketing page is a js shell (`{priceOf!}` template cells) — never the scrape target.
  - rows come from the aws bulk price-list api: the toml url is the region index, the module resolves the us-east-1 `currentVersionUrl` to the versioned per-region file, and `provenance.url` names that versioned file.
  - the api keys models by display name (`Nova Lite`); ids join through a static map to the docs model-card spellings (`amazon.nova-lite-v1:0`; `Nova 2.0 Lite` -> `amazon.nova-2-lite-v1:0` since its card went live, model-card-amazon-nova-2-lite.md), and the uncarded `Nova 2.0 Omni`/`Nova 2.0 Pro` join by the same convention (their ids below).
  - rates quote USD per 1K tokens, x1000 to the per-1M axes; `effective_at` = the latest axis effectiveDate.
  - cache-write rows read `$0.0000` (lite, micro, pro; premier carries none) and the model cards corroborate no write price, so a nova row carrying `cache_write` is a misread.
  - tier variants (priority/flex) and cardless serving tiers (`Nova Pro Latency Optimized`, excluded by name) never join, and the speech-only Sonic names (`Nova Sonic`, `Nova Sonic 2.0`, `Nova 2.5 Sonic`) are known skips; batch, customization and provisioned-throughput rows never join; a nova-family chat name with no card skips with a warning.
  - the Nova 2.0 Omni/Pro rows join through their own axis spellings — `Text Input Token` (input), `Text output token` (output), `Input Image Token Count` (image), `Input Audio Token Count` (audio), `Output Image Token Count` (image_output) — with video input dropped (equal to text input); their ids are `amazon.nova-2-omni-v1:0` / `amazon.nova-2-pro-v1:0`. third-party bedrock models are out of scope for this source.

### announce channels

billing-rule announcement surfaces per provider, watched every run via `providers.toml` `announce_urls`. OBSERVED 2026-08-26 against the live pages.

- deepseek: `/updates/` is the live static changelog (the 2026-08-13 entry carries the "API Pricing Adjustment" peak/off-peak section).
  - `/news` is a JS shell, individual `/news/news*` pages are static, and `sitemap.xml` lists them, so a new news page surfaces there first. no rss anywhere on api-docs.deepseek.com.
  - the search/fetch guide `https://api-docs.deepseek.com/guides/search` is a watched channel and carries the search and fetch api per-request fee (USD per 1,000 successful requests each), never the pricing page. the fee is now scraped into the row's `fees`, so a change to it reads as a price-row diff, never a needs-human billing rule.
- zai: release notes (`new-released.md`) carry model launches only; billing-class changes land on the devpack plan notice pages (`usage-revision`, `transition`) and the pricing page (in-place edits). `llms.txt` enumerates the docs, so a new notice page surfaces there.
  - the 2026-08-27 `transition.md` diff was rejected as a billing rule (subscription mechanics, ruled 2026-08-28).
  - the 2026-09-22 `usage-revision` plan-quota promo Tips were rejected the same way (the Sep 25 - Oct 7 all-day off-peak charge and the GLM-5.3-Flash Usage Campaign quota weights: devpack plan mechanics, no USD rate changes, ruled 2026-09-22). a campaign printed inside the quota clause changes the stored multiplier, so it lands as a price row and is still no billing rule.
  - a key-routing notice (which API key or quota pool pays for a request) is the same class: devpack plan mechanics, no USD rate or stored multiplier changes.
  - future diffs of the same class get the same answer — the rubric answer is no-billing-rule, not needs-human.
- moonshot: the only official changelog (`platform-changelog.md`) is stale (newest entry 2025-04-07); post-2025 announcements have no docs-side dated surface. `llms.txt` + the sitemap enumerate the whole docs tree.
  - the 2026-09-11 llms.txt consolidation merged the per-model pricing pages into `pricing/chat.md` (one DocTable per model series from 2026-09-19 through 2026-10-23; the pricing bullet above carries the current empty-table shape; the old `chat-*.md` urls now serve the merged page or the models list).
- minimax: models release notes are current but carry no pricing class; launch pricing appears inside blog posts on the blog index (no rss). no surface observed announcing a rate change.
- xai: `/developers/release-notes` demonstrably carries the class (per-entry prices, a 50% agent-tool price-drop entry); `x.ai/news` is the static news index (no rss).
- mistral: `resources/changelogs` carries price-reduction and free-tier entries under month-year labels (`Oct 26` = October 2026), each entry keyed by day+month inside its label (the 2026-10-14 snapshot); `mistral.ai/news/rss` is the live blog feed.
- perplexity: docs changelog with a `.md` twin; entry labels are month-granularity only; no rss.
  - the Agent API per-request web_search invocation fee (USD per 1,000; the $1.00 fast tier gets no key) is now scraped into the row's `fees`, so a change to it reads as a price-row diff, never a needs-human billing rule.
- together: docs changelog with a `.md` twin (pricing-update entries Apr-Jun 2026); `blog/rss.xml` is marketing and launches, a change-detection complement only.
  - the 2026-09-21 idle-shutdown diff (dedicated deployments scale to zero and stop billing after an inactivity timeout) was rejected as a billing rule — billing mechanics for a surface the index never prices, the zai transition class; future diffs of the same class get the same answer.
  - the Sep 14 `MiniMaxAI/MiniMax-H3` entry ($0.1391/sec at 2k) is the non-token class: per-second pricing the row schema cannot hold and the per-token serverless tables never carry — no billing-rule entry, no row; future per-second/per-unit entries get the same answer (ruled 2026-09-22).
  - the 2026-09-22 "Pricing update" entry (Qwen3.7-Max and Qwen3.8-Flash per-token list cuts) gets no billing rule: the dated rows carry both moves (ruled 2026-10-15).
- novita: no stable titled changelog index: `/docs/changelog` 307-redirects to the newest entry, whose sidebar links every entry.
- cohere: `docs.cohere.com/changelog` page 1 is the feed (no working rss); deprecation/retirement entries are the highest-signal class.
- google: the gemini-api changelog carries intro-price windows, deprecations, and free-tier notes; fetch with `?hl=en` pinned (a locale-less fetch returned Japanese from one vantage).
  - the developers.googleblog feed spans all dev products (label feeds 404) and re-publishes daily with a new build date; `extract_prose` drops feed date elements, so rebuild dates no longer fake a change (fixed 2026-08-29). OBSERVED 2026-08-29 (live tag inventory).
- avian: no watchable surface: homepage banners only, x/linkedin gated. it carries no `announce_urls`; the pricing pages stay the only diffable artifact.
- cloudflare: `workers-ai/changelog/` is the static per-product changelog (pricing-update posts land there; the site-wide changelog mixes every product). OBSERVED 2026-08-27.
- digitalocean: `docs.digitalocean.com/release-notes/` is the static release-notes index. OBSERVED 2026-08-27.
- fireworks: `docs.fireworks.ai/updates/changelog` serves static prose. OBSERVED 2026-08-27.
- deepinfra, watsonx, sambanova, publicai, openai, ai21, anthropic, cerebras: no watchable announce surface from this host (no changelog page found, docs 403 this egress, or the changelog serves a JS shell).
  - they carry no `announce_urls`; pricing pages stay the only diffable artifact. OBSERVED 2026-08-27.

### no page quirk

providers whose pricing page needs no shape context beyond the row schema; announce facts for each live in the inventory above. none today: every watched provider carries page facts above.

## rubric question

for each changed announce channel, answer: does this change billing semantics (rates, tiers, when-rates-apply, free-tier status)? name the semantics changed and cite the prose.

## output contract

- comment on each listed PR, once: findings plus a verdict line (`verified`, `findings`, or `needs human`), ending with the disposition line `automerge: yes <head sha>` or `automerge: no <head sha>` as the last line of the body.
  - a `needs human` comment follows the shape in `automerge.md` and opens with the ping line `@uwuclxdy need help wit this`.
  - post a PR's comment only after every check for that PR is complete.
  - when a later check overturns a verdict you already posted, EDIT that comment (`gh api repos/{owner}/{repo}/issues/comments/<id> -X PATCH -f body='<body>'`, `<id>` the numeric `id` from `gh api repos/{owner}/{repo}/issues/<number>/comments`) — one comment, one disposition marker per PR. OBSERVED 2026-09-22 (PR 331 got `automerge: yes` and then a contradicting `automerge: no` as a second comment).
- a clean verified PR still gets its comment: the disposition line is the merge trigger, and a PR with no comment is never merged.
- never comment on a PR outside the `## PRs awaiting review` list. the only pushes to the default branch and the only branch-ref deletions are the ones the `merge verified PRs` step performs through `ai-pricelog-automerge`; never do either by hand.
- your final message summarizes per PR: findings, the verdict, and the disposition posted (`automerge: yes <head sha>` / `automerge: no <head sha>`); the PR comments are the durable record.
