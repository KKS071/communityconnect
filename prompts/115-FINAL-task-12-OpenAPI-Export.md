# Prompt 115 — Backend Plan Task 12: OpenAPI Export Script (handout 2b; backend-design §7)

## Objective

Implement `docs/plans/backend-plan.md` task 12:
- `scripts/export_openapi.py` writes the API's OpenAPI document to `docs/openapi.json`;
- with `--check` it fails when the file is out of date.

## Execution

- Dates: 2026-12-07 and 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the tests;
  - the main agent wrote the script.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-70` (tests, written first);
  - `AGENT-79` (script);
  - `AGENT-81` (this prompt and Entry 105).

## 1. Human prompts (verbatim)

> continue with Phase 5, task 12

> commit task 12 when the suite finishes

> commit docs/openapi.json when the export is done

> run the green run when task 12 is done

## 2. How the agent did it

1. **Tests first.** The tests were drafted while earlier tasks ran.
2. **Script.**
   - It sets `settings.DEMO_MODE` before `create_app()`, so `/payment-runs` is part of the
     exported contract, and restores it in `finally`.
   - The output uses sorted keys and an indent, so the file diffs cleanly.
3. **One run for the suite and the green run.** To save one 13- to 16-minute run, task 12's
   full-suite check was run verbose and saved as `evidence/final/green.txt`. Nothing committed
   after task 12 changes code: `docs/openapi.json`, the ledger and `green.txt` itself.
