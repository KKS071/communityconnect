# NFR-5 Append-only audit log: design doc

**Status:** DRAFT prepared by Claude Code for team review. Not in force until the team merges it.
Amends S-6 D37 ("nothing records who entered the payment") and closes ADR 0006's consequence
"Manual payments still have no audit trail (P-05)".

## 1. Problem

A manager posted a payment to unit 14 instead of 41 (E-8), and nothing today records who entered a
manual payment (S-6 D37, ADR 0006). Board documents leaked (E-5, E-20) and a former board member
kept access for six months (E-6); nobody could say who opened what. Review NFR-5 (P0): "Append-only
log of manual payments, voids, status changes, role changes and document access. Each entry names
the user and time; board and accounting can export it; entries cannot be edited."

## 2. Scope

- Table `audit_events`, written **in the same transaction** as the action it records.
- Built now: the event for a manual payment (S-6 D37). The other actions get their event when
  their story is built, using the same helper; each story's design doc names its action.
- No `UPDATE`, `DELETE` or `TRUNCATE` on the table, enforced in the database.
- A CSV export for a community's managers and board members.

## 3. Non-goals

- Not a request log or a security log of every API call (NFR-9 covers logs).
- No audit of reads other than document access, and no audit of the payments list.
- No retention or archival policy (OQ-2). No accounting role yet (OQ-1).

## 4. Interface

| Endpoint | Request | Success | Errors |
|---|---|---|---|
| `GET /communities/{community_id}/audit-events?from=YYYY-MM-DD&to=YYYY-MM-DD` | query `from`, `to`, both required, inclusive, UTC dates | `200 text/csv`, header row then one row per event, ordered by id | `401 "Unknown user"`; `404 "Not found"` (bad id; caller not a `manager` or `board_member` of the community); `422 "Invalid date range"` (missing, malformed, `from` after `to`, or longer than AUDIT_EXPORT_MAX_DAYS) |

CSV columns: `id, occurred_at, actor_user_id, action, subject_type, subject_id, community_id,
details` (`details` is the JSON text). Errors keep the JSON shape of `docs/backend-design.md` §3.
Check order as §5 there: caller, path id, role, query values.

**Python helper (`app/db.py`):** `insert_audit_event(conn, *, actor_user_id, action, subject_type,
subject_id, community_id, details)` takes the **caller's open connection**, so the event commits or
rolls back with the action. There is no helper that opens its own connection for audit writes.

## 5. Data

| Field | Type | Required | Rule |
|---|---|---|---|
| id | BIGINT identity | yes | PK; order of writing |
| occurred_at | TEXT | yes | UTC `YYYY-MM-DDTHH:MM:SSZ` from `clock.now()` (S-1 D5) |
| actor_user_id | BIGINT | no | FK users. Null only when `action` starts with `system.` (a scheduled job) |
| action | TEXT | yes | One of AUDIT_ACTIONS (below); CHECK in the DB |
| subject_type | TEXT | yes | `payment`, `request`, `membership` or `document` |
| subject_id | BIGINT | yes | Id of the subject row |
| community_id | BIGINT | yes | FK communities; the community the action is in |
| details | JSONB | yes | Default `{}`; only the keys listed for the action |

Index on `(community_id, id)`. Created by `init_db()` in `DATABASE_SCHEMA`.

| action | When | details keys | Story |
|---|---|---|---|
| `payment.manual_recorded` | D37 manual payment inserted | `unit_id`, `billing_month`, `amount_cents` | S-6 (now) |
| `payment.voided` | a payment is voided | `unit_id`, `billing_month`, `reason` | future (no void story yet) |
| `request.status_changed` | S-2 status change | `from`, `to` | S-2 |
| `membership.role_granted` / `membership.role_removed` | role added or removed | `user_id`, `role`, `unit_id` | DD-3, NFR-2 |
| `document.accessed` | a document link is issued | `document_id`, `folder` | S-10, S-4 |
| `audit.exported` | the export above | `from`, `to`, `rows` | this doc |

**Append-only enforcement (both, D3):**
- Trigger `audit_events_append_only` `BEFORE UPDATE OR DELETE ... FOR EACH ROW` and
  `BEFORE TRUNCATE ... FOR EACH STATEMENT`, raising `'audit_events is append-only'`.
