"""provider-health checker tests: log classification and the ping gate."""

from __future__ import annotations

import json
import re
from pathlib import Path

from ai_pricelog import health

REPO_ROOT = Path(__file__).resolve().parents[1]
AUTOPR_WF = REPO_ROOT / ".github" / "workflows" / "autopr.yml"
# the runner prefix `gh run view --log` puts before every line of a run's log
GH_LOG_PREFIX = "run\tend a dispatch that overlapped another run\t2026-12-01T00:00:00.0000000Z "


def _dedupe_step(text: str) -> str:
    """the dedupe step's lines, up to the next step or job."""
    step = re.search(
        r"^      - name: end a dispatch that overlapped another run\n"
        r"(?P<body>.*?)(?=^      - |^  \S|\Z)",
        text,
        re.M | re.S,
    )
    assert step is not None, "autopr lost its dedupe step"
    return step.group("body")


def _hold_marker_echoes(body: str) -> list[str]:
    """the WARNING-form lines the dedupe step's shell echoes."""
    return re.findall(r'^ +echo "(WARNING:[^"]*)"', body, re.M)


def _deduped_marker_line() -> str:
    """the dedupe step's hold marker as the workflow prints it, read from the
    workflow's own echo line so the text is not copied into this test."""
    markers = _hold_marker_echoes(_dedupe_step(AUTOPR_WF.read_text(encoding="utf-8")))
    assert len(markers) == 1, f"the dedupe step prints {markers}, not one hold marker"
    return markers[0]


def test_parse_log_hard_failures():
    lines = [
        "ERROR:ai_pricelog.pipeline:detector for anthropic failed",
        "Traceback (most recent call last):",
        "ai_pricelog.web.FetchError: no model pricing table on https://x",
        "ERROR:ai_pricelog.pipeline:detector for ai21 failed",
        "ERROR:ai_pricelog.pipeline:scraper ai21 failed for jamba-mini",
        "ERROR:ai_pricelog.pipeline:refresh scrape failed for glm-5.2 (databricks)",
        "ERROR:ai_pricelog.pipeline:openrouter fetch failed",
    ]
    issues = health.parse_log(lines)
    assert set(issues) == {"anthropic", "ai21", "databricks", "openrouter"}
    assert len(issues["anthropic"]["hard"]) == 1
    assert issues["anthropic"]["soft"] == []
    assert len(issues["ai21"]["hard"]) == 2
    assert issues["openrouter"]["hard"]


def test_parse_log_soft_skips():
    lines = [
        "WARNING:ai_pricelog.detectors.databricks_page:detect skip for databricks:"
        " unmapped model name 'GLM-6' on https://x",
        "WARNING:ai_pricelog.openrouter:parse skip for openrouter: data[0] is not an object",
        "WARNING:ai_pricelog.pipeline:entry x failed validation for zai: bad row",
        "WARNING:ai_pricelog.pipeline:refresh for k3 skipped in moonshot: bad row",
    ]
    issues = health.parse_log(lines)
    assert issues["databricks"]["soft"] and issues["databricks"]["hard"] == []
    assert issues["openrouter"]["soft"] and issues["openrouter"]["hard"] == []
    assert issues["zai"]["soft"]
    assert issues["moonshot"]["soft"]


def test_parse_log_ignores_unmatched_lines():
    assert health.parse_log(["INFO:ai_pricelog.pipeline:opened pr for deepseek: url"]) == {}


def test_warning_none_when_clean():
    assert health.warning({}) is None


def test_warning_lists_classes():
    # a provider with both classes lists under hard only: the soft side is
    # the report for providers that stay alive
    now = {
        "anthropic": {"hard": ["a"], "soft": []},
        "databricks": {"hard": [], "soft": ["b"]},
        "zai": {"hard": ["c"], "soft": ["d"]},
    }
    assert health.warning(now) == ("::warning::hard failures: anthropic, zai; skips: databricks")


def test_warning_hard_only_without_soft():
    now = {"anthropic": {"hard": ["a"], "soft": []}}
    assert "skips:" not in health.warning(now)


