# Prompt 130 — Production Review Quick Fixes: Request Date (AC-1) and Community Names (S-3, E-3)

## Objective

Make the two fixes that the review found in the running app. The review is "CommunityConnect —
Production Readiness & Enhancement Requirements", a Claude Doc by Gustavo Abreu, 2026-12-08:
https://claude.ai/artifact/91vBa9x8LSrKGxZ4HbqD5A, section "Built today vs the original plan".

1. **S-1:** "List rows end in a dangling '—' instead of the date AC-1 asks for." AC-1
   (`docs/requirements/backlog.md` line 15) requires the request list to show the request "with
   status Open and today's date".
2. **S-3:** "M1 sees two identical panels with no community name (E-3 risk)." The review's S-3 row
   adds: "Community name on every panel and every row the manager sees."

## Execution

- Date: 2026-12-08.
- Branch: `feat/production-v1`, new from `main`, chosen by the human.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the main agent made the changes;
  - the `test-writer` subagent updated the AC-1 page test.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-112` (fixes);
  - `AGENT-113` (test);
  - `AGENT-114` (this prompt and Entry 120).

## 1. Human prompts and answers (verbatim)

> Let's implement these changes following our review https://claude.ai/artifact/91vBa9x8LSrKGxZ4HbqD5A#8e01a96e-3ca9

Answers to the agent's questions:
- Start: "Quick fixes, then P0 design (Recommended)".
- Branch: "New branch feat/production-v1 (Recommended)".

## 2. How the agent did it

1. **Read the review.** The review is a Claude Doc, read through the Docs connector.
2. **Split the work.**
   - The two quick fixes need no contract change.
   - The P0 stories and requirements need design-doc and contract changes by the team first
     (AGENTS.md "API contract rule"). Those come next, as patches.
3. **Fix 1.** Each request row ends with `<time dateTime={created_at}>YYYY-MM-DD</time>`.
4. **Fix 2.** Each membership section has a visible `h2` title: the community name and the role,
   plus the unit for residents.
5. **Tests.**
   - One page test compared the row text exactly. `test-writer` updated its expected value to
     what AC-1 requires: the old text, then today's UTC date. It also checks the `<time>`
     element's `dateTime`.
   - No other test changed.
