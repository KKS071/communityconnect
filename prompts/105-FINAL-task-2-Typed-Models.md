# Prompt 105 — Backend Plan Task 2: Typed Request and Response Models (INV-4, INV-7, INV-8, INV-14)

## Objective (handout 4d bounded-task prompt)

> Implement INV-4, INV-7, INV-8, INV-14 from docs/backend-design.md (section 7 spec layer).
> Change only `app/models.py` (new) and `tests/test_models.py` (new). Do not change
> `app/main.py`, any other `app/` file, `tests/api/`, `tests/acceptance/`, `tests/conftest.py`,
> `docs/` or `pytest.ini`. Show me a plan and wait. Stop when `python -m pytest
> tests/test_models.py` and the full `python -m pytest` pass.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the tests;
  - the main agent wrote the models.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-48` (tests, written first);
  - `AGENT-49` (`app/models.py`);
  - `AGENT-50` (this prompt and Entry 95).
  - All applied and committed together as one task commit.

## 1. Human prompts (verbatim)

> continue with Phase 5, task 2

> approved, go ahead with task 2

> approved, apply AGENT-48 and write app/models.py

## 2. How the agent did it

1. **Plan.** The agent showed the bounded-task plan and waited for approval (AGENTS.md rule 1).
   - It proposed one change from `docs/plans/backend-plan.md`: `to_invalid` returns a string,
     because `app/models.py` must not import `app/main.py`.
2. **Tests first.** The `test-writer` subagent was briefed with the agreed interface and the doc
   sources only. It wrote 44 tests (215 cases) and listed the points the docs left open. The
   human approved them as written.
3. **Code.** The agent wrote the models.
   - Value rules raise `PydanticCustomError("cc_value", message)`.
   - `to_invalid` returns "Invalid request body" if any error is not a value rule, and otherwise
     the first error's message. Pydantic reports errors in field order.
   - `today` uses a `mode="before"` validator to refuse an explicit null as a shape error.
   - Dates use `re.fullmatch` with `[0-9]`, so a trailing newline and non-ASCII digits are
     refused.
4. **Runs.**
   - `pytest tests/test_models.py`: 215 passed.
   - Full suite: 113 failed and 596 passed. The 113 are the same red tests as `api-red.txt`.
