# Prompt 111 — Backend Plan Task 8: `seed.set_request_status` for the AC-6 Demo (S-1 D13, D17 FA-4)

## Objective

Implement `app/seed.py::set_request_status(request_id, status)` (S-1 D17 FA-4), so the demo-data
loader (task 9) can show AC-6. The API still exposes no status change.

Files:
- `app/seed.py`;
- `tests/test_seed.py` (new).

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the tests;
  - the main agent wrote the code.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-65` (tests, written first);
  - `AGENT-66` (code);
  - `AGENT-67b` (this prompt and Entry 101).
  - The number AGENT-67 was already used by task 9's tests.

## 1. Human prompts (verbatim)

> commit task 6 when the suite finishes. Let's complete the rest of the tasks

> continue with Phase 5, task 8

> commit task 7 and 8 when the suite finishes

## 2. How the agent did it

1. **Under the approved plan.** The human asked to complete the remaining tasks, so task 8
   followed `docs/plans/backend-plan.md` task 8 without a separate plan step.
2. **Tests first.** The `test-writer` subagent drafted the tests while task 6's suite ran.
3. **Code.** The function was added after `set_dues`, in the same style:
   - it validates first;
   - then runs `UPDATE ... RETURNING id`;
   - and raises `ValueError` when no row matches.
4. **Shared suite run.** One full suite run covered tasks 7 and 8.
