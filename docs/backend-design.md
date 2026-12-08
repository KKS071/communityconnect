# CommunityConnect backend design (final milestone)

**Status:** draft prepared by Claude Code (AGENT-29) for team review. It takes effect when the team
merges it, and it must be merged before any build commit (handout 2, SEQ-1). The architecture lead
(Sandeep Garg) owns it.

**Sources:**
- `docs/design/S-1.md` and `docs/design/S-6.md`, including the final milestone amendments FA-1 to
  FA-4 (commit `4faeefc`).
- The schema contract below; production v1 T1 moves its DDL from `app/db.py` to
  `db/changelog/` (ADR 0010; implementation follows this documentation commit).

**Rule for changes:** this file is the API contract. The agent changes the contract only after the
team has changed this file (and the story design doc) first, then the test, then the code, each in
its own commit (handout 4e).

"Enforced at" names where each rule is enforced **today** (file:line at `4faeefc`) or the Phase 5
**build task** that will add it. `docs/plans/backend-plan.md` numbers those tasks.

## 1. Data model

PostgreSQL 16 (S-1 D12), schema `DATABASE_SCHEMA`.

**Production v1 T1 schema source (ADR 0010; implementation pending):**
`db/changelog/db.changelog-master.yaml` includes ordered Liquibase formatted-SQL files under
`db/changelog/sql/`. These files are the single source of schema DDL. The first baseline,
`001-baseline.sql`, preserves the existing tables, columns, constraints and indexes, including
all additive `ALTER TABLE … ADD COLUMN` statements currently in `init_db()`. Changesets have
stable author/id pairs and explicit rollback SQL. Later schema changes add changesets rather
than rewrite applied ones. `002-sample-data-views.sql` is reserved for T2's read-only views;
this documentation step does not define their columns or implement them.

Liquibase applies the changelog to development, demo and production databases before the app
serves requests. Its tracking and locking tables are migration metadata, separate from the
application tables listed below. `app/db.py::init_db()` remains compatible with S-1 D18 and
locked `tests/conftest.py`: create the selected schema if missing, then execute forward SQL
from the same changeset blocks in changelog order in that schema, without inline duplicate
DDL. The test runner does not execute rollback directives or emulate Liquibase's tracking,
checksums or locking. Repeated initialization must preserve existing data. The current
baseline's repeatable DDL supports existing databases as well as empty schemas; future
changesets must account for this compatibility path explicitly. No locked fixture changes.

Until the T1 implementation commit, the inline DDL in `app/db.py` remains the implementation;
the paragraphs above specify the approved target, not a completed migration.
All ids are `BIGINT GENERATED ALWAYS AS IDENTITY`, and every `created_at` is TEXT in UTC
`YYYY-MM-DDTHH:MM:SSZ` (S-1 D5).

