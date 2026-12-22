# automerge: the dispositions that drive the merge of verified pipeline PRs

the claude pass judges the draft PRs and posts a merge disposition on each; it never merges. read this file before classifying anything. `.github/claude-pass/prompt.md` owns the review job; this file owns the disposition rules.

## disposition table

| verdict | action |
|---|---|
| verified | post the marker `automerge: yes <head sha>` |
| flip-flop | post `automerge: yes <head sha>`; the next run appends the correction |
| openrouter endpoint match | name the matching endpoint in the comment, then post `automerge: yes <head sha>`; the next run appends today's price |
| deprecation/retirement confirmed | write the billing rule + bump its test pin, then post `automerge: yes <head sha>` |
| everything else | `needs human` comment, post `automerge: no <head sha>` |

every PR comment the pass posts ends with exactly one machine line — `automerge: yes <head sha>` or `automerge: no <head sha>`, `<head sha>` = the PR's head oid read at review time (`gh pr view "$PR_NUMBER" --json headRefOid --jq .headRefOid`) — as the last line of the body. the verdict names the head it judged, nothing else: a disposition without the head sha is not merge-eligible, the merge step compares the stamp to the PR's current head oid and merges only a branch whose head still equals the head the stamp names, and a moved head re-queues the PR for review. a PR with no comment or no marker line is never merged: the merge step's conservative default.

## what counts as verified

a row is verified when you re-read its rate on its `url` page (the api for openrouter rows) and it matches. the PR body checklist and any earlier pass comment are leads, never evidence. a removal row is verified when the model is absent from its live source. an unverifiable row (bot wall, fetch failure) never merges.

## the flip-flop disposition

a row that matches today's api is the verified class whatever the prior stored row says — the flip-flop rule below binds only rows that differ from today's api (a PR 296 misroute, 2026-09-21).

openrouter reseller rates flip-flop: a row can record a transient the api reverted in a day. land a row that differs from today's api when BOTH hold:

1. today's api value equals the prior stored row for (source, model_id) (read the last row from `git show origin/mommy:data/history/<source>.ndjson`)
2. the row itself records the transient state it saw

