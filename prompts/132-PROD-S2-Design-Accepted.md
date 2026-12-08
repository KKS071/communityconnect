# Prompt 132 — S-2 Design Accepted: Design Doc, Contract Rows and Criteria

## Objective

Move the accepted S-2 design into place before any S-2 test or code (AGENTS.md "API contract
rule": the design doc and `docs/backend-design.md` first, then tests, then code):
- `docs/design/S-2.md`;
- the S-2 rows of `docs/backend-design.md`;
- AC-39 to AC-43 in the backlog and traceability.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-116` (S-2 design doc, backend-design, backlog, traceability, this prompt and
    Entry 122).

## 1. Human prompt and answers (verbatim)

> let's continue

Answers to the agent's questions:
- "Accept as proposed (Recommended)".
- "S-2 history table now (Recommended)".
- "No (Recommended)".

## 2. How the agent did it

1. **The design doc.** `docs/design/S-2.md` is copied from the proposal.
   - Its status is ACCEPTED (Gustavo Abreu, 2026-12-08).
   - D9 (REOPEN_WINDOW_DAYS = 7) is still marked for Kundan Singh to confirm (DD-5).
   - OQ1 is answered: no backward moves by a manager.
   - OQ5 is answered: S-2's own history table now; NFR-5 may also log later.
2. **The contract.** Only the S-2 rows of the proposal's backend-design amendment are added:
   - §1: `related_request_id` and `request_status_changes`;
   - §2: INV-18 to INV-23;
   - §4: five routes;
   - the `ManagerRequestOut`, `StatusChangeOut` and `StatusIn` models;
   - §5: notes on the S-2 routes;
   - REOPEN_WINDOW_DAYS among the named settings.

   S-3's parts (`GET /me/communities`, `MembershipOut`, INV-24, AC-44, AC-45) are left out until
   S-3 is accepted.
3. **The backlog.** AC-39 to AC-43 are added after AC-10 as production v1 additions, with five
   traceability rows marked "Not yet written".