| Table | Field | Type | Required | Unique / key | Constraint and meaning |
|---|---|---|---|---|---|
| communities | id | BIGINT | yes | PK | |
| | name | TEXT | yes | UNIQUE | 1–100 characters |
| | dues_amount_cents | BIGINT | no | | > 0. Null until `seed.set_dues` (S-6 D14, D30) |
| units | id | BIGINT | yes | PK | |
| | community_id | BIGINT | yes | UNIQUE with label | FK communities |
| | label | TEXT | yes | UNIQUE (community_id, label) | 1–20 characters |
| users | id | BIGINT | yes | PK | No other columns; identity comes from `X-User-Id` (S-1 D1) |
| memberships | user_id | BIGINT | yes | PK (user_id, community_id) | FK users |
| | community_id | BIGINT | yes | PK | FK communities |
| | role | TEXT | yes | | `resident`, `board_member`, `manager` or `admin` |
| | unit_id | BIGINT | no | | FK units. Required for `resident` and in the same community (checked in `app/seed.py`, S-1 D17) |
| requests | id | BIGINT | yes | PK | |
| | community_id | BIGINT | yes | | FK communities |
| | unit_id | BIGINT | yes | | FK units. Taken from the caller's membership (S-1 D20) |
| | submitted_by | BIGINT | yes | | FK users |
| | category | TEXT | yes | | One of `settings.REQUEST_CATEGORIES` (checked in the API) |
| | description | TEXT | yes | | `char_length >= 1`. Stored trimmed, at most `MAX_DESCRIPTION_CHARS` (API) |
| | status | TEXT | yes | | `Open`, `In progress` or `Resolved` |
| | created_at | TEXT | yes | | UTC |
| | related_request_id | BIGINT | no | | FK requests; `<> id`. Set only by a follow-up (S-2 D10); same community and submitter (API) |
| request_status_changes | id | BIGINT | yes | PK | Increasing (S-2 §5) |
| | request_id | BIGINT | yes | INDEX (request_id, id) | FK requests |
| | from_status | TEXT | yes | | `Open`, `In progress` or `Resolved` |
| | to_status | TEXT | yes | | `Open`, `In progress` or `Resolved`; CHECK `to_status <> from_status` |
| | changed_by | BIGINT | no | | FK users. The caller; null only for `seed.set_request_status` (S-2 D11). Never returned (S-2 D7) |
| | changed_at | TEXT | yes | | UTC, from `app/clock.py::now()` (S-2 D6). Rows are only inserted (INV-20) |
| schedules | id | BIGINT | yes | PK | |
| | unit_id | BIGINT | yes | UNIQUE | FK units. One schedule per unit (S-6 D11) |
| | method | TEXT | yes | | `ach`, `debit` or `credit` |
| | day_of_month | INTEGER | yes | | 1–28 |
| | token | TEXT | yes | | `char_length(btrim(token)) > 0`. Never returned by the API |
| | active | BOOLEAN | yes | | Default `true` |
| | created_at | TEXT | yes | | UTC |
| payments | id | BIGINT | yes | PK | |
| | unit_id | BIGINT | yes | partial UNIQUE (unit_id, billing_month) WHERE status = 'Paid' | FK units |
| | billing_month | TEXT | yes | | `^[0-9]{4}-(0[1-9]\|1[0-2])$` |
| | amount_cents | BIGINT | yes | | > 0. Dues when created (S-6 D30) |
| | method | TEXT | yes | | `ach`, `debit`, `credit` or `manual` |
| | status | TEXT | yes | | `Pending`, `Paid` or `Failed` |
| | attempt | INTEGER | yes | | >= 1 |
| | idempotency_key | TEXT | yes | UNIQUE | `{unit}:{month}:{attempt}` or `{unit}:{month}:manual` |
| | processor_id | TEXT | no | | Null while `Pending` and for manual payments |
| | created_at | TEXT | yes | | UTC |
| | failed_on | TEXT | no | | `YYYY-MM-DD` when the attempt became `Failed` (S-6 D35) |

### T2 development/demo inspection views (implementation follows this contract)

`db/changelog/sql/002-sample-data-views.sql` adds three live, joined, non-updatable views in
`DATABASE_SCHEMA`, after the baseline. Their exact column types, row meanings and inspection
workflow are specified in `docs/sample-data.md`:

- `v_people_and_roles(user_id, community_id, community_name, role, unit_id, unit_label)`:
  one row per membership, preserving null units; users without memberships also remain.
- `v_requests_by_community(request_id, community_id, community_name, unit_id, unit_label,
  category, status, created_at, last_changed_at)`: one row per request, with latest history
  chosen by greatest history ID, falling back to creation time.
- `v_payments_by_month(payment_id, community_id, community_name, unit_id, unit_label,
  billing_month, method, status, amount_cents, attempt)`: one row per payment attempt;
  Paid-only grouped queries give monthly money recorded as paid.

No view exposes tokens, processor IDs or idempotency keys. All reject INSERT, UPDATE and
DELETE. These are direct database inspection views across the selected schema, not API
endpoints and not a substitute for API role checks. Adminer is an opt-in local tool; its
postgres login still has administrative base-table access. No base-table or API contract
fields change. The demo loader initially creates no payments.

## 2. Invariants

None of these rules is enforced only in the page. The page shows what the API returns (S-1 FA-1).