def test_warning_escapes_its_provider_keys():
    # a key is whatever parse_log captured after a pattern phrase, and the
    # runner decodes %25, %0D and %0A inside the annotation, so the keys
    # ride the workflow command escaped
    now = {
        "x%y\r\nz": {"hard": ["a"], "soft": []},
        "a%0Ab": {"hard": [], "soft": ["b"]},
    }
    assert health.warning(now) == "::warning::hard failures: x%25y%0D%0Az; skips: a%250Ab"


def test_providers_to_ping_two_consecutive_hard():
    now = {"anthropic": {"hard": ["a"], "soft": []}, "databricks": {"hard": [], "soft": ["b"]}}
    prev = {"anthropic": {"hard": ["c"], "soft": []}, "databricks": {"hard": [], "soft": ["d"]}}
    assert health.providers_to_ping(now, prev) == {"anthropic"}


def test_providers_to_ping_soft_only_never_pings():
    now = {"databricks": {"hard": [], "soft": ["b"]}}
    prev = {"databricks": {"hard": [], "soft": ["d"]}}
    assert health.providers_to_ping(now, prev) == set()


def test_providers_to_ping_missing_in_prev():
    now = {"anthropic": {"hard": ["a"], "soft": []}}
    assert health.providers_to_ping(now, {}) == set()


def test_main_prints_warning_without_gh_env(monkeypatch, tmp_path, capsys):
    log_file = tmp_path / "run.log"
    log_file.write_text("ERROR:ai_pricelog.pipeline:detector for anthropic failed\n")
    monkeypatch.delenv("GITHUB_REPOSITORY", raising=False)
    monkeypatch.delenv("GITHUB_RUN_ID", raising=False)
    assert health.main([str(log_file)]) == 0
    assert "hard failures: anthropic" in capsys.readouterr().out


def test_main_usage_error():
    assert health.main([]) == 2


def test_close_recovered_closes_only_passed_providers(monkeypatch):
    calls: list[list[str]] = []
    rows = (
        '[{"number": 1, "title": "provider broken: ai21"},'
        ' {"number": 2, "title": "provider broken: digitalocean"},'
        ' {"number": 3, "title": "review pass dead"},'
        ' {"number": 4, "title": "provider broken: zai"}]'
    )
    monkeypatch.setattr(health, "_gh", lambda args: calls.append(args) or rows)
    now = {"digitalocean": {"hard": ["a"], "soft": []}}
    # zai never ran this run, so its issue says nothing about recovery
    checked = frozenset({"ai21", "digitalocean"})
    assert health.close_recovered(now, checked) == ["provider broken: ai21"]
    assert calls == [
        ["issue", "list", "--state", "open", "--json", "number,title"],
        [
            "issue",
            "close",
            "1",
            "--comment",
            "recovered: `ai21` detects and scrapes clean again",
        ],
    ]


def test_close_recovered_skips_broken_issue_list_failure(monkeypatch):
    monkeypatch.setattr(health, "_gh", lambda args: "not json")
    assert health.close_recovered({}, frozenset({"ai21"})) == []


def test_checked_providers_reads_the_run_line():
    lines = [
        "INFO:ai_pricelog.pipeline:opened pr for zai: https://x/1",
        f"INFO:ai_pricelog.pipeline:{health.CHECKED_PROVIDERS} ai21 openrouter zai",
    ]
    assert health.checked_providers(lines) == frozenset({"ai21", "openrouter", "zai"})
    assert health.checked_providers(["ERROR:root:boom"]) == frozenset()


def test_main_crashed_run_changes_no_provider_issue(monkeypatch, tmp_path, capsys):
    # a run that died before its providers ran logs no checked line, so it
    # proves no recovery: the open issue stays open
    log_path = tmp_path / "run.log"
    log_path.write_text("error: gh pr list returned invalid json: Expecting value\n")
    calls: list[list[str]] = []

    def gh(args: list[str]) -> str:
        calls.append(args)
        if args[:2] == ["issue", "list"]:
            return json.dumps([{"number": 7, "title": "provider broken: deepseek"}])
        return ""

    monkeypatch.setattr(health, "_gh", gh)
    monkeypatch.setattr(health, "previous_run", lambda repo, run_id: None)
    monkeypatch.setenv("GITHUB_REPOSITORY", "uwuclxdy/ai-pricelog")
    monkeypatch.setenv("GITHUB_RUN_ID", "47")
    assert health.main([str(log_path)]) == 0
    assert not [call for call in calls if call[:2] == ["issue", "close"]]


