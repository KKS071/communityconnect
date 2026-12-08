# Prompt 107 — Backend Plan Task 4: Runtime Settings and Processor Wiring (S-6 D28, D38)

## Objective (handout 4d bounded-task prompt)

> Implement S-6 D28 and D38 from docs/backend-design.md §6. Change only `app/settings.py`,
> `app/processor.py`, `app/main.py` and `tests/test_runtime_settings.py` (new). Do not change any
> other `app/` file, `tests/api/`, `tests/acceptance/`, `tests/conftest.py`, `docs/` or
> `pytest.ini`. Show me a plan and wait. Stop when `python -m pytest
> tests/test_runtime_settings.py` and the full `python -m pytest` pass, with no new failures.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the tests;
  - the main agent wrote the code.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-53` (tests, written first);
  - `AGENT-54` (code);
  - `AGENT-55` (this prompt and Entry 97).

## 1. Human prompts (verbatim)

> continue with Phase 5, task 4

> approved, go ahead with task 4

## 2. How the agent did it

1. **Plan.** The plan was shown while task 3's suite ran, and approved after task 3 was
   committed.
2. **Tests first.** The `test-writer` subagent was briefed with the agreed interface and the doc
   sources only.
   - Fixtures restore the processor, and reload `app.settings` after any environment change.
3. **Code.**
   - Settings parse the environment at import.
   - `configure_from_settings` reads `app.settings` when called.
   - `main.__getattr__` calls it before `create_app()`. On an error, `_app` stays unset.
4. **Checks:**
   - the new tests;
   - a manual uvicorn start with `PROCESSOR=bogus`, under a 20-second `perl alarm` because macOS
     has no `timeout` command;
   - the full suite, with its failure ids compared against task 3's.
