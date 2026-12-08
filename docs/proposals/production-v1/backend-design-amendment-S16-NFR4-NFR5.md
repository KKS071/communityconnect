# Amendment to docs/backend-design.md for S-16, NFR-4 and NFR-5

**Status:** DRAFT prepared by Claude Code for team review. Rows to add to or change in
`docs/backend-design.md` once the team merges `S-16.md`, `NFR-4-scheduled-runs.md`,
`NFR-5-audit-log.md` and ADR 0007 (API contract rule: design docs first, then this file, then
tests, then code). New invariants start at INV-40, as instructed; INV-18 to INV-39 are left for
other amendments. "Enforced at" names a **planned** place, since nothing is built.

## §1 Data model — add

| Table | Field | Type | Required | Unique / key | Constraint and meaning |
|---|---|---|---|---|---|
| communities | after_hours_phone | TEXT | no | | `^\+?[0-9 ()-]{7,20}$`. Null until `seed.set_after_hours_phone` (S-16 D4) |
| audit_events | id | BIGINT | yes | PK | Order of writing (NFR-5) |
| | occurred_at | TEXT | yes | | UTC |
| | actor_user_id | BIGINT | no | | FK users. Null only for `system.*` actions |
| | action | TEXT | yes | | One of AUDIT_ACTIONS (CHECK) |
| | subject_type | TEXT | yes | | `payment`, `request`, `membership` or `document` (CHECK) |
| | subject_id | BIGINT | yes | | Id of the subject row |
| | community_id | BIGINT | yes | INDEX (community_id, id) | FK communities |
| | details | JSONB | yes | | Default `{}`; only the keys NFR-5 §5 lists for the action. Rows are never updated or deleted (trigger `audit_events_append_only`) |

## §2 Invariants — add

Change the sentence above the table to: "None of these rules is enforced only in the page, except
INV-41 (S-16 D3), which is a page safety rule tested in Vitest."

| ID | Rule | Source | Enforced at |
|---|---|---|---|
| INV-40 | S-16 adds no field, check or message to `POST /communities/{c}/requests`; a valid request is never refused because of the emergency prompt | S-16 R1, R2, D3 | No change to the POST route; existing S-1 API tests unchanged. Planned |
| INV-41 | While an emergency type is chosen or "This is an emergency" is ticked, the page sends no request | S-16 R4, AC-36 | `RequestsPanel.jsx` (disabled Submit and a guard in the submit handler). Page only. Planned |
| INV-42 | EMERGENCY_TYPES and REQUEST_CATEGORIES share no value (case-insensitive), so no request is stored with an emergency type | S-16 R3 | `settings.check_startup()`; existing `422 "Unknown category"`. Planned |
| INV-43 | `emergency-info` is returned only to a member of the community; others get INV-2's 404 | S-16 R5, D5 | `access.require_member`. Planned |
| INV-44 | A run for community C reads, creates, charges and replays only Payments of units in C | NFR-4 R1, D2; ADR 0007 | `community_id` filter in `run_due_payments`, `db.due_schedules`, `db.pending_payments`. Planned |
| INV-45 | At most one run per community at a time, and the all-communities demo run never overlaps a community run | NFR-4 R2, R3, D3 (extends INV-15) | `db.community_run_lock` (shared global key + per-community two-int key); D36 keeps its exclusive global key. Planned |
| INV-46 | With ENVIRONMENT=production the API and the run command refuse to start if DEMO_MODE is on (so `POST /payment-runs` and a client-chosen `today` never exist in production), or if PROCESSOR is `fake` | NFR-4 R4, D6 | `settings.check_startup()` in `app.main.__getattr__` and `app.run_payments.main`. Planned |
| INV-47 | The scheduled run uses the server's UTC date; no option chooses it | NFR-4 D1; S-6 D19 | `app.run_payments` (no `--today`). Planned |
| INV-48 | Every committed manual payment has exactly one `payment.manual_recorded` audit event, in the same transaction; if the event fails, the payment is not stored | NFR-5 R1, D1 | `db.insert_audit_event` on the connection of `db.create_manual_payment`. Planned |
| INV-49 | No `audit_events` row is updated, deleted or truncated | NFR-5 R2, D3 | Trigger `audit_events_append_only`; in production, app role with INSERT and SELECT only. Planned |
| INV-50 | The audit export is given only to a manager or board member of the community and contains only that community's events | NFR-5 R3, D4 | `access.require_audit_reader` (new); `WHERE community_id = %s`. Planned |
| INV-51 | Audit `details` hold only the keys listed per action; never a token, description, document contents or name | NFR-5 R4 | `db.insert_audit_event` key allowlist. Planned |

## §4 API contract — add and change

Add:

| Method and path | Request body | Success | Errors (status, message, when) | ACs |
|---|---|---|---|---|
| `GET /communities/{community_id}/emergency-info` | — | `200 EmergencyInfoOut` | 401 "Unknown user". 404 "Not found": bad id, or caller holds no membership there | AC-36 |
| `GET /communities/{community_id}/audit-events?from=YYYY-MM-DD&to=YYYY-MM-DD` | — | `200 text/csv`, ordered by id | 401. 404 "Not found": bad id, or caller not a manager or board member there. 422 "Invalid date range": missing, malformed, reversed, or over AUDIT_EXPORT_MAX_DAYS | NFR-5 |

Change:

| Row | From | To |
|---|---|---|
| `POST /payment-runs` | "(only when DEMO_MODE is on)" | "(only when DEMO_MODE is on; refused at start-up when ENVIRONMENT is `production`, INV-46). Local demo only; real runs use `python -m app.run_payments` (ADR 0007)" |
| `POST /communities/{c}/units/{u}/manual-payments` | Success "`201 PaymentOut`" | "`201 PaymentOut`; writes one `payment.manual_recorded` audit event in the same transaction (INV-48)" |

Response models — add: `EmergencyInfoOut` = `{emergency_types: list[str], after_hours_phone: str | null}`.

Page calls — change "uses only the eight routes above" to "uses the routes above except
`/audit-events` (export is a download link)", and add `getEmergencyInfo` to `web/src/api/data.js`.

Add a sub-section **Commands** after the table:

| Command | Purpose | Exit codes |
|---|---|---|
| `python -m app.run_payments [--community ID]` | Daily scheduled run, one community at a time, today's UTC date (S-6 D19, D33; NFR-4) | 0 all ran; 1 a community's run stopped (D31); 2 config refused; 3 a community's lock was held |

## §6 Runtime settings — add and change

| Setting | Environment variable | Default | Purpose |
|---|---|---|---|
| ENVIRONMENT | `COMMUNITYCONNECT_ENVIRONMENT` | `development` | `development` or `production`; any other value refuses start-up. Production refuses DEMO_MODE and PROCESSOR `fake` (INV-46) |
| DEMO_MODE (change) | `COMMUNITYCONNECT_DEMO_MODE` | off | Turns on `POST /payment-runs` and `today`; refused when ENVIRONMENT is `production` |
| STRIPE_TEST_KEY (change) | `STRIPE_TEST_KEY` | placeholder | Read by `python -m app.run_payments`; missing with `stripe_test` exits 2 (S-6 D33) |

Add to the named-settings sentence: "EMERGENCY_TYPES (S-16 D2), AUDIT_ACTIONS and
AUDIT_EXPORT_MAX_DAYS (NFR-5 D5) stay named settings in `app/settings.py`." Per-community values
(`after_hours_phone`, like `dues_amount_cents`) are columns, not settings.