def test_hold_reason_detects_the_pending_hold():
    lines = [
        "WARNING:ai_pricelog.pipeline:pending scan failed; opening no pr this run:"
        " pending branch fetch failed: fetch failed"
    ]
    assert health.hold_reason(lines) == (
        "pending scan failed; opening no pr this run: pending branch fetch failed: fetch failed"
    )


def test_hold_reason_detects_the_seed_skip():
    lines = [
        "INFO:ai_pricelog.pipeline:store empty at load and the seed pr is still open;"
        " skipping the run"
    ]
    assert health.hold_reason(lines) == health.HOLD_SEED_PR


def test_hold_reason_none_when_providers_ran():
    assert health.hold_reason(["INFO:ai_pricelog.pipeline:opened pr for deepseek: url"]) is None


def test_hold_marker_scan_has_a_positive_and_a_negative_control():
    # the scan that derives the marker from the workflow must flag a WARNING
    # echo and leave a notice echo alone, so a scan matching nothing can never
    # keep the derivation green
    step = '          echo "WARNING:ai_pricelog.autopr:deduped run: x"\n'
    assert _hold_marker_echoes(step) == ["WARNING:ai_pricelog.autopr:deduped run: x"]
    assert _hold_marker_echoes(step.replace("WARNING:", "::notice::")) == []


def test_hold_reason_detects_the_deduped_skip():
    # a deduped run's log holds the dedupe step's hold marker, in the runtime's
    # LEVEL:logger: form and behind the runner prefix `gh run view --log`
    # prints; the test takes the text from the workflow's own echo line and the
    # module's constant at once, so the two files cannot drift
    assert health.hold_reason([GH_LOG_PREFIX + _deduped_marker_line()]) == health.HOLD_DEDUPED


def test_previous_run_skips_a_held_run(monkeypatch):
    # a held run (pending scan failed) is not provider evidence: the ping gate
    # must pick the run before it, not the held one, so hard-held-hard pings
    monkeypatch.setattr(
        health,
        "_gh",
        lambda args: json.dumps(
            {
                "workflow_runs": [
                    {"id": 1, "status": "completed"},
                    {"id": 2, "status": "completed"},
                    {"id": 3, "status": "completed"},
                ]
            }
        ),
    )
    logs = {
        "2": [f"WARNING:ai_pricelog.pipeline:{health.HOLD_PENDING_SCAN}: fetch failed"],
        "3": ["ERROR:ai_pricelog.pipeline:detector for deepseek failed"],
    }

    class _FakeProc:
        def __init__(self, lines):
            self.stdout = iter(lines)

    monkeypatch.setattr(
        health.subprocess,
        "Popen",
        lambda cmd, **kwargs: _FakeProc(logs[cmd[3]]),
    )
    previous = health.previous_run("uwuclxdy/ai-pricelog", "1")
    assert previous is not None and previous[0] == "3"


def test_main_seed_hold_warns_and_closes_no_provider_issue(monkeypatch, tmp_path, capsys):
    # the seed skip ran no provider either, so a provider-broken issue must
    # stay open: the ::warning:: names the hold and close/open never run
    log_path = tmp_path / "run.log"
    log_path.write_text(f"INFO:ai_pricelog.pipeline:{health.HOLD_SEED_PR}\n", encoding="utf-8")
    gh_calls: list[list[str]] = []

    def gh(args: list[str]) -> str:
        gh_calls.append(args)
        if args[:2] == ["issue", "list"]:
            return json.dumps([{"number": 7, "title": "provider broken: deepseek"}])
        return ""

    monkeypatch.setattr(health, "_gh", gh)
    monkeypatch.setattr(health, "previous_run", lambda repo, run_id: None)
    monkeypatch.setenv("GITHUB_REPOSITORY", "uwuclxdy/ai-pricelog")
    monkeypatch.setenv("GITHUB_RUN_ID", "46")
    capsys.readouterr()

    assert health.main([str(log_path)]) == 0

    assert not [call for call in gh_calls if call[:2] == ["issue", "close"]]
    out = capsys.readouterr().out
    assert any(line.startswith("::warning::") for line in out.splitlines())


