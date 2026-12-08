# Prompt 121 — Characterization Tests for `data.js` (Deliverable 5a)

## Objective

Handout 5a: before `web/src/api/data.js` is switched to the API, pin its current behaviour.

- Cover every function with normal input, empty data and bad input.
- Note anything that looks like a bug instead of fixing it.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the tests;
  - the main agent applied and ran them.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-89` (tests);
  - `AGENT-93` (this prompt and Entry 111);
  - `evidence/final/characterization-before.txt`.

## 1. Human prompts (verbatim)

> continue with Phase 6

> Please help me get to the final outcome if we can parallelize

## 2. How the agent did it

1. **Written in parallel.** The tests were written at the same time as the page's component
   tests.
2. **Run first in a scratch copy.** The subagent ran them in a scratch copy (107 passed) without
   writing to the repository.
3. **Run in place, then committed.** The main agent applied them, ran them in place, and
   committed them on their own before any `data.js` change.
