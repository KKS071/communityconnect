# Prompt 133 — Personas and User Journeys (production v1)

## Objective

Make the user journeys of the production-readiness review human and concrete: named personas,
moment-by-moment journeys, and each step mapped to the stories and their build status.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent. No subagent.
- Human: Gustavo Abreu.
- Output: `docs/proposals/production-v1/user-journeys.md`, plus `AGENT-117` (with this prompt and
  Entry 123).

## 1. Human prompt (verbatim)

> Let's humanize the User Journeys that we want to use with a persona

## 2. How the agent did it

1. **Read the evidence.** The interview participation table (INT-01 to INT-04 roles) and the
   evidence log (E-1 to E-21).
2. **Six fictional composite personas.** Each maps to a demo user:
   - Maria, owner resident, R1;
   - Jordan, tenant, planned T1;
   - Dana, portfolio manager, M1;
   - Sam, on-site manager, M2;
   - Priya, board treasurer, B1;
   - Lee, accounting coordinator, with no app role.

   Their names and details are invented, and the doc says so. Every pain point cites its evidence
   ID. Quotations are used only where the interview table records them (INT-02:P12, INT-03:P11).
   Lines written by the agent are labelled as fictional.
3. **Eight journeys.** Each step is mapped to its story and AC and marked built, accepted,
   proposed or planned.
4. **Build order.** A section derived from the journeys, and the open questions the personas raise
   (A-1, A-2, A-3, no tenant interviews).
