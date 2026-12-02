"""pins on the autopr workflow's run-shape surfaces.

the 2026-09-22 double dispatch (a late fallback mark 14s before the box
timer) raced two runs into duplicate PRs, a stale-ref merge failure and a
stranded queue, so the guards that serialize and refresh the runs are
pinned here: a rewrite of the workflow file that drops one reds the suite
instead of silently reopening the class.
"""

from __future__ import annotations

import json
import re
import subprocess
import textwrap
from pathlib import Path

import pytest

from ai_pricelog import health

REPO_ROOT = Path(__file__).resolve().parents[1]
AUTOPR_WF = REPO_ROOT / ".github" / "workflows" / "autopr.yml"
REVIEW_WF = AUTOPR_WF.parent / "review.yml"
PASS_WORKFLOWS = (AUTOPR_WF, REVIEW_WF)
DEDUPE_STEP = "end a dispatch that overlapped another run"


def test_autopr_serializes_duplicate_dispatches():
    # two runs never overlap: concurrent runs race the pending scan and both
    # open PRs for the same models, so the group queues a second dispatch
    text = AUTOPR_WF.read_text()
    assert re.search(
        r"^concurrency:\n\s+group: autopr\n\s+cancel-in-progress: false",
        text,
        re.M,
    ), "autopr lost its concurrency group; duplicate dispatches race again"


def test_merge_step_writes_its_rc_marker():
    # the health step's deduped `merge step failed` ping reads this marker;
    # a step killed before it writes reads as dead, never as clean
    text = AUTOPR_WF.read_text()
    assert 'echo "$merge_rc" > /tmp/merge.rc' in text
    assert "--merge-alive" in text and "--merge-dead" in text


def test_merge_step_runs_after_a_failed_pass():
    # the pass step is continue-on-error, so a killed pass leaves the job green
    # unless the merge still runs and the dead-pass tripwire reds it; the
    # `if: always()` gate is what lets the merge read the pass's dispositions
    # after a pass death. pin it: a decoy mutant dropping the gate passed the
    # workflow test, and a dropped gate strands every yes-marked PR
    body = _step(AUTOPR_WF.read_text(), "merge verified PRs")
    assert re.search(r"^        if: always\(\)(?: && .*)?$", body, re.M), (
        "the merge step lost its if: always(); a dead pass would strand its verdicts"
    )


def test_pass_may_fetch_sources_full_body():
    # WebFetch extraction over the ~750KB openrouter payload silently omits
    # records and produced false absence verdicts (2026-09-22, PRs 333/337);
    # the pass's presence checks need curl for the full body and jq/uv to
    # parse it by exact id equality
    tools = re.search(r"--allowedTools(.+)", AUTOPR_WF.read_text())
    assert tools is not None, "autopr lost its --allowedTools line"
    for tool in ('"Bash(curl:*)"', '"Bash(jq:*)"', '"Bash(uv:*)"'):
        assert tool in tools.group(1), f"the pass lost {tool}; absence checks degrade to WebFetch"


@pytest.mark.parametrize("workflow", PASS_WORKFLOWS, ids=lambda path: path.name)
def test_pass_reads_model_from_a_variable_and_base_url_from_a_secret(workflow: Path):
    # the model stays a variable so its value stays readable in the logs; the
    # base URL is a repo secret
    text = workflow.read_text()
    assert "CLAUDE_MODEL: ${{ vars.ANTHROPIC_MODEL }}" in text
    assert "CLAUDE_BASE_URL: ${{ secrets.ANTHROPIC_BASE_URL }}" in text
    assert "secrets.ANTHROPIC_MODEL" not in text
    assert "vars.ANTHROPIC_BASE_URL" not in text


@pytest.mark.parametrize("workflow", PASS_WORKFLOWS, ids=lambda path: path.name)
def test_pass_refuses_an_unset_model(workflow: Path):
    # an unset model used to fall through to the CLI's default model, the
    # priciest tier, on a budgeted key: the pass refuses instead, which the
    # dead-pass check reds and pings
    text = workflow.read_text()
    guard = re.search(r'\[ -n "\$CLAUDE_MODEL" \] \|\| \{[^}\n]*exit 1; \}', text)
    assert guard is not None, f"{workflow.name} lost the unset-model refusal"
    assert guard.start() < text.index("claude -p"), "the refusal must run before the pass"
    assert '[ -n "$CLAUDE_MODEL" ] && export' not in text