def test_sync_pass_dead_issue_opens_once(monkeypatch):
    calls: list[list[str]] = []
    monkeypatch.setattr(
        health,
        "_gh",
        lambda args: (
            calls.append(args)
            or (
                '[{"number": 7, "title": "review pass dead"}]'
                if args[0] == "issue" and args[1] == "list"
                else ""
            )
        ),
    )
    run_url = "https://github.com/uwuclxdy/ai-pricelog/actions/runs/42"
    assert health.sync_pass_dead_issue("dead", run_url) is None
    assert [c for c in calls if c[:2] != ["issue", "list"]] == []
    # now with no open issue: it creates one
    calls.clear()
    monkeypatch.setattr(health, "_gh", lambda args: calls.append(args) or "[]")
    assert health.sync_pass_dead_issue("dead", run_url) == "opened"
    created = next(c for c in calls if c[1] == "create")
    assert created[3] == "review pass dead"
    assert created[5] == (
        f"@uwuclxdy the claude review pass died with PRs awaiting review on [this run]({run_url}): "
        "the queued PRs stay unjudged and queue again on the next pass; "
        "yes-marked PRs still merge.\n\n"
        "read the pass log in the run, then rotate the ANTHROPIC_API_KEY "
        "secret or fix the ANTHROPIC_MODEL / ANTHROPIC_BASE_URL repo "
        "variables (an unset ANTHROPIC_MODEL makes the pass refuse)."
    )


def test_sync_pass_dead_issue_closes_on_alive(monkeypatch):
    calls: list[list[str]] = []
    monkeypatch.setattr(
        health,
        "_gh",
        lambda args: (
            calls.append(args)
            or ('[{"number": 7, "title": "review pass dead"}]' if args[1] == "list" else "")
        ),
    )
    assert health.sync_pass_dead_issue("alive", "https://x/actions/runs/42") == "closed"
    assert calls[-1] == [
        "issue",
        "close",
        "7",
        "--comment",
        "the pass completed clean on a run with PRs awaiting review; closing",
    ]


def test_sync_pass_dead_issue_none_untouched(monkeypatch):
    calls: list[list[str]] = []
    monkeypatch.setattr(health, "_gh", lambda args: calls.append(args) or "[]")
    assert health.sync_pass_dead_issue(None, "https://x/actions/runs/42") is None
    assert calls == []


def test_main_pass_dead_flag_opens_ping_issue(monkeypatch, tmp_path):
    # drives main() end to end: the --pass-dead flag must reach the issue
    # sync as "dead" (the one-line wiring a direct sync call cannot pin)
    calls: list[list[str]] = []
    log_path = tmp_path / "run.log"
    log_path.write_text("", encoding="utf-8")

    def gh(args: list[str]) -> str:
        calls.append(args)
        return '{"workflow_runs": []}' if args[0] == "api" else "[]"

    monkeypatch.setattr(health, "_gh", gh)
    monkeypatch.setenv("GITHUB_REPOSITORY", "uwuclxdy/ai-pricelog")
    monkeypatch.setenv("GITHUB_RUN_ID", "42")
    assert health.main([str(log_path), "--pass-dead"]) == 0
    created = [c for c in calls if c[:2] == ["issue", "create"]]
    assert len(created) == 1
    assert created[0][3] == "review pass dead"