a rate that moved again since the row (today's api matches neither the row nor the prior stored row) leaves condition 1 unanswerable: comment needs human, unless the endpoint-match disposition below lands the row. a newer branch's silence settles nothing: the pipeline diffs the api against the landed rows plus every open PR's rows and holds every (source, model_id) an open PR's branch would append a row for over the landed shard (the landed rows every branch carries hold nothing, and the PR's title and body play no part), so no later run can record a NEW row for this (source, model_id) while this PR stays open.

the next run appends the correction row. precedents (ruled 2026-09-02): gryphe/mythomax-l2-13b (0.35/0.6 for one day), qwen/qwen3-235b-a22b-2507 (0.09/0.55), deepseek/deepseek-v4-pro-0813 (a uniform 1.69x step), deepseek/deepseek-v4-pro (1% reseller drift), and tencent/hy3's base-rate oscillation (0.132/0.0825 across runs; its `overrides` carry the schedule either way). when a flip-flop row's correction does not arrive on the next run, the class flips from transient to misread: comment needs human and point at `openrouter.py`.

## the endpoint-match disposition

openrouter's model-level `pricing` is the price of one serving provider's endpoint, the one the record's `top_provider` fingerprints (its context length and max completion tokens), not a minimum across endpoints (measured 2026-11-18 on 6 ids: each model price equalled its fingerprinted endpoint's, and on 5 of them a cheaper enabled endpoint existed). a key whose routing moves to another provider takes that provider's price and seldom returns to its prior stored row, so condition 1 fails on rows that recorded a real provider state.

an openrouter price row that differs from today's api and fails condition 1 still lands when it equals the price of at least one endpoint of its own id at review time. a `removed: true` row never takes this path: an endpoint's price says nothing about a delisting.

1. fetch the full body with `curl -fsSL -o /tmp/endpoints.json 'https://openrouter.ai/api/v1/models/<model_id>/endpoints'`, `<model_id>` the row's id verbatim (a `:batch` or `:free` suffix included; a sibling id never stands in). a failed fetch matches nothing.
2. run the script below on the PR branch's shard. the script reads the shard on stdin (the pass writes no row file), picks the row by its `model_id` and `observed_at`, and builds every endpoint's `pricing` into a row with the repo's own parser, `build_row`, never by hand:

```bash
git show origin/<branch>:data/history/openrouter.ndjson | uv run python -c '
import json, sys
from ai_pricelog.openrouter import OpenrouterModel, build_row
model_id, observed_at, endpoints_file = sys.argv[1:]
rows = [json.loads(line) for line in sys.stdin if line.strip()]
picked = [r for r in rows if (r["model_id"], r["observed_at"]) == (model_id, observed_at)]
assert picked, "no such row on the branch"
row = picked[-1]
data = json.load(open(endpoints_file))["data"]
assert not row.get("removed"), "a removal row never matches an endpoint"
assert data["id"] == row["model_id"], data["id"]
for index, endpoint in enumerate(data["endpoints"]):
    if not (
        isinstance(endpoint, dict)
        and isinstance(endpoint.get("provider_name"), str)
        and endpoint["provider_name"].strip()
        and endpoint["provider_name"].isprintable()
        and isinstance(endpoint.get("tag"), str)
        and endpoint["tag"].strip()
        and endpoint["tag"].isprintable()
        and isinstance(endpoint.get("pricing"), dict)
    ):
        print(f"skipped endpoint {index}: not an object with a nonblank printable string provider_name, a nonblank printable string tag and a pricing object", file=sys.stderr)
        continue
    pricing = {key: value for key, value in endpoint["pricing"].items() if key != "discount"}
    model = OpenrouterModel(row["model_id"], "", None, None, None, pricing=pricing)
    try:
        built = build_row(model, "-", row["schema"]) or {}
    except (TypeError, ValueError, OverflowError) as exc:
        print(f"skipped endpoint {index}: the parser rejects its pricing: {exc}", file=sys.stderr)
        continue
    if all(built.get(key) == row.get(key) for key in ("rates", "fees", "overrides", "unmapped")):
        print(endpoint["provider_name"], endpoint["tag"])
' '<model_id>' '<observed_at>' /tmp/endpoints.json
```

3. it prints the `provider_name` and `tag` of every endpoint whose `pricing`, less its `discount` key (an endpoint-only key: the `/models` pricing a row is built from carried it on 0 of 741 models, measured 2026-11-19), builds `rates`, `fees`, `overrides` and `unmapped` that all equal the row's; an endpoint that is not an object, lacks a nonblank printable string `provider_name` or `tag`, lacks a `pricing` object or carries a `pricing` the parser rejects matches nothing: the script names it on stderr by its index, and the scan goes on. no output, or a nonzero exit, matches nothing. the script exits nonzero when the branch holds no such row, when the row is a removal, or when `/tmp/endpoints.json` is missing or holds another id's body (an earlier row's body that a failed fetch left in place, for one).

a matching row is merge-eligible: name the matching endpoint's `provider_name` and `tag` in the comment. a row with no match is unverified, and one unverified row makes its whole PR needs human, however many of its other rows match: the PR takes `automerge: yes <head sha>` only when each of its own rows is verified, a flip-flop or an endpoint match. a row that meets condition 1 never takes this path: the flip-flop rule above decides it.

the hold makes needs human costly here: while the PR stays open the pipeline records no correction row for its keys (the flip-flop section's hold), so a needs-human verdict on a real provider state freezes the key until a human acts. merged, the row is a dated observation and the next run appends today's price.

precedent (ruled 2026-11-18): PR 869's `deepseek/deepseek-v4.1-flash` row 0.051/0.567/0.018 (observed 2026-11-07) equals the Wafer endpoint exactly (read 2026-11-18), while the api read 0.3/1.2/0.006 and the prior stored row 0.0486/0.54/0.018.

## always human: comment needs-human and stop

| case | how to recognize it |
|---|---|
| seed PR | the branch is `pricelog/seed` (the first full snapshot; never automerged) |
| code PR | `git diff --name-only --no-renames origin/mommy...origin/<branch>` lists a file other than `data/history/<file>`, `state/announce/index.json`, `state/announce/<source>/<file>.md`, `state/absence/<file>.json`, `data/catalog/models.json`, `data/catalog/billing-rules.json`, `tests/test_billing_rules.py` |
| other billing-rule classes | rate changes, tier changes, promo windows, free-tier flips: name the semantics and flag them for the human, who owns those calls |
| unverifiable rows | the source page fetch fails (bot wall, 403) |
| ambiguous announce semantics | the rubric answer is not clear-cut |
| an older run's PR whose own rows already landed | every own row of the PR already sits in `git show origin/mommy:data/history/<source>.ndjson` through a newer sibling that copied them: the PR lands nothing of its own, so the needs-human comment names that sibling and the human closes it |
| a branch the merge refuses | `uv run ai-pricelog-check-branch <branch>` exits 1 |

## check the branch before a yes

run `uv run ai-pricelog-check-branch <branch>` before every `automerge: yes`, after your last push to that branch. it runs the merge's own checks on the pushed head and never merges. one refused branch marked yes stops the merge of every other yes-marked PR, each run until a person acts.

| exit | what it means | what to do |
|---|---|---|
| 0 | it prints `ok <branch> at <sha>` | stamp that sha |
| 1 | it prints `refused: <reason>` | needs human, with the reason in your comment. when the reason is a missing claim that a sibling marked yes adds, run it once more with both branches, lower PR number first; exit 0 then clears the branch |
| 2 | it prints `error: <reason>`: no verdict on the branch | run it again. on a second 2, post nothing on that PR: it stays queued for the next pass |

## billing rules the pass may write

a confirmed deprecation or retirement of priced models (the channel prose names the models and the change in when their rates apply):

- check first whether HEAD's or any queued sibling's `data/catalog/billing-rules.json` already carries the change: the merge unions identical appends, but an id minted differently per run (`<what>` is freeform) lands as semantic duplicates — reuse an existing rule's exact `id` when one names the same change, else spell `<provider>-<what>-<date>` once and keep it
- append ONE entry at the END of the `rules` array in `data/catalog/billing-rules.json`: `id` as `<provider>-<what>-<date>`, `provider`, `effective` (YYYY-MM-DD), `timezone`, `statement` naming the models and their migrations, `citation` = a list holding the channel url
- read every statement off the channel's snapshot on the newest branch that carries it (`git show origin/<branch>:state/announce/<source>/<slug>.md`) before writing it, never off an older PR's copy
- in the SAME commit bump the count pin: `tests/test_billing_rules.py` `test_committed_billing_rules_pass_schema` asserts `len(rules) == N`. the rules and the pin land atomically, or the next CI run reds
- edit the file on the PR branch, name the rule in your comment, then mark the PR `automerge: yes <head sha>`

## the merge

after every PR is judged and every comment posted, your part is done: you never run the merge. the workflow's `merge verified PRs` step runs `ai-pricelog-merge-verified` after the pass — even a pass killed at its step timeout — which reads every open `pricelog/` PR's comments for the pass's marker and hands the eligible branches to `ai-pricelog-automerge` in PR-number order, oldest PR first, newest last; the step resets its checkout to the base branch first (the pass may leave it on a review branch); a yes-marked PR a failed merge step stranded stays eligible and merges on the next run that does its work (a run dispatched while another was in flight ends before this step), and that run skips a branch whose tip the base already holds — the state a failed branch-ref cleanup strands, the merge landed but the PR stayed open — deleting that branch's ref, which is what closes the PR. each refusal below comes before the first merge commit, so nothing merges. the script:

- fetches the base and the burst refs before any check reads them: the CI checkout's origin/* refs are minutes old and a branch a sibling run or a human pushed since the job's fetch is invisible to them (the 2026-09-22 `unknown revision` red)
- refuses a checkout that is not the default branch at or ahead of its remote tip: every pricelog branch is a base descendant, so a merge started elsewhere would push as a fast-forward and ride that branch's own unverified commits into the default branch's history, and a checkout BEHIND the tip (a local `--no-push` run advances past it, never lags it) would merge over rows that already landed upstream — refused by name instead of by a push rejection
- refuses non-`pricelog/` branches, the seed branch, and any branch touching files outside the pipeline set
- refuses a branch that deletes a file the code PR row lists, the pipeline's own deletions aside: an absence file, or a channel's `.md` its index no longer names. `git diff --name-status --no-renames --diff-filter=D origin/mommy...origin/<branch>` lists the deletions, a rename as the old path's
- refuses a pipeline file it reads that is a symlink or submodule, an announce index that does not parse or names a channel `.md` the branch lacks, announce edits on a branch without an index, a whitespace error in a line it lands as is, text it reads that is not UTF-8, a catalog or billing file that does not parse or breaks its schema, and a catalog edit that leaves a key HEAD's shards store without its claim
- refuses a branch over a churn bound (50 models created, 50 removed, 500 rows appended, counted against the burst base), naming the three counts; `--human` (never passed by CI) waives the bounds
- refuses a shard line that is not one json object, and an appended line that breaks the row contract (`data/schema/row.v4.json`), naming the line in the branch's own copy
- refuses an appended price row whose `(source, model_id)` has no claim in the catalog the burst lands: HEAD's models.json plus each entry the models.json rule below lands, branch by branch. a claim in an entry that rule skips counts for nothing. a removal row is exempt: its claim landed with its first price row
- per branch: a two-parent merge commit, exact-line history union per shard the branch touched (HEAD's lines first, the branch's new lines appended; a key-based union drops same-day update rows, so the dedupe is exact lines only), the union re-sorted on `(model_id, observed_at)`. `billing-rules.json` and its test pin resolve by union too: the pass appends the same confirmed rule to every branch it judges after the confirmation, so rules dedupe by id (HEAD's copy wins) and the `len(rules) == N` pin recomputes from the landed count
- `data/catalog/models.json`: a branch entry lands only when the branch added or changed it against its merge base (a missing base file counts as empty) and HEAD claims none of its `(source, model_id)` pairs, so a branch cut before a catalog deletion never restores the deleted entry and a human's twin merge is never resurrected; every other branch entry is skipped
- `state/announce/`: each channel lands from the burst entry with the newest `fetched` instant (an identical-instant tie goes to the newest branch, the base wins every tie; a legacy date-only entry sorts before every same-day timestamp), so a stale copy — a failed fetch keeping the base sha, or a branch cut before a later landed refresh — never wins; a channel stays at the base copy, or out when the base has none, while the last-judged open PR carrying a newer copy is not marked yes; a channel the newest branch's index no longer lists is dropped; a channel only the base holds survives only where the merged tree still has its file (the base gained it after every branch was cut), one a branch deleted left the config and is dropped
- `state/absence/<source>.json`: on every merge, inside a burst or across bursts, the merge compares runs: each side's copy is stamped with the author date of the commit that wrote it (its run's commit), and a branch's change to the file, a new copy or a deletion, lands unless HEAD's copy or deletion comes from a newer run, printing `kept HEAD's <path> over <branch>: HEAD's copy is from a newer run (<head> > <branch>)`, so a held older-run PR merges later without reverting newer counters
- drops any branch whose tip the base already holds before the pre-gates, deleting its ref under push when the rows are provably on the remote base (that deletion closes the stranded PR; a checkout whose HEAD is ahead of the remote base keeps the ref — its rows are not upstream yet)
- verifies each remaining branch head is an ancestor of the result, then pushes the default branch and deletes the merged branches' refs (a deletion retried on a transient failure, warning on the last)

the branch-ref deletion is what closes each merged PR on github: a push that lands a PR's head without deleting its branch leaves the PR open (observed 2026-11-05: PR 846 stayed open for 30 hourly runs until its stale ref was deleted by hand). the merge amends the refreshed README stats into its final merge commit, so the pushed head always satisfies the stats recompute test; the publish workflow owns the `dist` branch outright. a `GITHUB_TOKEN` push starts no workflow run, so after a push lands the merge step dispatches the publish workflow itself; a failed dispatch warns in the run, and the next pushing merge dispatches again.

when the script fails: the merge step reds the run, every PR stays open, and the merge itself is never retried within the run — a yes-marked PR stays eligible for the next run that does its work. one exception: an already-merged branch's ref deletion has already happened when a later gate refuses the burst, and is not undone — that PR is closed while the run reds. a deletion that failed leaves the PR open, and the next run skips that branch (its tip is an ancestor of the base) and retries the deletion instead of red-ing on it.

## hard bans

- never push the default branch except through `ai-pricelog-automerge` or the workflow's `merge verified PRs` step
- never delete a branch ref by hand while its PR is open; a ref whose PR is closed may be deleted
- never mark a seed PR, a code PR, or a PR with unverified rows `automerge: yes <head sha>`
- never comment on a PR outside the `## PRs awaiting review` list
- never edit rows on a branch except a row error you re-verified against the page (prompt.md step 5)

## quirks that change a judgment

- removal checks on js-heavy pages (fireworks serves a shell): run the repo's own detector against the live page instead of substring-matching rendered text; the ids live in the embedded payload
- groq verifies only from the runner's egress (this host 403s the page); the pass runs there, so the re-check works where the pipeline ran
- openrouter overrides live under `pricing.overrides` as a list, never a top-level `overrides` key; wrap windows split into two entries at build

## needs-human comment shape

every needs-human PR gets a comment opening with the ping line, posted as cloudybot (the pass runs with the bot's PAT in `GH_TOKEN`):

```markdown
@uwuclxdy need help wit this

<one line: what could not be settled>

<what you checked and what blocked it>

<what to decide>
```

the mention is what reaches the human; the rest is for the thread. end on the disposition line `automerge: no <head sha>` (the merge step reads it); no sign-off.
