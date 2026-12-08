# Prompt 117 — Green Run and Lock Check (Deliverable 4f)

## Objective

Handout 4f:
1. When every test passes (the API tests and every acceptance test from Milestones 1 and 2),
   save the output as `evidence/final/green.txt`.
2. Check that the locks held, with
   `git diff --stat final-tests-locked HEAD -- tests/api tests/acceptance`.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Human: Gustavo Abreu.
- Outputs:
  - `evidence/final/green.txt`;
  - `evidence/final/lock-check.txt`;
  - `AGENT-83` (this prompt and Entry 107).

## 1. Human prompt (verbatim)

> run the green run when task 12 is done

## 2. How the agent did it

1. **Green run.** Task 12's full-suite check was run with `-v` and teed to
   `evidence/final/green.txt`. It ran on the code task 12 then committed. The only commits after
   it, `docs/openapi.json` and the ledger, change no code.
2. **Lock check.** The tag `final-tests-locked` does not exist locally, so the check was run
   against the lock commit `929b9ec`. The output was saved with the commands that produced it.
3. **Reviewer runs.** This entry records the three reviewer runs of tasks 6 and 7 in one place,
   because the ledger audit (FM-8-2) found they had no entry of their own.
