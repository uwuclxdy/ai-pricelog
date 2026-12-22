"""Ask whether the merge would refuse pipeline PR branches, without merging.

`ai-pricelog-check-branch <branch>...` runs `automerge.pre_flight`, every check
the merge runs before its first merge commit, on the branches as one burst in
merge order. the checks read `HEAD` and the working tree of the directory they
run in, so they run in a temporary detached worktree of `origin/<base>`: the
caller's checkout may sit on any branch, be dirty or be behind, and is neither
read for the verdict nor changed.

exit codes: 0 the pre-flight passes, 1 it refuses a branch, 2 no verdict. every
failure that says nothing about a branch exits 2, an unexpected one included,
because a caller reads 1 as a verdict.
"""

from __future__ import annotations

import argparse
import os
import shutil
import signal
import sys
import tempfile
import traceback
from pathlib import Path

from ai_pricelog import automerge, pr, validate

_STOP_SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)

# git runs a user's hooks and file monitor for the commands below too, and a
# fetch can start a repack that prunes other worktrees' entries. a hook comes
# from the hooks directory or from `hook.<name>.*` config, which
# `core.hooksPath` does not reach. attributes can rewrite the files the checks
# read in the worktree, so only the base's own ones hold there. a worktree with
# relative paths writes a repository extension into the caller's config
_GIT_CONFIG = {
    "core.attributesFile": os.devnull,
    "attr.tree": "HEAD",
    "core.hooksPath": os.devnull,
    "hook.post-checkout.enabled": "false",
    "hook.post-index-change.enabled": "false",
    "hook.reference-transaction.enabled": "false",
    "core.fsmonitor": "false",
    "maintenance.auto": "false",
    "worktree.useRelativePaths": "false",
}
# a hook's environment names the caller's repo in these, over any cwd
_GIT_REPO_ENV = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")


class _Stopped(BaseException):
    """A stop signal arrived; no `except Exception` on the way out may swallow it."""


def _stop(signum: int, _frame: object) -> None:
    # one signal is enough: a second one must not break the exit code of the first
    for each in _STOP_SIGNALS:
        signal.signal(each, signal.SIG_IGN)
    raise _Stopped(signal.Signals(signum).name)


def _heeded_signals() -> set[signal.Signals]:
    """The stop signals but those the caller set to ignored (nohup, a background job)."""
    return {each for each in _STOP_SIGNALS if signal.getsignal(each) is not signal.SIG_IGN}


def _heed_held_signal() -> None:
    for each in sorted(signal.sigpending() & _heeded_signals()):
        raise _Stopped(each.name)


class _StoppableRunner(pr.PrRunner):
    """Runs each command to its end, and starts none once a held stop signal has arrived."""

    def run(self, cmd: list[str], cwd: Path) -> str:
        _heed_held_signal()
        return super().run(cmd, cwd)


def _isolate_git(runner: pr.PrRunner, repo_root: Path) -> None:
    """Set this process's environment so that no git it starts runs the user's hooks or filters.

    a filter is switched off by its own name, because the repo's
    `info/attributes`, which no setting turns off, can name one too.
    """
    for name in _GIT_REPO_ENV:
        os.environ.pop(name, None)
    os.environ["GIT_ATTR_NOSYSTEM"] = "1"
    config = dict(_GIT_CONFIG)
    names = runner.run(["git", "config", "--null", "--name-only", "--list"], cwd=repo_root)
    for name in names.split("\0"):
        if name.startswith("filter."):
            driver = name.rpartition(".")[0]
            config |= {f"{driver}.{key}": "" for key in ("clean", "smudge", "process")}
            # git fails on a required filter that has no command
            config[f"{driver}.required"] = "false"
    count = int(os.environ.get("GIT_CONFIG_COUNT") or 0)
    for index, (key, value) in enumerate(config.items(), start=count):
        os.environ[f"GIT_CONFIG_KEY_{index}"] = key
        os.environ[f"GIT_CONFIG_VALUE_{index}"] = value
    os.environ["GIT_CONFIG_COUNT"] = str(count + len(config))


def _require_branch_name(runner: pr.PrRunner, repo_root: Path, name: str) -> None:
    """Refuse a name `git fetch` would read as an option or as a refspec that writes a local ref."""
    try:
        if name.startswith("-"):
            raise pr.PrError("an option")
        runner.run(["git", "check-ref-format", f"refs/heads/{name}"], cwd=repo_root)
    except pr.PrError as exc:
        raise automerge.NoVerdictError(f"{name!r} is not a branch name") from exc


