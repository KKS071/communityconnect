# Prompt 112 — Backend Plan Task 9: Demo-Data Loader (FM-7-1)

## Objective

Implement `scripts/load_demo_data.py` (`docs/plans/backend-plan.md` task 9):
- it refuses a schema that isn't empty;
- it seeds through `app/seed.py`, plus the API through `TestClient(create_app())`;
- it prints the users table.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the tests;
  - the main agent wrote the loader;
  - the `reviewer` subagent ran headless on task 7 (twice).
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-67` (tests, written first);
  - `AGENT-71` (loader and `seed.schema_is_empty()`);
  - `AGENT-72` (this prompt and Entry 102).

## 1. Human prompts and answers (verbatim)

> continue with Phase 5, task 9

> commit task 9 when the suite finishes

Answer to the agent's question about the empty-schema check:
- "Add seed.schema_is_empty() (Recommended)".

## 2. How the agent did it

1. **Tests first.** The tests were drafted with an agreed interface:
   - `load()` returns the user ids;
   - `NotEmpty` is raised for a schema with data;
   - `main(argv)` returns 0 or 1.

   Every check goes through the API.
2. **Asked about the SQL location.** The agent stopped to ask where the empty-schema query may
   live (AGENTS.md "Change only the files the task prompt names... stop and ask").
3. **Loader.**
   - Communities, units, users and memberships come from `app/seed.py`.
   - Requests and schedules go through the API.
   - AC-6's "In progress" status is set with `seed.set_request_status`.
4. **Checks:**
   - task 9's tests;
   - the full suite;
   - one manual run on a fresh schema, then a second run on the same schema, saved as
     `evidence/final/demo-data.txt`.
5. **Task 7 review.** The first review run was interrupted. The agent kept its file as evidence
   and re-ran it under the label `task-7-rerun`.
