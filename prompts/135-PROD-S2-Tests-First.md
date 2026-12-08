# Prompt 135 — S-2 Tests, Written Before the Code

## Objective

Write the S-2 tests from the accepted design and criteria only, before any S-2 code:
- the design: `docs/design/S-2.md`;
- the contract: `docs/backend-design.md` INV-18 to INV-23 and the S-2 rows of §4;
- the criteria: backlog AC-7 to AC-10 and AC-39 to AC-43.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the tests;
  - the main agent applied and ran them.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-118` (`tests/test_s2_status.py`, `tests/test_export_openapi.py`);
  - `AGENT-120` (this prompt and Entry 125).

## 1. Human prompt (verbatim)

> Yes, please start the next stage and continue until you are complete with all stages

## 2. How it was done

1. **The tests.** `test-writer` worked only inside the repository's git-ignored work folder. It
   wrote 71 test functions (152 cases):
   - the nine planned AC tests;
   - tests that try to break INV-18 to INV-23 and R1 to R5;
   - the §7 edge cases;
   - a concurrency test for D4.

   It also updated the export test's route list (a contract change, done after the contract).
2. **Open points listed by test-writer:**
   - **Point 4, an unchanged status in the seed function:** settled in Entry 124, which changed
     D11.
   - **Points 3, 5 and 6:** the window uses `app.clock.now()`; the hook is looked up through
     `app.events` at call time; a failing hook gives 500 with nothing committed. All three follow
     from D6, D8 and INV-20; the code follows them.
3. **Run before the code:** 138 failed and 26 passed. The ones that pass are 404 checks on
   routes that do not exist yet, the export test's unchanged routes, and seed checks.
