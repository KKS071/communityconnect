# Prompt 108 — Backend Plan Task 5: Manager and Unit Access Helpers (INV-2, INV-16, INV-17)

## Objective (handout 4d bounded-task prompt)

> Implement the access rules for INV-2, INV-16 and INV-17 from docs/backend-design.md (S-6 D36
> step 2, D37 steps 3–4). Change only `app/access.py` and `tests/test_access.py` (new). Do not
> change any other `app/` file, `tests/api/`, `tests/acceptance/`, `tests/conftest.py`, `docs/`
> or `pytest.ini`. Show me a plan and wait. Stop when `python -m pytest tests/test_access.py`
> and the full `python -m pytest` pass, with no new failures.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the tests;
  - the main agent wrote the helpers.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-56` (tests, written first);
  - `AGENT-57` (helpers);
  - `AGENT-58` (this prompt and Entry 98).

## 1. Human prompts (verbatim)

> continue with Phase 5, task 5

> approved, go ahead with task 5

> commit task 5 when the suite finishes

## 2. How the agent did it

1. **Plan.** The plan was shown and approved.
2. **Tests first.** The `test-writer` subagent was briefed with the agreed interface, the
   `world` fixture data and the doc sources only.
3. **Code.** Three helpers were added after the existing ones. Each raises the same `NotFound`
   for a hidden and a missing record (INV-2).
4. **Checks:**
   - the new tests;
   - the full suite, with its failure ids compared against task 4's.
