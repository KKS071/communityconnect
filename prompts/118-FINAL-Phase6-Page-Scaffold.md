# Prompt 118 — Phase 6 Step 1: Page Scaffold (ADR 0005; handout 5)

## Objective

Create the React + Vite page scaffold with the approved, pinned dependencies:
- `package.json`, `package-lock.json`, `.nvmrc`;
- `vite.config.js` with base `/app/`, a dev proxy and Vitest;
- a placeholder page and one test;
- the `.gitignore` lines.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Human: Gustavo Abreu. He ran `npm install` and `npm ci`, and authorized one install.
- Outputs:
  - `AGENT-76-v2`, `AGENT-80`, `AGENT-84`, `AGENT-85`;
  - `AGENT-86` (this prompt and Entry 108).

## 1. Human prompts (verbatim)

> continue with Phase 6

> approved, Node 22 is now active

> npm install done, commit the scaffold

> please make sure there is git ignore

> npm ci done, commit the scaffold

> binding installed, commit the scaffold

> authorized, install the binding

## 2. How the agent did it

1. **Proposed the scaffold.** Versions came from `npm view`. The human approved them.
2. **Scaffold patch.** The first version touched `.gitignore`, which conflicted with the human's
   local edit, so the `.gitignore` lines were separated out.
   - While task 11's `make test` was running, the scaffold was briefly applied by mistake. It
     was un-applied before `make test` reached its page step.
3. **Refused to commit until the page tests ran here.** When the human reported that the tests
   passed, the agent checked this repository and found that the native Rolldown binding was
   missing. It diagnosed from the lockfile and npm settings, and asked for authorization before
   installing anything.
4. **Narrowed the Node range.** The install's engine warnings showed that `>=22.12` was too wide
   for jsdom 31, so `engines.node` was narrowed in both `package.json` and the lockfile.