| ID | Rule | Source | Enforced at |
|---|---|---|---|
| INV-1 | A resident's request list and request detail contain only requests they submitted, in a community where they are a resident | S-1 R1, D2 | Query `submitted_by = %s` (`app/main.py:120`); detail check (`app/main.py:133-135`); `access.require_resident` (`app/access.py:19-23`) |
| INV-2 | A record the caller may not see returns exactly what a missing record returns: `404 {"detail": "Not found"}` | S-1 R2, D3, D21; S-6 D7, D8 | `access.NotFound` and its handler (`app/main.py:75-77`); `_parse_id` (`app/main.py:27-31`); the `_http_error` 404 mapping (`app/main.py:79-84`) |
| INV-3 | Only a caller with the `resident` role in the community creates or reads a request or a schedule | S-1 R3, D10; S-6 D7 | `access.require_resident` (`app/main.py:95, 118, 144, 178`). Becomes a dependency in task 3 |
| INV-4 | A request's category is exactly one of REQUEST_CATEGORIES, and its trimmed description has 1 to MAX_DESCRIPTION_CHARS characters | S-1 §5, D4, D9 | API checks (`app/main.py:100-106`), which move to `RequestIn` in task 2; DB CHECK `char_length(description) >= 1` |
| INV-5 | A new request is `Open`, and a rejected POST adds no request | S-1 R4, R5 | INSERT literal `'Open'` (`app/main.py:109`); all checks run before the INSERT; DB CHECK on status |
| INV-6 | A unit has at most one schedule | S-6 §5, D11 | `schedules.unit_id UNIQUE` (`app/db.py:46`); the 409 check (`app/main.py:160-165`) |
| INV-7 | A schedule's method is `ach`, `debit` or `credit`, its day is 1 to 28, and its token is not blank | S-6 D1, D21 | API checks (`app/main.py:150-158`), which move to `ScheduleIn` in task 2; DB CHECKs (`app/db.py:47-49`) |
| INV-8 | The payment token never appears in an API response | S-6 §5 | `_schedule_out` (`app/main.py:60-68`), which becomes the `ScheduleOut` response model in task 2 |
| INV-9 | A unit has at most one `Paid` payment per billing month | S-6 R1 | Partial unique index `payments_one_paid_per_unit_month` (`app/db.py:65-66`); unit-row lock and re-check in `db.claim_pending_payment` (`app/db.py:144-186`) and `db.create_manual_payment` (`app/db.py:256-`) |
| INV-10 | No two payments share an idempotency key, and each processor call uses its own payment's key | S-6 R2, D4 | `idempotency_key UNIQUE` (`app/db.py:61`); `payments._charge_pending` (`app/payments.py:32-54`) |
| INV-11 | A run creates no payment for a unit and month that is already `Paid` | S-6 R3, D25 | `has_paid_payment` check (`app/payments.py:93`) and the re-check under lock in `claim_pending_payment` |
| INV-12 | A manual payment is refused while the month has a `Pending` payment, or is already `Paid` | S-6 D27, OQ5 | `db.create_manual_payment` under the unit lock; `PaymentPending` / `AlreadyPaid` (`app/payments.py:135-137`); 409 mapping in task 7 |
| INV-13 | A completed (`Paid` or `Failed`) payment is never overwritten | S-6 D35 (AGENT-03 F-11) | `finish_payment ... WHERE status = 'Pending'` (`app/db.py:219`); the run stops on a conflicting result (`app/payments.py:52`) |
| INV-14 | amount_cents > 0, and billing_month is `YYYY-MM` with month 01 to 12 | S-6 §5, D9 | DB CHECKs (`app/db.py:56-57`); `record_manual_payment` (`app/payments.py:130`); `ManualPaymentIn` in task 2 |
| INV-15 | At most one payment run started through the API runs at a time | S-6 D32 (FA-2) | PostgreSQL advisory try-lock in `db.payment_run_lock()`, added in task 6. Planned |
| INV-16 | Payments are listed only to the unit's own resident, or to a manager of that community (all its units); everyone else gets 404 | S-6 D8, D23, OQ4 | `access.require_payment_viewer` (`app/access.py:27-43`); unit filter (`app/main.py:201-203`) |
| INV-17 | Only a manager of the community records a manual payment, and only for a unit of that community | S-6 D37 (FA-2) | `access.require_manager` and `require_unit_in_community`, added in task 5. Planned |
| INV-18 | Only a manager of the request's community lists that community's manager requests or changes a request's status; everyone else, the submitter included, gets 404 | S-2 R1, AC-10, AC-43 | `access.require_manager` on the request's community, in an ordered dependency. Planned (S-2) |
| INV-19 | Status moves only `Open` → `In progress` → `Resolved` (manager) and `Resolved` → `Open` (submitter, within the window); any other move gets 409 and changes nothing. Changes to one request are serialized | S-2 R2, D3, D4, AC-8 | Transition check after `SELECT … FOR UPDATE` on the request row, READ COMMITTED. Planned (S-2) |
| INV-20 | Each accepted change writes exactly one `request_status_changes` row and calls `events.request_status_changed` once, in the same transaction; a refused change does neither; rows are never updated or deleted; a request with rows has the status of its latest row | S-2 R3, R5, D6, D8 | One transaction in the status and reopen routes; DB CHECKs. Planned (S-2) |
| INV-21 | Only the submitter, still a resident of the community, reopens or follows up a request, and reopens only while `now − resolved_at < REOPEN_WINDOW_DAYS` days | S-2 R4, D9, D10, D11, AC-9, AC-41 | `access.require_resident` plus a submitter check; window check under the row lock. Planned (S-2) |
| INV-22 | The manager request list and every `ManagerRequestOut` contain only requests of the path or request's community, each with that community's stored name | S-2 D5 | Query `WHERE r.community_id = %s` joined to `communities`. Planned (S-2) |
| INV-23 | A follow-up links only to a `Resolved` request of the same caller, community and unit, and the link never changes | S-2 D10, AC-42 | Follow-up route under INV-21 access; INSERT only. Planned (S-2) |
| INV-77 | The estate summary includes only communities where the caller holds admin; valid non-admins get exact 404, invalid callers retain 401 | S-19 D1–D3, AC-60 | access.require_admin_anywhere and ordered auth; planned T3 |
| INV-78 | Scoped counts and Paid sums cannot multiply through joins; resident totals count distinct scoped resident users | S-19 D5–D7, D10, AC-61 | Separate aggregates; membership reads only in access.py; planned T3 |
| INV-79 | Active-request age uses the same whole-second UTC as_of, original creation time, clamped whole days and setting-defined exclusive upper bounds | S-19 D4, D8–D9, AC-62 | app.clock.now, settings.ESTATE_REQUEST_AGE_BUCKET_DAYS and summary builder; planned T3 |
| INV-80 | Recorded money includes only Paid amounts of scoped units, all methods; billing-month axis is scoped, sorted and zero-filled between first/last Paid month | S-19 D10–D11, AC-63 | db scoped payment aggregate and integer month indexing; planned T3 |
| INV-81 | Each estate GET reads a consistent read-only snapshot; new calls/restarts read persisted data rather than client caches or stored summaries | S-19 D3–D4, AC-64 | One REPEATABLE READ READ ONLY transaction for role/count/aggregate reads; planned T3 |
| INV-82 | Estate responses contain only the exact aggregate fields, never tokens, processor IDs, idempotency keys, individual user IDs or request descriptions | S-19 D10, §4, AC-64 | Explicit EstateSummaryOut nested models and SELECT projections; planned T3 |
| INV-83 | Demo admin provisioning requires fake/demo settings, preserves the exact standard demo, rejects unsupported layout before inserts and is serialized/idempotent | S-19 D18–D21, AC-66 | seed.provision_demo_admin with access-only membership validation and transaction locks; planned T3 |

