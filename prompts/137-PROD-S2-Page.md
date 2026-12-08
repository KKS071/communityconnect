# Prompt 137 — S-2 Page: Manager Request List, Reopen and Status History

## Objective

Connect S-2 to the page, through `web/src/api/data.js` only (AGENTS.md):
- managers see each community's requests and move them forward;
- the submitter reopens a Resolved request and sees its status history;
- page tests come from the accepted criteria (AC-7 to AC-10, AC-39 to AC-43), not from the code.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the main agent wrote the page code (`AGENT-122`);
  - the `test-writer` subagent wrote the page tests and the fake API routes (`AGENT-123`).
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-122` (`web/src/api/data.js`, `web/src/panels/ManagerRequestsPanel.jsx` (new),
    `web/src/App.jsx`, `web/src/panels/RequestsPanel.jsx`);
  - `AGENT-123` (`web/src/test/fakeApi.js`, `web/src/panels/s2.test.jsx` (new),
    `web/src/api/data.test.js`);
  - `AGENT-125` (this prompt and Entry 127).

## 1. Human prompt (verbatim)

> Yes, please start the next stage and continue until you are complete with all stages

## 2. How it was done

1. **Data module.** `data.js` gains `listManagerRequests`, `changeStatus`, `reopenRequest`,
   `followUpRequest` and `listStatusChanges`, each resolving to `{ok, status, data | detail}` like
   the existing functions.
2. **Manager view.** "Community requests" is shown first in each community a user manages, with
   "Start work" on Open rows and "Mark resolved" on In progress rows. The community name is on the
   panel title (S-3 groundwork).
3. **Resident view.** A "Reopen" button on Resolved rows; a "Status history" list after "Look up".
4. **Tests.** 16 new page tests in `s2.test.jsx` and 6 in `data.test.js`; the fake API gains the
   five S-2 routes with the contract's messages.

## 3. Open points (from test-writer)

1. The page has no follow-up button yet; AC-42 is tested through `data.followUpRequest` only.
2. The fake API records a reopen with the role `resident`, as the contract's `changed_by_role`
   allows.

## 4. Checks

- `npm test -- --coverage` in `web/`: 81 passed, 99.33% of lines.
- `npm run build`: passed.
