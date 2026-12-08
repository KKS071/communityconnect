# Prompt 110 — Backend Plan Task 7: Manual-Payment Endpoint (AC-21; INV-9, INV-12, INV-14, INV-17)

## Objective (handout 4d bounded-task prompt)

> Implement `POST /communities/{community_id}/units/{unit_id}/manual-payments` (S-6 D27, D37)
> from docs/backend-design.md §4–§5. Change only `app/main.py`, `app/payments.py`, `app/db.py`
> and `tests/test_manual_payment_errors.py` (new). Do not change `app/access.py`,
> `app/models.py`, `tests/api/`, `tests/acceptance/`, `tests/conftest.py`,
> `tests/test_s6_payments.py`, `docs/` or `pytest.ini`. Show me a plan and wait. Stop when the
> manual-payment tests in `tests/api` pass and the full `python -m pytest` has no new failures.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the tests;
  - the main agent wrote the code;
  - the `reviewer` subagent ran headless on task 6.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-62` (tests, written first);
  - `AGENT-63-v2` (code);
  - `AGENT-64` (this prompt and Entry 100).

## 1. Human prompts (verbatim)

> continue with Phase 5, task 7

> approved, go ahead with task 7

> commit task 7 when the suite finishes

> commit task 7 and 8 when the suite finishes

## 2. How the agent did it

1. **Tests first.** The tests were drafted while task 6's suite ran.
2. **Code prepared in the scratch folder.** It was applied only after task 6 was committed and
   its review had run, so the review read task 6's code alone.
3. **Patch built twice.**
   - The first patch included compiled cache files and failed `git apply --check`.
   - Deleting them with `rm -rf` was refused by the project's permission rules.
   - So the v2 patch was built from the three source files only.
4. **One suite run for tasks 7 and 8.** They change different files, so one full suite run
   covered both, to save about 11 minutes. Each is still its own commit.
