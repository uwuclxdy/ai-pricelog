"""check_branch: the merge's pre-flight asked from the command line, changing nothing."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from ai_pricelog import models
from conftest import git
from test_automerge import build_repo, commit_on_main, make_branch, make_row, unclaimed_refusal
from test_automerge import write_file as writing

ROW, SEED = "pricelog/row-00000001", "pricelog/seed-00000002"


def run_check(repo: Path, *args: str, before: str = "") -> tuple[int, str, str]:
    """Run the command in its own process; it owns the signals and the git environment there."""
    code = (
        "import os, signal, sys\n"
        "from ai_pricelog import automerge, check_branch\n"
        f"automerge._RETRY_DELAYS = (0, 0)\n{before}\n"
        "sys.exit(check_branch.main())"
    )
    scratch = repo.parent / "scratch"
    scratch.mkdir(exist_ok=True)
    result = subprocess.run(
        [sys.executable, "-c", code, *args, "--base", "main"],
        cwd=repo,
        env={**os.environ, "TMPDIR": str(scratch)},
        capture_output=True,
        text=True,
    )
    assert list(scratch.iterdir()) == []
    return result.returncode, result.stdout, result.stderr


def everything(repo: Path, bare: Path) -> list[object]:
    """What the command could change: the caller's checkout, index, config, refs, the remote's."""
    return [
        git(repo, "--no-optional-locks", "status", "--porcelain", "--branch"),
        (repo / ".git" / "index").read_bytes(),
        (repo / ".git" / "config").read_bytes(),
        git(repo, "for-each-ref", "refs/heads", "refs/tags"),
        git(repo, "worktree", "list", "--porcelain"),
        git(bare, "for-each-ref"),
    ]


def row_and_seed(tmp_path: Path) -> tuple[Path, Path]:
    """A price row on one branch, the catalog entry claiming it on another."""
    repo, bare = build_repo(tmp_path)
    make_branch(repo, ROW, [make_row("zai", "glm-5", "2026-09-01", 0.1)], auto_seed=False)
    make_branch(repo, SEED, [], catalog_models=models.seed_entries({("zai", "glm-5")}, {}, {}))
    return repo, bare


def test_the_verdict_is_the_merges_and_the_callers_state_stays(tmp_path):
    repo, bare = row_and_seed(tmp_path)
    tips = {name: git(repo, "rev-parse", f"origin/{name}").strip() for name in (ROW, SEED)}
    # the checkout is behind the base, on another branch and dirty: the merge
    # refuses to run from any of the three. over 1 s: the command runs twice,
    # each run a process of its own that starts dozens of gits
    commit_on_main(repo, writing("NOTES.md", "x\n"))
    git(repo, "push", "origin", "main")
    git(repo, "switch", "-c", "review", "main^")
    (repo / models.MODELS_FILE).write_text("{ half an edit\n", encoding="utf-8")
    # plain `git worktree add` answers this one by rewriting the caller's config
    git(repo, "config", "worktree.useRelativePaths", "true")
    before = everything(repo, bare)

    assert run_check(repo, ROW) == (1, "", f"refused: {unclaimed_refusal((ROW, 'zai', 'glm-5'))}\n")
    assert run_check(repo, ROW, SEED) == (
        0,
        f"ok {ROW} at {tips[ROW]}\nok {SEED} at {tips[SEED]}\n",
        "",
    )
    assert everything(repo, bare) == before


def test_a_branch_the_base_holds_keeps_its_remote_ref(tmp_path):
    # the merge deletes such a ref, which closes its PR
    repo, bare = build_repo(tmp_path)
    tip = git(repo, "rev-parse", "main").strip()
    git(repo, "push", "origin", f"main:refs/heads/{ROW}")

    assert run_check(repo, ROW) == (0, f"ok {ROW} at {tip}: already merged\n", "")
    assert git(bare, "rev-parse", f"refs/heads/{ROW}").strip() == tip


@pytest.mark.parametrize(
    ("base_edits", "name", "message"),
    [
        pytest.param(
            {},
            "pricelog/none",
            "error: command ['git', 'fetch', 'origin', 'main', 'pricelog/none'] failed: ",
            id="no-such-branch",
        ),
        # fetched as given, it would write the local branch
        pytest.param(
            {},
            f"{ROW}:refs/heads/written",
            f"error: '{ROW}:refs/heads/written' is not a branch name\n",
            id="a-refspec",
        ),
        pytest.param(
            {models.MODELS_FILE: "{\n"},
            ROW,
            f"error: HEAD: {models.MODELS_FILE} is not valid json: ",
            id="a-broken-base-copy",
        ),
    ],
)
def test_a_failure_no_branch_caused_is_no_verdict(tmp_path, base_edits, name, message):
    repo, bare = row_and_seed(tmp_path)
    for path, text in base_edits.items():
        commit_on_main(repo, writing(path, text))
        git(repo, "push", "origin", "main")
    before = everything(repo, bare)

    code, out, err = run_check(repo, name)

    assert (code, out, err[: len(message)]) == (2, "", message)
    assert everything(repo, bare) == before


@pytest.mark.parametrize(
    "stopped_checks",
    [
        pytest.param("os.kill(os.getpid(), signal.SIGTERM) or checks(*args)", id="before"),
        # nothing is left to run but the cleanup, and the branches pass
        pytest.param("(checks(*args), os.kill(os.getpid(), signal.SIGTERM))[0]", id="after"),
    ],
)
def test_a_stop_signal_gives_no_verdict_and_removes_the_worktree(tmp_path, stopped_checks):
    repo, bare = row_and_seed(tmp_path)
    before = everything(repo, bare)
    stop = f"checks = automerge.pre_flight\nautomerge.pre_flight = lambda *args: {stopped_checks}"

    assert run_check(repo, ROW, SEED, before=stop) == (2, "", "error: stopped by SIGTERM\n")
    assert everything(repo, bare) == before


@pytest.mark.parametrize(
    ("attributes", "line"),
    [
        ("user", "*.json working-tree-encoding=UTF-16"),
        (".git/info", "*.json filter=mine"),
    ],
)
def test_the_users_git_attributes_do_not_reach_the_checks(tmp_path, attributes, line):
    # either one rewrites the row schema in the worktree, which the checks read
    # from disk: a schema edited that way can pass a row the merge refuses
    repo, _bare = row_and_seed(tmp_path)
    (repo / attributes).mkdir(exist_ok=True)
    (repo / attributes / "attributes").write_text(f"{line}\n", encoding="utf-8")
    git(repo, "config", "core.attributesFile", str(repo / "user" / "attributes"))
    git(repo, "config", "filter.mine.smudge", "echo '{}'")
    git(repo, "config", "filter.mine.required", "true")

    assert run_check(repo, ROW) == (1, "", f"refused: {unclaimed_refusal((ROW, 'zai', 'glm-5'))}\n")


def test_the_users_git_hooks_do_not_run(tmp_path):
    repo, _bare = row_and_seed(tmp_path)
    ran = tmp_path / "ran"
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    (hooks / "post-checkout").write_text(f"#!/bin/sh\necho directory >> {ran}\n", encoding="utf-8")
    (hooks / "post-checkout").chmod(0o755)
    git(repo, "config", "core.hooksPath", str(hooks))
    git(repo, "config", "hook.mine.event", "post-checkout")
    git(repo, "config", "hook.mine.command", f"echo config >> {ran}; :")

    assert run_check(repo, ROW, SEED)[0] == 0
    assert not ran.exists()
    # the same worktree made by plain git runs the hooks, so the silence above is the command's
    git(repo, "worktree", "add", "--detach", str(tmp_path / "plain"), "main")
    assert "directory" in ran.read_text(encoding="utf-8")