def test_pass_runs_on_the_review_queue():
    # the pass judges up to the 10 oldest PRs that carry no disposition yet,
    # listed by the merge script, so a PR an earlier pass never judged queues
    # again; the run-changed marker only knew about this run's own PRs
    text = AUTOPR_WF.read_text()
    assert "ai-pricelog-merge-verified --awaiting-review" in text
    assert 'echo "## PRs awaiting review"' in text
    assert ".run-changed" not in text
    # the -s queue guard must be the pass step's own: the bare literal occurs
    # three times, so pin it inside that step's run block, before claude -p
    block = re.search(
        r"name: claude review pass\b.*?run: \|\n(?P<body>.*?)(?=\n      - name:|\n  smoke:|\Z)",
        text,
        re.S,
    )
    assert block is not None, "the claude review pass step lost its run block"
    body = block.group("body")
    assert re.search(r"^[ \t]*\[ -s /tmp/review-queue\.txt \] \|\| \{", body, re.M), (
        "the pass step lost its -s queue guard; an empty queue must skip the pass"
    )
    assert body.find("[ -s /tmp/review-queue.txt ]") < body.find("claude -p")


def _step(text: str, name: str) -> str:
    """the `- name: <name>` step's lines, up to the next step or job."""
    match = re.search(
        rf"^      - name: {re.escape(name)}\n(?P<body>.*?)(?=^      - name: |^  \S|\Z)",
        text,
        re.M | re.S,
    )
    assert match is not None, f"autopr lost its {name!r} step"
    return match.group("body")


@pytest.mark.parametrize("name", ["list PRs awaiting review", "claude review pass"])
def test_queue_steps_run_after_a_failed_watchdog(name: str):
    # the queue is decoupled from this run's own output: a red watchdog step
    # (a git, gh or config failure, or a crash) must still list and judge the
    # PRs earlier passes left
    body = _step(AUTOPR_WF.read_text(), name)
    assert re.search(r"^        if: \$\{\{ !cancelled\(\)(?: && .*)? \}\}$", body, re.M), (
        f"the {name!r} step lost its !cancelled() gate"
    )


def _pass_guards(text: str, queue: Path) -> str:
    """the pass step's shell up to the CLI install, reading `queue` as its queue file."""
    run = re.search(
        r"^        run: \|\n(?P<script>.*?)^          npm install ",
        _step(text, "claude review pass"),
        re.M | re.S,
    )
    assert run is not None, "the claude review pass step lost its run block or its CLI install"
    return textwrap.dedent(run.group("script")).replace("/tmp/review-queue.txt", str(queue))


def _list_outcome_env(text: str, outcome: str) -> dict[str, str]:
    """the pass step's env entries a runner fills with the list step's outcome."""
    list_id = re.search(r"^        id: (\S+)$", _step(text, "list PRs awaiting review"), re.M)
    if list_id is None:
        return {}
    entry = rf"^          (\w+): \$\{{\{{ steps\.{re.escape(list_id.group(1))}\.outcome \}}\}}$"
    return dict.fromkeys(re.findall(entry, _step(text, "claude review pass"), re.M), outcome)


@pytest.mark.parametrize(
    ("outcome", "queued", "stdout"),
    [
        (
            "failure",
            "",
            "listing the PRs awaiting review failed, so the review queue is unknown;"
            " skipping the claude pass\n",
        ),
        ("success", "", "no PR awaits review; skipping the claude pass\n"),
        ("failure", "459 pricelog/openrouter-12345678\n", ""),
    ],
    ids=["failed-listing", "empty-queue", "listed-queue"],
)
def test_pass_skip_line_tells_a_failed_listing_from_an_empty_queue(
    tmp_path: Path, outcome: str, queued: str, stdout: str
):
    # a failed listing leaves the queue file as empty as an empty queue does,
    # so only the list step's outcome tells them apart: the skip line must
    # never call an unknown queue empty. a listed PR runs the pass whatever the
    # outcome: the dead-pass gate reads the same non-empty file as a due pass
    text = AUTOPR_WF.read_text()
    queue = tmp_path / "review-queue.txt"
    queue.write_text(queued)
    guards = tmp_path / "guards.sh"
    guards.write_text(_pass_guards(text, queue))
    proc = subprocess.run(
        ["bash", "-e", str(guards)],
        capture_output=True,
        text=True,
        env={"PATH": "/usr/bin:/bin", "CLAUDE_MODEL": "m", **_list_outcome_env(text, outcome)},
    )
    assert (proc.returncode, proc.stdout, proc.stderr) == (0, stdout, "")