- In production, the app connects as a role with only `INSERT, SELECT` on `audit_events` (and
  `USAGE` on its sequence); the table owner is a separate migration role.

## 6. Rules

- **R1 (invariant):** Every committed manual payment has exactly one `payment.manual_recorded`
  event with its id as `subject_id`, written in the same transaction; if the event insert fails,
  the payment is not stored. The same holds for each later action when its story adds it.
- **R2 (invariant):** No `audit_events` row is ever changed or removed.
- **R3 (invariant):** The export is given only to a `manager` or `board_member` of the community
  and contains only that community's events; everyone else gets `404 "Not found"`.
- **R4 (invariant):** `details` never holds a payment token, a request description, a document's
  contents or a person's name; only the keys listed above.
- **R5 (precondition):** A document is served only after its `document.accessed` event is
  committed (fail closed).

## 7. Edge cases

- A manual payment refused with 409 (`AlreadyPaid`, `PaymentPending`, `DuesNotConfigured`): no event.
- Two managers record for the same unit and month at once: the unit-row lock (S-6 F-01) lets one
  commit; one payment, one event.
- An export range with no events: header row only.
- A test or a superuser disabling triggers: possible for the table owner; production relies on the
  separate roles (D3).

## 8. Decisions

- **D1 — Same transaction as the action.** **Proposed (agent), owner: Team.** Needs the actor:
  `record_manual_payment(unit_id, billing_month, actor_user_id)` and
  `db.create_manual_payment(..., actor_user_id)` gain a parameter — a change to mutation-tested
  code, so the mutation run is repeated (NFR-13).
- **D2 — Actions limited to the review's list** plus `audit.exported`. **Required (review NFR-5)** for the
  list; `audit.exported` is **Proposed (agent), owner: Team.**
- **D3 — Trigger and privileges, both.** The trigger is testable in every test schema (tests run as
  the owner); the privilege split protects production against owner-level misuse of the app role.
  **Proposed (agent), owner: Team.** Needs a second DB role in deployment (NFR-7).
- **D4 — Export readers: managers and board members.** The review says "board and accounting"; the
  schema has no accounting role. **Proposed (review NFR-5 / agent), owner: Team.** Conflict to
  decide: board members get 404 on the payments list (S-6 OQ4, settled), yet
  `payment.manual_recorded` events show units, months and amounts. See OQ-3.
- **D5 — CSV only, by date range, AUDIT_EXPORT_MAX_DAYS = 366.** **Proposed (agent), owner: Team.**
- **D6 — Timestamps as TEXT UTC**, like every other table (S-1 D5). **Proposed (agent), owner: Team.**

**Open questions**
- **OQ-1:** Add an `accounting` role (NFR-2), or let a manager export for accounting?
- **OQ-2:** Retention: keep forever, or archive after N years?
- **OQ-3:** Does the audit export override S-6 OQ4 for board members, or are payment events hidden
  from board members (or shown without amounts)? This draft shows them; the team must confirm.
- **OQ-4:** Voids: no story defines a void yet; `payment.voided` is reserved, not built.

## 9. Tests

| ID | Test | Where | Rule |
|---|---|---|---|
| A-1 | `test_manual_payment_writes_one_audit_event` (actor, action, subject, community, details keys) | `tests/test_audit_log.py` | R1 |
| A-2 | `test_audit_insert_failure_rolls_back_manual_payment` (force the insert to fail; no payment row) | same | R1 |
| A-3 | `test_refused_manual_payment_writes_no_event` (each 409 case) | same | §7 |
| A-4 | `test_audit_update_is_refused`, `test_audit_delete_is_refused`, `test_audit_truncate_is_refused` | same | R2 |
| A-5 | `test_export_managers_and_board_only` (resident, admin, non-member, other community's manager get identical 404) | `tests/api/` | R3 |
| A-6 | `test_export_contains_only_this_community` | `tests/api/` | R3 |
| A-7 | `test_export_date_range_errors` (missing, malformed, reversed, too long) | `tests/api/` | D5 |
| A-8 | `test_details_never_contain_token` (property test over manual payments) | `tests/test_audit_log.py` | R4 |
| A-9 | `test_export_is_itself_audited` | same | D2 |
| A-10 | Existing AC-21 and D37 tests pass unchanged | existing | D1 |
| A-11 | Mutation run on `record_manual_payment` and `create_manual_payment` | mutmut | D1 |
