# Prompt 109 — Backend Plan Task 6: Payment-Run Endpoint with Run Lock (AC-19, AC-20, AC-22; INV-10, INV-11, INV-13, INV-15)

## Objective (handout 4d bounded-task prompt)

> Implement `POST /payment-runs` (S-6 D32, D36) from docs/backend-design.md §4–§5. Change only
> `app/main.py`, `app/db.py` and `tests/test_run_lock.py` (new). Do not change
> `app/payments.py`, `app/access.py`, `app/models.py`, `tests/api/`, `tests/acceptance/`,
> `tests/conftest.py`, `docs/` or `pytest.ini`. Show me a plan and wait. Stop when the
> `/payment-runs` tests in `tests/api` pass and the full `python -m pytest` has no new failures.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the tests;
  - the main agent wrote the code.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-59` (tests, written first);
  - `AGENT-60` (code);
  - `AGENT-61` (this prompt and Entry 99).

## 1. Human prompts (verbatim)

> continue with Phase 5, task 6

> approved, go ahead with task 6

> commit task 6 when the suite finishes

> commit task 6 when the suite finishes. Let's complete the rest of the tasks

## 2. How the agent did it

1. **Plan.** The plan was shown and approved.
2. **Tests first.** The `test-writer` subagent wrote 8 lock tests from D31, D32 and INV-15.
3. **Code.**
   - `db.payment_run_lock()` is a context manager on its own connection.
   - The route is registered inside `create_app()` under `if settings.DEMO_MODE`.
4. **Checks:**
   - the lock tests;
   - the run-route subset of `tests/api`. `test_inv13`'s only failure was its final
     manual-payment call;
   - the full suite, with its failure ids compared against task 5's.
