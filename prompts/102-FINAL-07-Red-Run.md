# Prompt 102 — FINAL-07: Red Run of `tests/api/`, Before the Lock (Deliverable 4b)

## Objective

Run the reviewed API tests before any build code (step 2 of handout 4b, after the two review
changes in Entries 90 and 91) and save the raw output as `evidence/final/api-red.txt`.

The lock is a later, separate commit:
- the `tests/api/` deny rule;
- the tag `final-tests-locked`.

It waits for Kundan Singh's G-3 decision and his answers to the six open review questions.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent. No subagent.
- Human: Gustavo Abreu.
- Output: `evidence/final/api-red.txt`, and
  `agent-patches/AGENT-45-FINAL-ledger-and-prompt-red-run.patch` (this prompt and Entry 92).
  AGENT-44, a combined red-run-and-lock draft with placeholders, was not used.

## 1. Human prompts (verbatim)

> run the red run and save api-red.txt

> draft the lock commit ledger entry

> apply it and commit

> option b, commit the red run now

## 2. How the agent did it

- **The run:**
  - Command: `mkdir -p evidence/final && .venv/bin/python -m pytest tests/api -v 2>&1 | tee evidence/final/api-red.txt`.
  - The permission settings allowed it.
  - It ran for 644 s in the background.
  - Midway the agent checked `pg_stat_activity` and found no blocked query: the run was slow, not
    stuck.
- **The check:** the agent grouped the `E` lines of every failure. All 113 failures are a 404
  from a missing route or a missing OpenAPI part. No failure comes from a fixture error, a timeout
  or an expected value.
- **Why the lock was not committed:**
  - When asked to apply and commit the combined draft, the agent stopped. The deny rule was not in
    `.claude/settings.json`, which the agent may not edit.
  - Entry 92 still had placeholders for who locks, for G-3 and for the open questions.
  - The human chose to commit the red run alone.
- **The file:** `api-red.txt` is the raw tool output, unedited. Its sha256 is in Entry 92.
