# Prompt 99 — Backend plan task 1: Pin Exact Dependency Versions (FM-7-2)

## Objective

Carry out task 1 of `docs/plans/backend-plan.md`: pin every dependency to an exact version, and
move mutation-testing tools to their own file, so that a fresh clone installs the versions the
suite passed with and needs no Rust toolchain.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent. No subagent.
- Human: Gustavo Abreu.
- Output: `agent-patches/AGENT-38-FINAL-task-1-pin-requirements.patch` (`requirements.txt`,
  `requirements-mutation.txt`), applied by the agent on the human's explicit instruction.
  `agent-patches/AGENT-39-FINAL-ledger-and-prompt-task-1.patch` holds this prompt and Entry 89.

## 1. Human prompts (verbatim)

> continue with Phase 5, task 1

> commit

Answers given through the agent's questions:
- Lock order: "Do task 1 now (Recommended)".
- File split: "Two files (Recommended)".
- Applying AGENT-38: "Apply it for me".

## 2. How the agent did it

- **Lock-order exception.** The approved plan says task 1 starts after `tests/api/` is locked, but
  `final-tests-locked` does not exist yet. The agent asked. The human chose to do task 1 now,
  because pinning changes neither application code nor any test. Tasks 2 onward still wait for
  the lock.
- **File split.** The plan's three-file split would leave `pytest` out of the
  `pip install -r requirements.txt` command in README and AGENTS.md, which are human-only. The
  agent offered options, and the human chose two files:
  - `requirements.txt`: runtime and test tools;
  - `requirements-mutation.txt`: `-r requirements.txt`, mutmut and libcst.
- **Versions.** Read with `pip list --format=freeze` from the project venv (Python 3.12.12), where
  the full suite had passed (202 tests). `pip check` reported no broken requirements.
  - `starlette` and `pydantic` are pinned on their own lines. They were already installed through
    FastAPI, but `app/main.py` imports `starlette`, and plan task 2 imports `pydantic` directly.
    No new package was added.
- **Applying.** AGENTS.md lists `requirements.txt` as human-only. The human first said "commit"
  twice without applying the patch, then explicitly told the agent to apply it ("Apply it for
  me"). The agent applied it unchanged.