def _run_job(text: str) -> str:
    """the `run` job's lines, up to the next job."""
    match = re.search(r"^  run:\n(?P<body>.*?)(?=^  \S|\Z)", text, re.M | re.S)
    assert match is not None, "autopr lost its run job"
    return match.group("body")


def _run_job_steps(text: str) -> list[str]:
    """the run job's steps in order, each from its `- ` line up to the next step."""
    return re.findall(r"^      - .*?(?=^      - |\Z)", _run_job(text), re.M | re.S)


def test_run_job_checks_out_the_base_tip_at_job_start():
    # a checkout with no ref pins the branch to the dispatch sha, so a run the
    # group queued behind one that merged its PRs re-plans their rows: the
    # pending scan reads open PRs only. naming the branch fetches its tip at
    # job start, and the merge step's re-checkout lands on that same branch
    text = AUTOPR_WF.read_text()
    checkout = _run_job_steps(text)[0]
    assert checkout.startswith("      - uses: actions/checkout@"), (
        "the run job must open with its checkout"
    )
    refs = re.findall(r"^          ref: (.*)$", checkout, re.M)
    merge = re.search(
        r"^          git checkout -f -B (\S+) origin/(\S+)$",
        _step(text, "merge verified PRs"),
        re.M,
    )
    assert merge is not None, "the merge step lost its base re-checkout"
    assert (refs, merge.group(1), merge.group(2)) == (["mommy"], "mommy", "mommy")
    job = _run_job(text)
    for dispatch_sha in ("github.sha", "GITHUB_SHA", "github.event.after", "head_sha", "headSha"):
        assert dispatch_sha not in job, f"a run job step reads the dispatch sha via {dispatch_sha}"


WORK_OUTPUT = "work"
RUNS_LINE = "no earlier autopr run was in flight when this run was dispatched\n"
SKIP_LINE = (
    "::notice::autopr run {} was in flight when this run was dispatched;"
    " ending green without work\n"
)
# the skip branch logs the hold marker on stderr, in the pipeline's own
# `WARNING:logger:` form, so provider health can skip the deduped run's log
HOLD_MARKER = f"WARNING:ai_pricelog.autopr:{health.HOLD_DEDUPED}\n"
FAKE_GH = """\
#!/bin/bash
printf '%s\\n' "$*" >> "$FAKE_GH_CALLS"
if [ -n "$FAKE_GH_ERROR" ]; then printf '%s\\n' "$FAKE_GH_ERROR" >&2; exit 1; fi
[ "$1 $2" = "run list" ] || { echo "fake gh: unexpected call: $*" >&2; exit 2; }
cat "$FAKE_GH_RUNS"
"""


def _run(
    run_id: int, created: str, status: str = "completed", updated: str | None = None
) -> dict[str, object]:
    """one row of `gh run list --json databaseId,status,createdAt,updatedAt`."""
    return {
        "databaseId": run_id,
        "status": status,
        "createdAt": created,
        "updatedAt": updated or created,
    }


def _dedupe_script(text: str) -> str:
    run = re.search(
        r"^        run: \|\n(?P<script>.*?)(?=^        \S|\Z)",
        _step(text, DEDUPE_STEP),
        re.M | re.S,
    )
    assert run is not None, "the dedupe step lost its run block"
    return textwrap.dedent(run.group("script"))


