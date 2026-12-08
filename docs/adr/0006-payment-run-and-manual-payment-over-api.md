# ADR 0006: Expose the payment run (demo only) and manual payments over the API

**Status:** accepted (final milestone; S-6 D36, D37, D38 and the D32 amendment from FA-2). Four
details are still open for the team (see Decision).

## Context

AC-19 to AC-22 depend on the daily payment run and on manual payments. In Milestone 2 both were
Python functions only (`run_due_payments`, `record_manual_payment`). So these criteria could be
neither tested over HTTP (handout 4b) nor shown in the page (handout 5d).

The running server's default processor is a placeholder that never charges. A demo needs a
chosen date and a fake processor. S-6 D32 supports only one run at a time and nothing enforced
it.

## Options

| Option | DI | PI | R | Notes |
|---|---|---|---|---|
| Keep them as functions, plus a CLI for the demo | + no new attack surface | + | 0 | AC-19 to AC-22 have no API test and no page flow |
| **`POST /payment-runs` only in DEMO_MODE (any manager, optional `today`, advisory lock giving 409), plus a manager-only `POST /communities/{c}/units/{u}/manual-payments`** | + the lock enforces one run; the manual endpoint reuses the locked, re-checked function | 0 the run spans every community, a demo-only residual risk | + processor and date chosen by settings | Every AC is reachable over HTTP and in the page |
| A run scoped to one community | + | + no cross-community trigger | 0 | Needs changes to `run_due_payments`, `due_schedules` and `pending_payments`, which are already mutation-tested |

## Decision

- Add `POST /payment-runs`, which exists only when `DEMO_MODE` is on. It is for managers, accepts
  an optional `today`, and holds a PostgreSQL advisory try-lock that returns 409 when a run is
  already going.
- Add `POST /communities/{community_id}/units/{unit_id}/manual-payments` for managers of that
  community.
- Choose the processor at server start from `COMMUNITYCONNECT_PROCESSOR`, never inside
  `create_app()`.
- Add `DuesNotConfigured(ValueError)`.

**Still open for the team** (the recommended option is written into S-6 D36 and D37):
- any manager may start a run;
- `today` is accepted only in demo mode;
- 409 when no dues are set;
- the exact error messages.

**Decided by:** Sandeep Garg (architecture lead), as stated by Gustavo Abreu on 2026-12-07. The
gate choice G-2 ("Add API endpoints") was entered by Gustavo Abreu in the Claude Code session that
day.

## Consequences

- **Easier:**
  - All five S-6 criteria get API tests and visible page outcomes.
  - The single-run rule is enforced for API runs (INV-15).
  - Manual payments get an authorization rule (INV-17).
- **Harder, and the later cost:**
  - In demo mode a manager of one community can start a run that charges every community. This
    is acceptable for a single-tenant demo, but must be replaced by a scheduled job or a
    community-scoped run before real use.
  - Direct calls to `run_due_payments` (tests, a future CLI) do not take the lock unless they are
    changed to.
  - Allowing a client-chosen `today` is dangerous outside demo mode, so `DEMO_MODE` must never be
    on in production.
  - Manual payments still have no audit trail (P-05).
