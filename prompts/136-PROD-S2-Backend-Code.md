# Prompt 136 — S-2 Backend Code

## Objective

Implement S-2 (manager updates a request's status) in the API so that the S-2 tests written first
(Entry 125) pass, without changing any test:
- the design: `docs/design/S-2.md`;
- the contract: `docs/backend-design.md` INV-18 to INV-23, the five S-2 rows of §4, §5 and §6;
- the criteria: backlog AC-7 to AC-10 and AC-39 to AC-43.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-121` (`app/events.py`, `app/settings.py`, `app/models.py`, `app/db.py`,
    `app/access.py`, `app/seed.py`, `app/main.py`);
  - `AGENT-124` (this prompt and Entry 126).

## 1. Human prompt (verbatim)

> Yes, please start the next stage and continue until you are complete with all stages

## 2. How it was done

1. **Files.**
   - `app/events.py` (new): the S-12 hook `request_status_changed(conn, change)`, which does
     nothing until S-12 is built.
   - `app/settings.py`: `REOPEN_WINDOW_DAYS = 7` (S-2 D9; DD-5, Proposed, Kundan Singh).
   - `app/models.py`: `StatusIn`, `ManagerRequestOut`, `StatusChangeOut`.
   - `app/db.py`: the append-only `request_status_changes` table (CHECK `to_status <> from_status`),
     `requests.related_request_id`, and the queries for the list, the row lock (`SELECT … FOR
     UPDATE`), the change plus its history row, the latest resolve and the history.
   - `app/access.py`: `require_request_viewer`, `require_submitter`.
   - `app/seed.py`: `set_request_status` locks the row and writes history only on a real change
     (D11).
   - `app/main.py`: five routes, each through the ordered dependencies (401, 404, 422, 409); the
     409 checks run under the row lock in the order §5 gives.
2. **No test changed.** The S-2 tests and the OpenAPI export test were applied in Entry 125 and
   are unchanged.

## 3. Checks

- `python -m pytest tests/test_s2_status.py tests/test_export_openapi.py`: 181 passed.
- Full suite: see Entry 126.
