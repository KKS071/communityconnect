# Prompt 113 — Backend Plan Task 10: Built Page Served at `/app/` (ADR 0005; S-1 FA-1, D21)

## Objective

Implement `docs/plans/backend-plan.md` task 10: mount `web/dist` at `/app`, only when it exists,
with no catch-all route.

Files:
- `app/main.py`;
- `tests/test_static.py` (new).

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the tests;
  - the main agent wrote the code.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-68` (tests, written first);
  - `AGENT-73` (code);
  - `AGENT-74` (this prompt and Entry 103).

## 1. Human prompts (verbatim)

> continue with Phase 5, task 10

> commit task 10 when the suite finishes

## 2. How the agent did it

1. **Tests first.** The tests were drafted while task 7 was still open.
2. **Code applied after task 9.** The code went in only after task 9 was committed and both
   task 7 reviews had run, because the reviews read `app/main.py`.
3. **Suite error, investigated.**
   - The full suite had one setup error in an S-1 test: a dropped database connection.
   - The agent checked the PostgreSQL log, re-ran that test, and re-ran the S-1 and static test
     files before committing.
   - The ledger entry records the error and the re-runs as they happened.
