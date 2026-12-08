# Prompt 119 — API Property Test (Deliverable 6b)

## Objective

Handout 6b: a property-based test that sends random valid and invalid requests to the API and,
after every request, checks an invariant through the API.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the test;
  - the main agent applied and ran it.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-75` (the test);
  - `AGENT-87` (this prompt and Entry 109);
  - `evidence/final/property-test.txt`.

## 1. Human prompts (verbatim)

> Is there a way to parallelize the work

> yes, start B to E in parallel

> Please help me get to the final outcome if we can parallelize

## 2. How the agent did it

1. **Drafted in parallel, not run.** The test was drafted while the backend suite was using the
   test database, and was not run then.
2. **Run once the database was free.** After the green run was committed and the database was
   free, it was applied and run on its own.