def test_sync_pass_dead_issue_list_failure_never_creates(monkeypatch):
    # a broken listing must read as "cannot dedupe", never as "no issue
    # open": creating on a broken list would duplicate the ping every run
    calls: list[list[str]] = []
    monkeypatch.setattr(health, "_gh", lambda args: calls.append(args) or "not json")
    assert health.sync_pass_dead_issue("dead", "https://x/actions/runs/42") is None
    assert [c for c in calls if c[:2] == ["issue", "create"]] == []


def test_sync_merge_dead_issue_opens_once(monkeypatch):
    calls: list[list[str]] = []
    monkeypatch.setattr(
        health,
        "_gh",
        lambda args: (
            calls.append(args)
            or (
                '[{"number": 9, "title": "merge step failed"}]'
                if args[0] == "issue" and args[1] == "list"
                else ""
            )
        ),
    )
    run_url = "https://github.com/uwuclxdy/ai-pricelog/actions/runs/43"
    assert health.sync_merge_dead_issue("dead", run_url) is None
    assert [c for c in calls if c[:2] != ["issue", "list"]] == []
    calls.clear()
    monkeypatch.setattr(health, "_gh", lambda args: calls.append(args) or "[]")
    assert health.sync_merge_dead_issue("dead", run_url) == "opened"
    created = next(c for c in calls if c[1] == "create")
    assert created[3] == "merge step failed"
    # a transient failure's next run merges clean and closes this issue, so
    # the body promises no red on every later run
    assert created[5] == (
        f"@uwuclxdy the merge step failed on [this run]({run_url}): "
        "read its error line. the PRs stay open, and a later run whose "
        "merge step finishes clean closes this issue."
    )


def test_sync_merge_dead_issue_closes_on_alive(monkeypatch):
    calls: list[list[str]] = []
    monkeypatch.setattr(
        health,
        "_gh",
        lambda args: (
            calls.append(args)
            or ('[{"number": 9, "title": "merge step failed"}]' if args[1] == "list" else "")
        ),
    )
    assert health.sync_merge_dead_issue("alive", "https://x/actions/runs/43") == "closed"
    assert calls[-1] == [
        "issue",
        "close",
        "9",
        "--comment",
        "the merge step completed clean; closing",
    ]


def test_sync_merge_dead_issue_none_untouched(monkeypatch):
    calls: list[list[str]] = []
    monkeypatch.setattr(health, "_gh", lambda args: calls.append(args) or "[]")
    assert health.sync_merge_dead_issue(None, "https://x/actions/runs/43") is None
    assert calls == []


def test_main_merge_dead_flag_opens_ping_issue(monkeypatch, tmp_path):
    # drives main() end to end: both flag families ride one invocation (the
    # health step passes the pass and the merge state together)
    calls: list[list[str]] = []
    log_path = tmp_path / "run.log"
    log_path.write_text("", encoding="utf-8")

    def gh(args: list[str]) -> str:
        calls.append(args)
        return '{"workflow_runs": []}' if args[0] == "api" else "[]"

    monkeypatch.setattr(health, "_gh", gh)
    monkeypatch.setenv("GITHUB_REPOSITORY", "uwuclxdy/ai-pricelog")
    monkeypatch.setenv("GITHUB_RUN_ID", "43")
    assert health.main([str(log_path), "--pass-alive", "--merge-dead"]) == 0
    created = [c for c in calls if c[:2] == ["issue", "create"]]
    assert len(created) == 1
    assert created[0][3] == "merge step failed"


def test_main_rejects_bad_flags(tmp_path):
    log_path = tmp_path / "run.log"
    log_path.write_text("", encoding="utf-8")
    assert health.main([str(log_path), "--nope"]) == 2
    assert health.main([str(log_path), "--pass-dead", "--pass-alive"]) == 2
    assert health.main([str(log_path), "--merge-dead", "--merge-dead"]) == 2


