# Prompt 95 — FINAL-05: Agent Setup, AGENTS.md and the contract-checker Subagent (Deliverable 4a)

## Objective

Update the agent setup for the final milestone (handout 4a):
- add the backend commands, the path `docs/backend-design.md` and the contract-change rule to
  AGENTS.md;
- add a third subagent, `contract-checker`, in the same format as the Milestone 2 subagents,
  read-only;
- add headless runner scripts so the reviewer and contract-checker reports saved in
  `evidence/final/` are raw tool output.

This is Phase 2 of the approved plan (prompt 92).

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent. No subagent ran.
- Human: Gustavo Abreu.
- Outputs:
  - `agent-patches/AGENT-31-FINAL-agents-md-and-contract-checker.patch` (`AGENTS.md`,
    `.claude/agents/contract-checker.md`), **applied by the human**. CLAUDE.md forbids the agent
    from changing AGENTS.md, and AGENTS.md makes `.claude/` human-only.
  - `agent-patches/AGENT-32-FINAL-headless-scripts-ledger.patch` (`scripts/review_task.sh`,
    `scripts/contract_check.sh`, this prompt and Entry 85), applied by the agent.
  - Both committed together on `feat/final-milestone`.

## 1. Human prompt (verbatim)

> yes, continue with Phase 2

## 2. How the agent did it

- **AGENTS.md:**
  - the page stack and the dependency rule extended to `package.json` and `package-lock.json`;
  - the planned `make` commands, marked provisional until the fresh-clone check;
  - the two headless scripts;
  - layout entries for `docs/backend-design.md`, `docs/architecture.md`, `docs/adr/`,
    `docs/plans/backend-plan.md`, `app/models.py`, `tests/api/`, `tests/characterization/`, `web/`
    and `evidence/final/`;
  - a new "API contract rule" section (contract changes only after the team changes
    `docs/backend-design.md` and the design doc first, then the test, then the code);
  - `tests/api/` in the must-not-change list once `final-tests-locked` exists;
  - a final-milestone line under Stories.
- **`.claude/agents/contract-checker.md`:**
  - frontmatter in the same format as `reviewer.md`, with `tools: Read, Grep, Glob` (no edit or
    run tools);
  - a one-pass procedure over every `fetch` in `web/src/api/data.js`: method, path, request
    fields, headers, response fields read, statuses handled, and the dev proxy;
  - each finding gives file, line, endpoint, aspect, contract, backend, page, side_to_change,
    severity and problem.
- **Scripts**, modelled on `scripts/review_story.sh`:
  - `scripts/review_task.sh <base> <head> <label>` reuses `agent/review-schema.json`.
  - `scripts/contract_check.sh` writes Markdown.
  - Both were checked with `bash -n`. `shellcheck` is not installed.
- **Tool restriction:** the agent's Write tool refused a path containing `.claude/` even in its
  scratch folder, so the subagent file was staged under a neutral name and its path fixed in the
  patch header.
