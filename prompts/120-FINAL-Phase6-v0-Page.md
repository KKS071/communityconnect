# Prompt 120 — Phase 6 Step 2: v0 Page on a localStorage Data Module

## Objective

Build the page (S-1 FA-1, S-6 FA-1/FA-2) with `web/src/api/data.js` as its only data module.

The data module is backed by localStorage first, so it can be pinned by characterization tests
(5a) before it is switched to the API (5b). The function names and signatures are those in
`docs/plans/backend-plan.md`.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the main agent wrote the page;
  - the `test-writer` subagent wrote the component tests.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-88` (page);
  - `AGENT-90` (component tests);
  - `AGENT-92` (this prompt and Entry 110).

## 1. Human prompts (verbatim)

> continue with Phase 6

> Please help me get to the final outcome if we can parallelize

## 2. How the agent did it

1. **Page.** Written in the scratch folder.
   - A build check was first done by copying the files into `web/`, which was a process slip.
   - The agent reverted that, then applied the files as a patch.
2. **Two parallel `test-writer` jobs:**
   - component tests, for the 80% page coverage gate;
   - characterization tests for `data.js` (5a), which are committed separately, before any
     change to `data.js`.
3. **Checks.** Coverage and build were run in the repository before committing.