def test_main_escapes_a_closed_issue_title_in_its_warning(monkeypatch, tmp_path, capsys):
    # the title comes back from `gh issue list` as a human typed it, so the
    # workflow command escapes its `%`, CR and LF like any other data
    log_path = tmp_path / "run.log"
    log_path.write_text(
        f"INFO:ai_pricelog.pipeline:{health.CHECKED_PROVIDERS} x%y\n", encoding="utf-8"
    )
    title = "provider broken: x%y"

    def gh(args: list[str]) -> str:
        if args[0] == "api":
            return '{"workflow_runs": []}'
        if args[:2] == ["issue", "list"]:
            return json.dumps([{"number": 5, "title": title}])
        return ""

    monkeypatch.setattr(health, "_gh", gh)
    monkeypatch.setenv("GITHUB_REPOSITORY", "uwuclxdy/ai-pricelog")
    monkeypatch.setenv("GITHUB_RUN_ID", "44")
    assert health.main([str(log_path)]) == 0
    assert capsys.readouterr().out == "::warning::closed issue provider broken: x%25y\n"


def test_escape_command_data_escapes_percent_cr_and_lf():
    # an issue title comes back from `gh issue list` as a human typed it
    assert health.escape_command_data("x%y\r\nz\nw") == "x%25y%0D%0Az%0Aw"


def test_main_escapes_an_opened_issue_title_in_its_warning(monkeypatch, tmp_path, capsys):
    # the title carries the parse_log key verbatim, so a `%0A` in it would
    # decode into a line break unless the `%` is escaped
    line = "ERROR:ai_pricelog.pipeline:detector for x%0Ay failed"
    log_path = tmp_path / "run.log"
    log_path.write_text(line + "\n", encoding="utf-8")
    monkeypatch.setattr(health, "_gh", lambda args: "[]" if args[:2] == ["issue", "list"] else "")
    monkeypatch.setattr(health, "previous_run", lambda repo, run_id: ("41", [line]))
    monkeypatch.setenv("GITHUB_REPOSITORY", "uwuclxdy/ai-pricelog")
    monkeypatch.setenv("GITHUB_RUN_ID", "45")
    assert health.main([str(log_path)]) == 0
    assert capsys.readouterr().out == (
        "::warning::hard failures: x%250Ay\n::warning::opened issue provider broken: x%250Ay\n"
    )


def test_main_hard_held_hard_opens_issue_on_third_run(monkeypatch, tmp_path):
    # the verify clause: hard, held, hard on one provider opens its issue on the
    # third run — previous_run must skip the held middle run, or the gate reads
    # the held run as the "previous" and never opens the issue
    log_path = tmp_path / "run.log"
    log_path.write_text(
        "ERROR:ai_pricelog.pipeline:detector for deepseek failed\n", encoding="utf-8"
    )
    calls: list[list[str]] = []

    def gh(args: list[str]) -> str:
        calls.append(args)
        if args[0] == "api":
            return json.dumps(
                {
                    "workflow_runs": [
                        {"id": 1, "status": "completed"},
                        {"id": 2, "status": "completed"},
                        {"id": 3, "status": "completed"},
                    ]
                }
            )
        if args[:2] == ["issue", "list"]:
            return "[]"
        return ""

    logs = {
        "2": [
            f"WARNING:ai_pricelog.pipeline:{health.HOLD_PENDING_SCAN}: pending branch fetch failed"
        ],
        "3": ["ERROR:ai_pricelog.pipeline:detector for deepseek failed"],
    }

    class _FakeProc:
        def __init__(self, lines):
            self.stdout = iter(lines)

    monkeypatch.setattr(health, "_gh", gh)
    monkeypatch.setattr(
        health.subprocess,
        "Popen",
        lambda cmd, **kwargs: _FakeProc(logs[cmd[3]]),
    )
    monkeypatch.setenv("GITHUB_REPOSITORY", "uwuclxdy/ai-pricelog")
    monkeypatch.setenv("GITHUB_RUN_ID", "1")
    assert health.main([str(log_path)]) == 0
    created = [c for c in calls if c[:2] == ["issue", "create"]]
    assert len(created) == 1
    assert created[0][3] == "provider broken: deepseek"