Each INV gets at least one test that tries to break it (handout 2c). FINAL.md lists those tests
in its invariant table.

## 3. Error shape

Every error, from every endpoint, has the same body:

```json
{"detail": "<message>"}
```

This includes 401, 404 for unknown paths and hidden records, 405 `"Method Not Allowed"`, 409, 422
(including framework validation errors) and 500 `"Internal server error"`. Messages are exact and
case-sensitive. No error response sets a `Location` header (S-1 D21).

## 4. API contract

Every endpoint reads the caller from exactly one `X-User-Id` header (S-1 D1, D14). Path ids must
match `^[1-9][0-9]*$` and be at most 9223372036854775807; anything else is `404 "Not found"`.

| Method and path | Request body | Success | Errors (status, message, when) | ACs |
|---|---|---|---|---|
| `POST /communities/{community_id}/requests` | `{"category": str, "description": str}` | `201 RequestOut` | 401 "Unknown user": missing, invalid or unknown caller. 404 "Not found": bad id, or caller not a resident there. 422 "Invalid request body": not a JSON object, or a missing or non-string field. 422 "Description is required": blank after trimming. 422 "Description is too long": over MAX_DESCRIPTION_CHARS. 422 "Unknown category": not in REQUEST_CATEGORIES | AC-1, AC-2 |
| `GET /communities/{community_id}/requests` | — | `200 list[RequestOut]`, newest first | 401; 404 (not a resident there) | AC-1, AC-3, AC-5 |
| `GET /requests/{request_id}` | — | `200 RequestOut` | 401; 404 (missing, another community, or a neighbor's request) | AC-4, AC-6 |
| `POST /communities/{community_id}/payment-schedules` | `{"method": str, "day_of_month": int, "token": str}` | `201 ScheduleOut` | 401; 404 (not a resident). 422 "Invalid request body": shape or type. 422 "Unknown method". 422 "Day must be 1 to 28". 422 "Token is required". 409 "Schedule already exists" | AC-18 |
| `GET /communities/{community_id}/payment-schedules/mine` | — | `200 ScheduleOut` | 401; 404 (not a resident, or no schedule) | AC-18 |
| `GET /communities/{community_id}/payments?month=YYYY-MM` | — | `200 list[PaymentOut]`, ordered by unit_id, attempt, id | 401; 404 (not the unit's resident and not a manager there; includes board members and admins, OQ4); 422 "Invalid month" | AC-19 to AC-22 |
| `POST /payment-runs` (only when DEMO_MODE is on) | `{"today": str}`, `today` optional | `200 RunResultOut` | 401. 404 "Not found": demo mode off, or caller is not a manager in any community. 422 "Invalid request body". 422 "Invalid date". 409 "Payment run already in progress". 500 "Internal server error": the run stopped (S-6 D31) | AC-19, AC-20, AC-22 |
| `POST /communities/{community_id}/units/{unit_id}/manual-payments` | `{"billing_month": str}` | `201 PaymentOut` | 401. 404: bad ids, caller not a manager of the community, or unit not in the community. 422 "Invalid request body". 422 "Invalid billing month". 409 "Payment already recorded". 409 "Scheduled payment is pending" (OQ5). 409 "Dues are not set" | AC-21 |
| `GET /communities/{community_id}/manager/requests` | — | `200 list[ManagerRequestOut]`: `Open`, `In progress`, `Resolved`; each by created_at, then id, ascending | 401; 404 (bad id, or not a manager there; includes residents, board members and admins) | AC-39 |
| `POST /requests/{request_id}/status` | `{"status": str}` | `200 ManagerRequestOut` | 401. 404: bad id, missing, or caller not a manager of its community. 422 "Invalid request body": not a JSON object, or `status` missing or not a string. 422 "Unknown status": not exactly `Open`, `In progress` or `Resolved`. 409 "Status is unchanged". 409 "Status must move to In progress first": `Open` → `Resolved`. 409 "Status cannot move back" | AC-7, AC-8, AC-10, AC-40, AC-43 |
| `POST /requests/{request_id}/reopen` | — (ignored) | `200 RequestOut` | 401. 404: bad id, missing, or caller not its submitter and a resident there (managers included). 409 "Only a resolved request can be reopened". 409 "Reopen window has passed" | AC-9, AC-41 |
| `POST /requests/{request_id}/follow-ups` | `{"category": str, "description": str}` (`RequestIn`) | `201 RequestOut` (the new request) | 401. 404 as reopen. 422: S-1's four messages. 409 "Only a resolved request can have a follow-up" | AC-42 |
| `GET /requests/{request_id}/status-changes` | — | `200 list[StatusChangeOut]`, oldest first | 401; 404 (not the submitter-resident and not a manager of its community) | AC-40 |
| `GET /admin/estate-summary` | — | `200 EstateSummaryOut`, one live scoped estate snapshot | 401 "Unknown user": existing caller checks. 404 "Not found": authenticated caller has no admin membership. 500 "Internal server error": unexpected failure. No query/body filters | AC-60 to AC-64 |
| Any other path or method | — | — | 404 "Not found" (unknown path); 405 "Method Not Allowed" | — |

**Response models:**
- `RequestOut` = `{id, community_id, unit_id, category, description, status, created_at}`
- `ScheduleOut` = `{id, unit_id, method, day_of_month, active}` (no `token`)
- `PaymentOut` = `{id, unit_id, billing_month, amount_cents, method, status, attempt, created_at}`
- `RunResultOut` = `{charged, failed, skipped}`
- `ManagerRequestOut` = `{id, community_id, community_name, unit_id, unit_label, category, description, status, created_at, status_changed_at, related_request_id}` (S-2)
- `StatusChangeOut` = `{id, from_status, to_status, changed_by_role, changed_at}`; `changed_by_role` is `manager`, `resident` or null (S-2 D7)

**Request model added for S-2:** `StatusIn` = `{status: str}`, strict, `extra = ignore` (§7). The
follow-up route reuses `RequestIn` unchanged; `RequestIn` and `RequestOut` keep their exact fields
(S-2 D12).

**S-19 response models** (exact shapes; nested fields are always present):
- `RequestCountsOut = {open: int, in_progress: int, resolved: int}`.
- `RequestAgeBucketOut = {min_days: int, max_days_exclusive: int|null, count: int}`.
- `MonthlyPaidOut = {billing_month: str, amount_cents: int}`.
- `EstateTotalsOut = {community_count: int, unit_count: int, resident_count: int,
  requests_by_status: RequestCountsOut, requests_by_age: list[RequestAgeBucketOut], paid_cents: int}`.
- `EstateCommunityOut = {community_id: int, community_name: str, unit_count: int,
  resident_count: int, requests_by_status: RequestCountsOut,
  requests_by_age: list[RequestAgeBucketOut], paid_cents: int, paid_by_month: list[MonthlyPaidOut]}`.
- `EstateSummaryOut = {as_of: str, totals: EstateTotalsOut,
  communities: list[EstateCommunityOut], paid_by_month: list[MonthlyPaidOut]}`.

All counts and cents are nonnegative integers. Communities sort by ID, age groups by min_days,
months by billing_month; max_days_exclusive is the only nullable field. Status keys map
Open/In progress/Resolved to open/in_progress/resolved. Aging includes active requests only,
floors elapsed days from original creation, clamps future timestamps to zero, and uses the
whole-second UTC as_of from clock.now. The setting defines all bucket bounds returned to the
page. Monthly series include all scoped Paid billing months (all methods, including manual),
zero-fill first through last inclusive, and use the same axis per community. Without any
scoped Paid payment, all monthly series are empty and paid_cents is zero. Empty communities
with an admin membership still have a zero-valued row. See S-19 D5–D11 for complete semantics.

**Page calls:** `web/src/api/data.js` uses the listed S-1/S-2/S-6 routes and, for admins,
`getEstateSummary()` calling `/admin/estate-summary`. The user selector sends X-User-Id.
All existing data-module exports keep their behavior. The estate panel renders once per
admin user, with chart-equivalent tables and no cached summary surviving a user switch.

## 5. Check order

Every route checks in this order, and the first failure is returned (S-1 D6, S-6 D22, D36, D37):

1. Caller: 401.
2. Path ids: 404.
3. Role and membership, including unit-in-community: 404.
4. Body shape and types: 422 "Invalid request body".
5. Value rules, in field order: 422 with the specific message.
6. State: 409.
7. Success.

**S-2 routes:**
- **Step 3 finds the community through the request.** The four `/requests/{request_id}/…` routes
  read the request row, and the caller must hold the required role in its community; otherwise
  404, the same for a missing or a hidden request (INV-2).
- **Who passes step 3:**
  - `status`: a manager of the request's community;
  - `reopen` and `follow-ups`: the submitter, with the `resident` role there;
  - `status-changes`: either.
- **Step 6 runs under the request-row lock,** in this order:
  - `status`: unchanged, then must move to In progress first, then cannot move back;
  - `reopen`: not resolved, then window passed.

**S-19 estate summary:** caller validation first (401); admin scope second (404), resolved
by access.py in the same REPEATABLE READ READ ONLY transaction as all counts/aggregates.
There are no path IDs, body or declared query parameters. Unknown query keys cannot widen
scope. Every aggregate uses only the returned admin-role community IDs, even when the caller
has other roles elsewhere. Separate unit, resident, request and payment aggregates prevent
join fan-out. Capture clock.now once and truncate to whole UTC seconds for as_of and ages.
The endpoint performs no writes or processor calls; a new GET reads a new database snapshot.

FastAPI parses a declared body parameter before it runs dependencies (`fastapi/routing.py:472`
vs `:529`, FastAPI 0.165.2). So **bodies are validated inside a dependency that depends on the
membership dependency** (task 3), not as a plain body parameter. Content-Type is not checked
(S-1 D15).

## 6. Runtime settings

Read in `app/settings.py`. `.env.example` lists every setting with a placeholder.

| Setting | Environment variable | Default | Purpose |
|---|---|---|---|
| DATABASE_URL | `COMMUNITYCONNECT_DATABASE_URL` | `postgresql://postgres:postgres@localhost:5432/communityconnect` | App database (S-1 D16) |
| DATABASE_SCHEMA | `COMMUNITYCONNECT_DB_SCHEMA` | `public` | App schema and Liquibase default schema (ADR 0010); the test fixture overrides this per test |
| (tests) | `COMMUNITYCONNECT_TEST_DATABASE_URL` | `…/communityconnect_test` | Test database (S-1 D18) |
| PROCESSOR | `COMMUNITYCONNECT_PROCESSOR` | `stripe_test` | `stripe_test` or `fake` (S-6 D38) |
| FAKE_DECLINED_TOKENS | `COMMUNITYCONNECT_FAKE_DECLINED_TOKENS` | `pm_card_chargeDeclined` | Tokens the fake processor declines |
| DEMO_MODE | `COMMUNITYCONNECT_DEMO_MODE` | off | Turns on `POST /payment-runs` and `today` |
| (compose) | `COMMUNITYCONNECT_DB_PORT` | `5432` | Host port for the Docker database (task 11) |
| (unused) | `STRIPE_TEST_KEY` | placeholder | Named in S-6 D20; the Stripe processor is not built |

**T1 migration configuration (implementation pending):** the Docker Compose `liquibase`
service uses the official `liquibase/liquibase` image, a pinned tag to be approved before it is
added, the `tools` profile and a read-only mount of `db/changelog/`. In Compose its JDBC URL is
`jdbc:postgresql://db:5432/communityconnect` (the database service's internal port), and
`--default-schema-name` comes from `COMMUNITYCONNECT_DB_SCHEMA`, default `public`, matching the
app. Credentials are deployment configuration and must not introduce real secrets into Git.
`make migrate` applies the master changelog; `make migrate-status` reports pending changesets.
The operator targets the intended database and provisions the selected schema before running
Liquibase. No host Java or new Python dependency is required. Named application settings stay
in `app/settings.py`; this decision adds no new application setting or startup mode flag.

REQUEST_CATEGORIES, MAX_DESCRIPTION_CHARS, RETRY_DELAY_DAYS, MAX_PAYMENT_ATTEMPTS and REOPEN_WINDOW_DAYS
(S-2 D9: `7` days, to be confirmed by Kundan Singh, review DD-5) stay named settings in
`app/settings.py` (S-1 D8, S-6 D15). They are never hard-coded elsewhere.

S-19 adds named display setting `ESTATE_REQUEST_AGE_BUCKET_DAYS = (7, 30)` in
`app/settings.py` only (no environment variable). Read it at call time; it must be nonempty,
strictly increasing positive integers. It produces [0,7), [7,30), [30,infinity) groups, not
an SLA. Return actual bounds, so the page does not copy numeric limits. Demo provisioning
uses existing DEMO_MODE and PROCESSOR; no new credentials or settings.

## 7. Spec layer

- **Typed models:** `app/models.py` (task 2) holds the request models `RequestIn`, `ScheduleIn`,
  `ManualPaymentIn` and `PaymentRunIn`, and the response models above.
- **Request models:** strict types and `extra = ignore`. Value rules raise the exact §4 messages
  in field order, and any other validation error becomes "Invalid request body".
- **Response models:** they make INV-8 structural, because `ScheduleOut` has no `token` field.
- **OpenAPI:** the models are published in the OpenAPI document. `docs/openapi.json` is exported
  after the last contract change (handout 2b).

**S-19 OpenAPI publication:** publish EstateSummaryOut and its nested models
EstateTotalsOut, EstateCommunityOut, RequestCountsOut, RequestAgeBucketOut and MonthlyPaidOut.
GET /admin/estate-summary is available independent of DEMO_MODE; auth/scoping is mandatory.
Regenerate docs/openapi.json after backend implementation, including its 401/404/500 error
schemas. Tests/test_export_openapi.py route/model additions are explicitly approved contract
changes; no locked acceptance/API test changes are authorized.
