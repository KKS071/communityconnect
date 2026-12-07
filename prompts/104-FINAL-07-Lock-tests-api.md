# Prompt 104 — FINAL-07: Lock of `tests/api/` (Deliverable 4b)

## Objective

Lock the reviewed, red-run API tests:
1. add a deny rule for `tests/api/`, like the one for `tests/acceptance/`;
2. commit;
3. tag `final-tests-locked` and push the tag.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent. No subagent.
- Human: Gustavo Abreu.
  - He added the deny rule by hand and staged only that line.
  - He creates and pushes the tag.
- Output: `agent-patches/AGENT-47-FINAL-ledger-and-prompt-lock.patch` (this prompt and
  Entry 94), applied and committed with the staged settings line.

## 1. Human prompt and answers (verbatim)

> they have gotten back to me and agree with the approach offline

Answers to the agent's follow-up questions:
- **Kundan:** "All accepted, Qs deferred". Both review changes were accepted unchanged, G-3 is
  yes, and the six questions are deferred.
- **Sandeep:** "As recommended; I record it". This is recorded in Entry 93.
- **Lock owner:** "Me (Gustavo)".

## 2. How the agent did it

- **Order:** recorded CD-001 first (Entry 93, its own commit), so the tests lock on an accepted
  contract.
- **Draft:** drafted this entry with every value filled in, so it has no placeholders.
- **Commit:** committed only after confirming that the staged `.claude/settings.json` change is
  the single deny-rule line.