def _tip(runner: pr.PrRunner, repo_root: Path, branch: str) -> str:
    return runner.run(
        ["git", "rev-parse", "--verify", f"origin/{branch}^{{commit}}"], cwd=repo_root
    ).strip()


def _pre_flight(
    branches: list[str], repo_root: Path, runner: pr.PrRunner, base: str
) -> automerge.PreFlight:
    """The merge's pre-flight, run in a temporary worktree of the base that is gone afterwards.

    the stop signals are held for as long as the worktree exists, for git as
    well (a child inherits the mask), and _StoppableRunner acts on a held one
    between two commands. a handler that raises can lose a git it just started
    (`Popen` has forked and not returned), which then writes into the worktree
    entry while it is removed and leaves it behind. they stay held on return,
    and main acts on one that arrived after the last look.
    """
    base_sha = _tip(runner, repo_root, base)
    signal.pthread_sigmask(signal.SIG_BLOCK, _heeded_signals())
    worktree = Path(tempfile.mkdtemp(prefix="ai-pricelog-check-"))
    try:
        runner.run(["git", "worktree", "add", "--detach", str(worktree), base_sha], cwd=repo_root)
    except pr.PrError:
        shutil.rmtree(worktree, ignore_errors=True)
        raise
    try:
        return automerge.pre_flight(branches, worktree, _StoppableRunner(), base)
    except validate.ValidationError as exc:
        # the message names the schema file by a path that is gone when it is read
        message = str(exc).replace(f"{worktree}/", f"origin/{base}:")
        raise automerge.NoVerdictError(message) from exc
    finally:
        runner.run(["git", "worktree", "remove", "--force", str(worktree)], cwd=repo_root)


def check_branches(
    branches: list[str], repo_root: Path, runner: pr.PrRunner, base: str
) -> list[str]:
    """One `ok` line per branch the pre-flight passes, in the order given."""
    for name in (base, *branches):
        _require_branch_name(runner, repo_root, name)
    automerge.fetch_burst(branches, repo_root, runner, base)
    tips = {branch: _tip(runner, repo_root, branch) for branch in branches}
    checked = _pre_flight(branches, repo_root, runner, base)
    for branch, sha in tips.items():
        # the checks read the ref, which another fetch in this repo can move
        if _tip(runner, repo_root, branch) != sha:
            raise automerge.NoVerdictError(f"origin/{branch} moved during the check; re-run")
    return [
        f"ok {branch} at {tips[branch]}" + ("" if branch in checked.kept else ": already merged")
        for branch in branches
    ]


def _answer(branches: list[str], base: str | None) -> tuple[int, str]:
    """The exit code and what to print with it."""
    runner = pr.PrRunner()
    try:
        repo_root = Path.cwd()
        _isolate_git(runner, repo_root)
        base = base or pr.default_branch(runner, repo_root)
        return 0, "\n".join(check_branches(branches, repo_root, runner, base))
    except (automerge.NoVerdictError, pr.PrError) as exc:
        return 2, f"error: {exc}"
    except automerge.AutoMergeError as exc:
        return 1, f"refused: {exc}"
    except Exception as exc:
        return 2, f"{traceback.format_exc()}error: {type(exc).__name__}: {exc}"


def _print_answer(code: int, text: str) -> int:
    """Print to stdout on 0, else to stderr; return the exit code, 2 when the stream is closed."""
    stream = sys.stderr if code else sys.stdout
    try:
        print(text, file=stream, flush=True)
    except OSError as exc:
        # python flushes the stream again at exit, and a failure there exits 120
        os.dup2(os.open(os.devnull, os.O_WRONLY), stream.fileno())
        if code == 0:
            _print_answer(2, f"error: cannot write to stdout: {exc.strerror}")
        return 2
    return code


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="ai-pricelog-check-branch",
        description="run the merge's own checks on pipeline PR branches; never merge",
        epilog="exit codes: 0 the checks pass, 1 they refuse a branch, 2 no verdict",
    )
    parser.add_argument(
        "branches",
        nargs="+",
        help="pricelog branches in merge order: oldest first, newest last",
    )
    parser.add_argument(
        "--base",
        help="the default branch to check against (default: gh's defaultBranchRef)",
    )
    args = parser.parse_args()
    try:
        try:
            for each in _heeded_signals():
                signal.signal(each, _stop)
            code, text = _answer(args.branches, args.base)
        finally:
            # an answer reached before the worktree existed comes with no signal held
            signal.pthread_sigmask(signal.SIG_BLOCK, _heeded_signals())
        _heed_held_signal()
    except _Stopped as exc:
        code, text = 2, f"error: stopped by {exc}"
    return _print_answer(code, text)