def _run_dedupe(
    tmp_path: Path,
    runs: list[dict[str, object]] | str,
    run_id: int,
    gh_error: str = "",
    stub_verdict: str | None = None,
) -> tuple[int, str, str, str]:
    """the dedupe step's (exit, stdout, stderr, step outputs) against a fake gh."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(parents=True)
    gh = bin_dir / "gh"
    gh.write_text(FAKE_GH)
    gh.chmod(0o755)
    listing = tmp_path / "runs.json"
    listing.write_text(runs if isinstance(runs, str) else json.dumps(runs))
    outputs = tmp_path / "github-output"
    outputs.touch()
    calls = tmp_path / "gh-calls"
    calls.touch()
    script = tmp_path / "dedupe.sh"
    script.write_text(_dedupe_script(AUTOPR_WF.read_text()))
    env = {
        "PATH": f"{bin_dir}:/usr/bin:/bin",
        "GITHUB_RUN_ID": str(run_id),
        "GITHUB_OUTPUT": str(outputs),
        "FAKE_GH_RUNS": str(listing),
        "FAKE_GH_CALLS": str(calls),
        "FAKE_GH_ERROR": gh_error,
    }
    resolved = subprocess.run(
        ["bash", "-c", "command -v gh"], env=env, capture_output=True, text=True, check=True
    )
    assert resolved.stdout == f"{gh}\n", "the step must drive the fake gh, never a real one"
    cwd = REPO_ROOT
    if stub_verdict is not None:
        stub = tmp_path / ".github" / "autopr-dedupe.sh"
        stub.parent.mkdir(parents=True)
        stub.write_text(f"#!/bin/bash\nprintf '%s\\n' {stub_verdict}\n")
        cwd = tmp_path
    proc = subprocess.run(
        ["bash", "-e", str(script)],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    gh_calls = calls.read_text().splitlines()
    assert len(gh_calls) == 1, f"the step must read the run list once, not {gh_calls!r}"
    read = gh_calls[0].split()
    assert read[:2] == ["run", "list"] and read[read.index("--workflow") + 1] == "autopr"
    fields = set(read[read.index("--json") + 1].split(","))
    assert {"databaseId", "status", "createdAt", "updatedAt"} <= fields
    assert read[read.index("--limit") + 1] == "20", (
        "a shorter run-list limit can drop the earlier in-flight run"
    )
    return proc.returncode, proc.stdout, proc.stderr, outputs.read_text()


WORKS = (0, RUNS_LINE, "", f"{WORK_OUTPUT}=true\n")


def _skips(other: int) -> tuple[int, str, str, str]:
    return 0, SKIP_LINE.format(other), HOLD_MARKER, f"{WORK_OUTPUT}=false\n"


def _gated(step: str, step_id: str) -> bool:
    """True when the step's `if:` is a conjunction ending in the dedupe step's work output."""
    gates = re.findall(r"^        if: (.+)$", step, re.M)
    if len(gates) != 1:
        return False
    gate = gates[0]
    if gate.startswith("${{ ") and gate.endswith(" }}"):
        gate = gate[4:-3]
    work = rf"steps\.{re.escape(step_id)}\.outputs\.{WORK_OUTPUT} == 'true'"
    return re.fullmatch(rf"(?:(?:always\(\)|!cancelled\(\)) && )?{work}", gate) is not None


@pytest.mark.parametrize(
    ("gate", "gated"),
    [
        ("steps.dedupe.outputs.work == 'true'", True),
        ("${{ !cancelled() && steps.dedupe.outputs.work == 'true' }}", True),
        ("always() && steps.dedupe.outputs.work == 'true'", True),
        ("always()", False),
        ("${{ !cancelled() }}", False),
        ("always() || steps.dedupe.outputs.work == 'true'", False),
        ("always() && steps.dedupe.outputs.work != 'true'", False),
        ("always() && steps.other.outputs.work == 'true'", False),
        (None, False),
    ],
)
def test_gate_check_tells_a_work_gate_from_a_near_miss(gate: str | None, gated: bool):
    step = "      - name: s\n" + (f"        if: {gate}\n" if gate else "") + "        run: true\n"
    assert _gated(step, "dedupe") is gated


def test_dedupe_step_opens_the_run_job_and_gates_every_later_step():
    # every step after the dedupe reads its work output, so a run it ends does
    # no watchdog, pass, merge or health work, and a dedupe step that failed
    # (no output at all) skips them too while its own failure reds the run
    steps = _run_job_steps(AUTOPR_WF.read_text())
    assert steps[1].startswith(f"      - name: {DEDUPE_STEP}\n"), (
        "the dedupe step must run right after the checkout, before any work"
    )
    step_id = re.search(r"^        id: (\S+)$", steps[1], re.M)
    assert step_id is not None, "the dedupe step lost its id"
    assert not re.search(r"^        continue-on-error:", steps[1], re.M), (
        "a failed dedupe read must red the run"
    )
    ungated = [step.splitlines()[0] for step in steps[2:] if not _gated(step, step_id.group(1))]
    assert ungated == []


def test_dedupe_step_reads_runs_with_the_job_token():
    # the read lists this workflow's action runs, so it needs actions: read
    # when GH_TOKEN falls back to GITHUB_TOKEN, and the step's own token line
    # keeps the PAT first; no runtime input can observe either of them
    text = AUTOPR_WF.read_text()
    permissions = re.search(r"^permissions:\n(?P<body>(?:  \S.*\n)+)", text, re.M)
    assert permissions is not None, "autopr lost its permissions block"
    assert re.search(r"^  actions: read$", permissions.group("body"), re.M), (
        "the dedupe step's run-list read lost actions: read"
    )
    assert re.search(
        r"^          GH_TOKEN: \$\{\{ secrets\.GH_TOKEN \|\| secrets\.GITHUB_TOKEN \}\}$",
        _step(text, DEDUPE_STEP),
        re.M,
    ), "the dedupe step lost its GH_TOKEN line"


@pytest.mark.parametrize("name", ["fail on a dead review pass", "provider health check"])
def test_failure_pings_run_after_a_failed_merge(name: str):
    # both steps must run after a failed step (always()), or a dead merge or
    # pass never pings; the dedupe conjunct beside the gate is pinned by
    # test_dedupe_step_opens_the_run_job_and_gates_every_later_step
    body = _step(AUTOPR_WF.read_text(), name)
    assert re.search(r"^        if: always\(\)(?: && .*)?$", body, re.M), (
        f"the {name!r} step lost its if: always(); a failed merge would skip its ping"
    )


def test_overlapping_dispatch_ends_green_naming_the_run_in_flight(tmp_path: Path):
    runs = [
        _run(202, "2026-11-20T19:00:02Z", "in_progress"),
        _run(201, "2026-11-20T18:59:52Z", updated="2026-11-20T19:06:17Z"),
    ]
    assert _run_dedupe(tmp_path, runs, 202) == _skips(201)


def test_two_earlier_runs_in_flight_names_the_live_run(tmp_path: Path):
    # the group runs one earlier run and holds the run behind it pending; this
    # dispatch cancels the pending run, so the live run is the earliest earlier
    # run in flight and the notice names it, never the cancelled one
    runs = [
        _run(602, "2026-11-20T12:00:00Z", "in_progress"),
        _run(603, "2026-11-20T11:30:00Z", "pending"),
        _run(601, "2026-11-20T11:00:00Z", "in_progress"),
    ]
    assert _run_dedupe(tmp_path, runs, 602) == _skips(601)


def test_same_second_in_flight_runs_are_ordered_by_run_id(tmp_path: Path):
    # two earlier runs created in the same second are earliest in run-id order,
    # the lower id dispatched first: the id key stops a newest-first list from
    # naming the newer run, which the list order alone would
    runs = [
        _run(603, "2026-11-20T12:00:00Z", "in_progress"),
        _run(602, "2026-11-20T11:00:00Z", "in_progress"),
        _run(601, "2026-11-20T11:00:00Z", "in_progress"),
    ]
    assert _run_dedupe(tmp_path, runs, 603) == _skips(601)


# (databaseId, createdAt) from the saved 200-run autopr list, plus each run's
# completion (its updatedAt, read from the runs api); oldest first
PAIRS = {
    "2026-11-17": (
        (44153828997, "2026-11-17T19:00:03Z", "2026-11-17T19:07:38Z"),
        (44163756507, "2026-11-17T19:55:20Z", "2026-11-17T20:04:38Z"),
        (44164586426, "2026-11-17T20:00:04Z", "2026-11-17T20:11:56Z"),
    ),
    "2026-11-18": (
        (44364831344, "2026-11-18T18:00:04Z", "2026-11-18T18:05:56Z"),
        (44375711599, "2026-11-18T18:59:52Z", "2026-11-18T19:06:17Z"),
        (44375740560, "2026-11-18T19:00:02Z", "2026-11-18T19:13:24Z"),
    ),
}
SMOKE_MORNING = (
    (45109186580, "2026-11-23T04:00:01Z", "2026-11-23T04:09:32Z"),
    (45110937579, "2026-11-23T04:17:25Z", "2026-11-23T04:26:59Z"),
    (45115073114, "2026-11-23T05:00:04Z", "2026-11-23T05:08:02Z"),
)


def _view_at(history: tuple[tuple[int, str, str], ...], instant: str) -> list[dict[str, object]]:
    """the run list a step reading at `instant` gets, newest first: a run still
    in flight behind another in-flight run is the one the group holds pending."""
    view: list[dict[str, object]] = []
    in_flight = False
    for run_id, created, completed in history:
        if created > instant:
            continue
        if completed <= instant:
            view.append(_run(run_id, created, updated=completed))
            continue
        view.append(_run(run_id, created, "pending" if in_flight else "in_progress"))
        in_flight = True
    return view[::-1]


@pytest.mark.parametrize("pair", sorted(PAIRS))
def test_replayed_double_dispatch_does_one_runs_work(tmp_path: Path, pair: str):
    # the first run reads its list once the second dispatch exists; the group
    # releases the second run's job the instant the first run completes
    _, first, second = PAIRS[pair]
    reads = ((first[0], second[1]), (second[0], first[2]))
    results = [
        _run_dedupe(tmp_path / str(run_id), _view_at(PAIRS[pair], instant), run_id)
        for run_id, instant in reads
    ]
    assert results == [WORKS, _skips(first[0])]


def test_run_dispatched_after_the_smoke_run_completed_works(tmp_path: Path):
    # 43 minutes after the monday smoke dispatch, which had completed by then
    run_id, created, _ = SMOKE_MORNING[-1]
    assert _run_dedupe(tmp_path, _view_at(SMOKE_MORNING, created), run_id) == WORKS


def test_first_run_of_a_pair_works(tmp_path: Path):
    # the in-flight run's own read, with the duplicate already queued behind it
    history = PAIRS["2026-11-18"]
    run_id = history[1][0]
    assert _run_dedupe(tmp_path, _view_at(history, history[2][1]), run_id) == WORKS


def test_redispatch_after_a_failed_run_ended_works(tmp_path: Path):
    runs = [
        _run(302, "2026-11-20T10:12:00Z", "in_progress"),
        _run(301, "2026-11-20T10:00:03Z", updated="2026-11-20T10:04:10Z"),
    ]
    assert _run_dedupe(tmp_path, runs, 302) == WORKS


DISPATCHED = "2026-11-20T12:00:00Z"


@pytest.mark.parametrize(
    ("others", "expected"),
    [
        ([], WORKS),
        ([_run(501, "2026-11-20T11:00:00Z", updated=DISPATCHED)], WORKS),
        ([_run(501, "2026-11-20T11:00:00Z", updated="2026-11-20T12:00:01Z")], _skips(501)),
        ([_run(501, "2026-11-20T11:00:00Z", updated="2026-11-20T11:00:00Z")], WORKS),
        ([_run(501, "2026-11-20T11:59:00Z", "queued")], _skips(501)),
        ([_run(501, DISPATCHED, "in_progress")], _skips(501)),
        ([_run(503, DISPATCHED, "pending")], WORKS),
        ([_run(503, "2026-11-20T12:00:01Z", "pending")], WORKS),
    ],
    ids=[
        "only-this-run",
        "ended-in-the-dispatch-second",
        "ended-a-second-after-dispatch",
        "completed-zero-duration",
        "earlier-run-still-queued",
        "same-second-lower-id-dispatched-first",
        "same-second-higher-id-dispatched-later",
        "later-run-queued-behind-this-one",
    ],
)
def test_dedupe_boundaries(
    tmp_path: Path, others: list[dict[str, object]], expected: tuple[int, str, str, str]
):
    # a run sharing this run's created second is ordered by run id; a run
    # whose completion shares that second is read as ended before it
    runs = sorted(
        [_run(502, DISPATCHED, "in_progress"), *others], key=lambda r: str(r["createdAt"])
    )
    assert _run_dedupe(tmp_path, runs[::-1], 502) == expected


def test_failed_run_list_read_reds_the_step_with_its_error(tmp_path: Path):
    error = (
        "HTTP 403: Resource not accessible by integration"
        " (https://api.github.com/repos/o/r/actions/workflows/autopr/runs)"
    )
    assert _run_dedupe(tmp_path, [], 502, gh_error=error) == (1, "", f"{error}\n", "")


@pytest.mark.parametrize("verdict", ["bogus", "skip"])
def test_unexpected_dedupe_verdict_reds_the_step(tmp_path: Path, verdict: str):
    # a verdict outside run/skip must red the step: an exit 0 writes no work
    # output, every gated step skips, and the run goes green having done nothing
    returncode, stdout, stderr, outputs = _run_dedupe(
        tmp_path, [_run(502, DISPATCHED, "in_progress")], 502, stub_verdict=verdict
    )
    assert (returncode, stdout, stderr, outputs) == (
        1,
        f"::error::unexpected dedupe verdict: {verdict}\n",
        "",
        "",
    )


@pytest.mark.parametrize(
    ("row_id", "created", "updated"),
    [
        (501, "2026-11-20T11:00:00Z", "2026-11-20T10:59:00Z"),
        (777, "2026-11-20T13:00:00Z", "2026-11-20T12:59:00Z"),
    ],
    ids=["earlier-run", "later-run"],
)
def test_completed_run_before_its_own_creation_reds_the_step(
    tmp_path: Path, row_id: int, created: str, updated: str
):
    # github's per-run timestamps put no completion before its creation
    # (measured 2026-12-02: 0 of the last 200 completed autopr runs have
    # updatedAt <= createdAt); an input that does is a broken read, and reading
    # it as "not in flight" would hide a missed dedupe, so the step fails
    # loudly, on every row it reads, a later run's included
    runs = [
        _run(502, DISPATCHED, "in_progress"),
        _run(row_id, created, updated=updated),
    ]
    returncode, stdout, stderr, outputs = _run_dedupe(tmp_path, runs, 502)
    assert (returncode != 0, stdout, outputs) == (True, "", ""), stderr
    assert (
        f"autopr run {row_id} reports completion {updated}, before its creation {created}"
    ) in stderr


NOT_LISTED = "autopr run 502 is not in the run list"


@pytest.mark.parametrize(
    ("listing", "cause"),
    [
        (json.dumps([_run(501, "2026-11-20T11:00:00Z")]), NOT_LISTED),
        ("[]", NOT_LISTED),
        (json.dumps([{**_run(502, DISPATCHED, "in_progress"), "createdAt": None}]), "jq: error"),
        (
            json.dumps([_run(502, DISPATCHED, "in_progress"), _run(501, "2026-11-20 11:00")]),
            "jq: error",
        ),
        ("not json", "jq: error"),
        ("", "expected one gh run list array on stdin, got 0 json values"),
        (
            json.dumps([_run(502, DISPATCHED, "in_progress")])
            + "\n"
            + json.dumps([_run(501, "2026-11-20T11:00:00Z")]),
            "expected one gh run list array on stdin, got 2 json values",
        ),
        (
            json.dumps(
                [_run(502, DISPATCHED, "in_progress"), _run(502, DISPATCHED, "in_progress")]
            ),
            "autopr run 502 appears 2 times in the run list",
        ),
    ],
    ids=[
        "this-run-missing",
        "empty-list",
        "null-created",
        "unparseable-created",
        "not-json",
        "empty-output",
        "two-arrays-on-stdin",
        "this-run-twice",
    ],
)
def test_unreadable_run_list_reds_the_step(tmp_path: Path, listing: str, cause: str):
    returncode, stdout, stderr, outputs = _run_dedupe(tmp_path, listing, 502)
    assert (returncode != 0, stdout, outputs, cause in stderr) == (True, "", "", True), stderr


RUN_STATUSES = "queued, in_progress, completed, requested, waiting, pending"


@pytest.mark.parametrize(
    ("row", "cause"),
    [
        (
            {
                "databaseId": 501,
                "status": None,
                "createdAt": "2026-11-20T11:00:00Z",
                "updatedAt": "2026-11-20T11:05:00Z",
            },
            f"autopr run 501 has status null, outside the run-status enum GitHub"
            f" reports ({RUN_STATUSES})",
        ),
        (
            {
                "databaseId": 501,
                "createdAt": "2026-11-20T11:00:00Z",
                "updatedAt": "2026-11-20T11:05:00Z",
            },
            f"autopr run 501 has status null, outside the run-status enum GitHub"
            f" reports ({RUN_STATUSES})",
        ),
        (
            _run(501, "2026-11-20T11:00:00Z", "COMPLETED", updated="2026-11-20T11:05:00Z"),
            f'autopr run 501 has status "COMPLETED", outside the run-status enum'
            f" GitHub reports ({RUN_STATUSES})",
        ),
        (
            {
                "databaseId": 501,
                "status": 2,
                "createdAt": "2026-11-20T11:00:00Z",
                "updatedAt": "2026-11-20T11:05:00Z",
            },
            f"autopr run 501 has status 2, outside the run-status enum GitHub"
            f" reports ({RUN_STATUSES})",
        ),
        (
            _run(606, "2026-11-20T11:00:00Z", "cancelled", updated="2026-11-20T11:05:00Z"),
            f'autopr run 606 has status "cancelled", outside the run-status enum GitHub'
            f" reports ({RUN_STATUSES})",
        ),
        (
            _run("501", "2026-11-20T11:00:00Z", "in_progress"),
            'autopr run "501" has a databaseId that is not an integer',
        ),
        (
            {
                "databaseId": 501.5,
                "status": "in_progress",
                "createdAt": "2026-11-20T11:00:00Z",
                "updatedAt": "2026-11-20T11:05:00Z",
            },
            "autopr run 501.5 has a databaseId that is not an integer",
        ),
        (
            {
                "status": "in_progress",
                "createdAt": "2026-11-20T11:00:00Z",
                "updatedAt": "2026-11-20T11:05:00Z",
            },
            "autopr run null has a databaseId that is not an integer",
        ),
        (
            _run("505", "2026-11-20T13:00:00Z", "in_progress"),
            'autopr run "505" has a databaseId that is not an integer',
        ),
    ],
    ids=[
        "status-null",
        "status-missing",
        "status-outside-enum",
        "status-number",
        "status-cancelled",
        "database-id-string",
        "database-id-float",
        "database-id-missing",
        "database-id-string-on-a-later-row",
    ],
)
def test_malformed_run_row_reds_the_step(tmp_path: Path, row: dict[str, object], cause: str):
    # a row the decision reads that the api could never return is a broken
    # read: refusing it by name reds the job, where reading it as a status or
    # an id would decide from garbage (a null status reads as in flight, a
    # string id never equals this run's)
    runs = [_run(502, DISPATCHED, "in_progress"), row]
    returncode, stdout, stderr, outputs = _run_dedupe(tmp_path, runs, 502)
    assert (returncode != 0, stdout, outputs) == (True, "", ""), stderr
    assert cause in stderr


@pytest.mark.parametrize("status", ["queued", "in_progress", "requested", "waiting", "pending"])
def test_known_unfinished_status_counts_as_in_flight(tmp_path: Path, status: str):
    # every status GitHub's run enum holds short of completed is in flight:
    # only a completed run's timestamps can decide it ended before this run
    runs = [_run(502, DISPATCHED, "in_progress"), _run(501, "2026-11-20T11:00:00Z", status)]
    assert _run_dedupe(tmp_path, runs, 502) == _skips(501)


def test_run_list_refusals_name_this_run_and_its_count(tmp_path: Path):
    # the missing-run and duplicate-run messages interpolate the id the step
    # was given and the count it found, never the other tests' 502 and 2
    missing = json.dumps([_run(707, DISPATCHED, "in_progress")])
    returncode, stdout, stderr, outputs = _run_dedupe(tmp_path / "missing", missing, 709)
    assert (returncode != 0, stdout, outputs) == (True, "", ""), stderr
    assert "autopr run 709 is not in the run list" in stderr
    for count in (2, 3):
        listed = json.dumps([_run(709, DISPATCHED, "in_progress")] * count)
        returncode, stdout, stderr, outputs = _run_dedupe(tmp_path / str(count), listed, 709)
        assert (returncode != 0, stdout, outputs) == (True, "", ""), stderr
        assert f"autopr run 709 appears {count} times in the run list" in stderr


def test_concurrency_comment_states_the_dedupe_and_the_fresh_base():
    text = AUTOPR_WF.read_text()
    block = re.search(r"((?:^#.*\n)+)concurrency:", text, re.M)
    assert block is not None, "autopr lost the comment above its concurrency group"
    comment = " ".join(line.lstrip("#").strip() for line in block.group(1).splitlines())
    assert "opens nothing" not in comment
    assert f"`{DEDUPE_STEP}`" in comment
    assert "tip at job start" in comment