def test_main_hard_deduped_hard_opens_issue_on_third_run(monkeypatch, tmp_path):
    # a deduped run is no provider evidence either: hard, deduped, hard on one
    # provider must open its issue on the third run, exactly as with a held
    # middle run, so previous_run skips the deduped run's log
    log_path = tmp_path / "run.log"
    log_path.write_text(
        "ERROR:ai_pricelog.pipeline:detector for deepseek failed\n", encoding="utf-8"
    )
    calls: list[list[str]] = []

    def gh(args: list[str]) -> str:
        calls.append(args)
        if args[0] == "api":
            return json.dumps(
                {
                    "workflow_runs": [
                        {"id": 1, "status": "completed"},
                        {"id": 2, "status": "completed"},
                        {"id": 3, "status": "completed"},
                    ]
                }
            )
        if args[:2] == ["issue", "list"]:
            return "[]"
        return ""

    logs = {
        "2": [GH_LOG_PREFIX + _deduped_marker_line()],
        "3": ["ERROR:ai_pricelog.pipeline:detector for deepseek failed"],
    }

    class _FakeProc:
        def __init__(self, lines):
            self.stdout = iter(lines)

    monkeypatch.setattr(health, "_gh", gh)
    monkeypatch.setattr(
        health.subprocess,
        "Popen",
        lambda cmd, **kwargs: _FakeProc(logs[cmd[3]]),
    )
    monkeypatch.setenv("GITHUB_REPOSITORY", "uwuclxdy/ai-pricelog")
    monkeypatch.setenv("GITHUB_RUN_ID", "1")
    assert health.main([str(log_path)]) == 0
    created = [c for c in calls if c[:2] == ["issue", "create"]]
    assert len(created) == 1
    assert created[0][3] == "provider broken: deepseek"


def test_weekly_smoke_green_when_the_monday_probe_ran(monkeypatch):
    # the weekly (monday 05:17) fire ran its smoke job: green, no warning
    def gh(args):
        url = args[1] if len(args) > 1 else ""
        if "workflows/autopr.yml/runs" in url:
            return json.dumps(
                {
                    "workflow_runs": [
                        {"id": 5, "status": "completed", "created_at": "2026-09-07T05:17:00Z"}
                    ]
                }
            )
        if "/jobs" in url:
            return json.dumps({"jobs": [{"name": "smoke", "conclusion": "success"}]})
        return "[]"

    monkeypatch.setattr(health, "_gh", gh)
    assert health.weekly_smoke("uwuclxdy/ai-pricelog") is None


def test_weekly_smoke_red_when_the_monday_probe_was_skipped(monkeypatch):
    # a wrongly-flagged weekly fire (gaining scheduled=true) skips the smoke
    # job; the observer must red, never read the skip as green
    def gh(args):
        url = args[1] if len(args) > 1 else ""
        if "workflows/autopr.yml/runs" in url:
            return json.dumps(
                {
                    "workflow_runs": [
                        {"id": 5, "status": "completed", "created_at": "2026-09-07T05:17:00Z"}
                    ]
                }
            )
        if "/jobs" in url:
            return json.dumps({"jobs": [{"name": "smoke", "conclusion": "skipped"}]})
        return "[]"

    monkeypatch.setattr(health, "_gh", gh)
    assert health.weekly_smoke("uwuclxdy/ai-pricelog") is not None


def test_weekly_smoke_skips_an_in_progress_monday_fire(monkeypatch):
    # the fire's own run is still in progress when its health step runs (smoke
    # runs in parallel); the observer must not red on it — only a completed
    # fire is judged, and an in-progress newest monday dispatch defers
    def gh(args):
        url = args[1] if len(args) > 1 else ""
        if "workflows/autopr.yml/runs" in url:
            return json.dumps(
                {
                    "workflow_runs": [
                        {"id": 5, "status": "in_progress", "created_at": "2026-09-07T05:17:00Z"},
                        {"id": 4, "status": "completed", "created_at": "2026-09-07T05:00:00Z"},
                    ]
                }
            )
        if "/jobs" in url:
            return json.dumps({"jobs": [{"name": "smoke", "conclusion": "skipped"}]})
        return "[]"

    monkeypatch.setattr(health, "_gh", gh)
    assert health.weekly_smoke("uwuclxdy/ai-pricelog") is None
