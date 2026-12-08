# Prompt 128 — Final Green Run and Lock Check (Deliverable 4f, before the PR)

## Objective

Before the final PR, re-run every backend test on the final code and repeat the lock check, so the
PR carries current green evidence. Handout 4f says to run the lock check again before `v1.0`.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Human: Gustavo Abreu.
- Outputs:
  - `evidence/final/green-final.txt`;
  - `evidence/final/lock-check-final.txt`;
  - `AGENT-110` (this prompt and Entry 118).

## 1. Human prompts (verbatim)

> let's continue

> yes

## 2. How it was done

1. **First attempt, not kept.** `python -m pytest -v` at `b7b2a8c` gave 875 passed and 1 error in
   53 min 41 s.
   - The error was `psycopg.OperationalError: server closed the connection unexpectedly` while
     setting up `tests/api/test_contract_errors_api.py::test_get_request_404_bad_or_missing_id_api[abc]`.
   - That test passed on re-run (8 cases).
   - The agent found a local `pgagent` from a PostgreSQL 18 install, logging in to port 5432
     unsuccessfully about every 5 seconds, which is a likely source of the dropped connections.
2. **Second attempt, kept.** The same command gave **876 passed, 0 failed, 0 errors in
   753.34 s**. Its raw output is `evidence/final/green-final.txt`.
3. **Lock check.** Run against the lock commit `929b9ec`, because the tag `final-tests-locked` is
   not in this clone. It printed nothing.
