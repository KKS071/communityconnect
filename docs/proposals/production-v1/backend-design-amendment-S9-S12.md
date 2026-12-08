# Proposed amendment to docs/backend-design.md for S-9, S-12 and NFR-2

**Status:** DRAFT by Claude Code, 2026-12-08. For the team to apply by hand or as a patch after the
design docs S-9.md and S-12.md are merged (API contract rule: design docs first, then this file,
then tests, then code). INV numbers are INV-30 to INV-38: S-2/S-3 take INV-18 to INV-24 and the sibling drafts for S-16/NFR-4/NFR-5 and NFR-1/NFR-3 start at INV-39 and INV-50.
"Enforced at" names the planned place; nothing here is built.

## §1 Data model: changed and new rows

Replace the `memberships.role` and `memberships.unit_id` rows and add two rows after them:

```
| | role | TEXT | yes | | `resident` (unit owner, S-9 D1), `tenant` (S-9), `board_member`, `manager` or `admin` |
| | unit_id | BIGINT | no | | FK units. Required for `resident` and `tenant`, in the same community (`app/seed.py`, S-1 D17, S-9 D8); DB CHECK for `tenant` |
| | starts_on | DATE | no | | First day the membership grants access. Required for `tenant` (S-9 D2, D7) |
| | ends_on | DATE | no | | Last day, inclusive (S-9 D6). Required for `tenant`; optional board term end (NFR-2 A3). CHECK `starts_on <= ends_on` when both set |
```

`users.email` is defined by the NFR-1 amendment (nullable, UNIQUE on `lower(email)`); S-12 only
reads it. Null means no email can be sent (S-12 D6).

Add two tables after `payments`. They replace the placeholder `notifications` row in the NFR-1/NFR-3 amendment (S-14 notices then use `kind` and this outbox):

```
| notifications | id | BIGINT | yes | PK | |
| | event_key | TEXT | yes | UNIQUE (event_key, user_id, channel) | `request-status:{request_id}:{change_id}` (S-12 D1) |
| | user_id | BIGINT | yes | | FK users. The recipient |
| | community_id | BIGINT | yes | | FK communities |
| | unit_id | BIGINT | yes | | FK units |
| | request_id | BIGINT | no | | FK requests |
| | kind | TEXT | yes | | `request_status` (later stories add kinds) |
| | channel | TEXT | yes | | `email` or `portal` |
| | recipient_role | TEXT | yes | | `owner` or `tenant` |
| | title | TEXT | yes | | No description, names or addresses (S-12 R4) |
| | body | TEXT | yes | | Same rule |
| | status | TEXT | yes | | email: `Pending`, `Sending`, `Sent`, `Failed`; portal: `Delivered` |
| | attempts | INTEGER | yes | | >= 0, <= NOTIFY_MAX_ATTEMPTS |
| | next_attempt_at | TEXT | no | | UTC. Set while `Pending` |
| | claimed_at | TEXT | no | | UTC. Set while `Sending` |
| | sent_at | TEXT | no | | UTC |
| | read_at | TEXT | no | | UTC. Portal only |
| | provider_id | TEXT | no | | From the EmailSender |
| | last_error | TEXT | no | | `no_address`, `rejected`, `unavailable` |
| | created_at | TEXT | yes | | UTC |
| notification_preferences | user_id | BIGINT | yes | PK | FK users |
| | request_updates_email | BOOLEAN | yes | | Default `true`; no row means `true` (S-12 D5) |
```

## §2 Invariants: changed and new rows

Append to INV-1: "**S-9:** the same rule holds for a `tenant` (INV-33)."
Append to INV-3: "**S-9:** a `tenant` creates and reads requests (INV-33), never a schedule (INV-32)."
Replace INV-16's Rule with: "Payments are listed only to the unit's own active resident (owner), or to an active manager of that community (all its units); everyone else, **including tenants** and board members, gets 404". Add "S-9, NFR-2 A4" to its Source.

```
| INV-30 | A `tenant` membership has a unit in the same community and both dates, with starts_on <= ends_on; any membership with both dates has starts_on <= ends_on | S-9 R5, D8 | DB CHECKs on `memberships` (`app/db.py::init_db`); `seed.add_membership`, `seed.set_membership_end`. Planned |
| INV-31 | A membership grants access only on UTC dates from starts_on to ends_on inclusive (null = open); outside that window, or once deleted, every endpoint answers as for a non-member (404) | S-9 R3, D3, D6; NFR-2 A1, A2; DD-3, DD-4 | `access.require_member`, `access.require_any_manager`, `access.request_notice_recipients`. Planned |
| INV-32 | A tenant never receives a payment, schedule or run result: every payment, schedule, manual-payment and payment-run route returns 404 | S-9 R2; NFR-2 A4; decision 2026-12-08; E-11 | Role allow-lists in `require_resident`, `require_payment_viewer`, `require_manager`, `require_any_manager`. Planned tests |
| INV-33 | A tenant's request list and detail contain only requests they submitted, in a community where their tenancy is active; a request's unit_id is the caller's membership unit, never taken from the body | S-1 D20; S-9 R1, R4, D5 | `access.require_occupant` plus the `submitted_by` filter; INSERT from the membership row (`app/main.py`). Planned |
| INV-34 | A request status change and its notifications commit in one transaction, and one event gives each recipient at most one `email` and one `portal` notification | S-12 R1, R2, D1; S-2 D8 | `app/events.py::request_status_changed` on the route's connection; UNIQUE (event_key, user_id, channel) with `ON CONFLICT DO NOTHING`. Planned |
| INV-35 | A request status event notifies exactly the active submitter and the unit's active owners, nobody else (other units, communities, managers, board, former tenants); each gets a portal notice, and an email unless they opted out of that non-required kind | S-12 R3, R5, D2, D4, D5; NFR-6; decision 2026-12-08 | `access.request_notice_recipients`; `notify` reads `notification_preferences` when writing the event. Planned |
| INV-36 | A notification's title and body never contain the request description or any person's name or email | S-12 R4, D3; NFR-8; E-11 | `notify.render_request_status` builds text from unit label, community, category and status only. Planned |
| INV-37 | Every email send uses the key `notification:{id}`; a row ends `Sent` or `Failed`, and `Failed` after at most NOTIFY_MAX_ATTEMPTS attempts | S-12 R6, D7 | `notify.send_pending_emails` with `db.claim_pending_emails` (`FOR UPDATE SKIP LOCKED`). Planned |
| INV-38 | Portal notices are listed and marked read only by their recipient with an active membership in that community; notification failures only by an active manager there; everyone else gets 404 | S-12 R7, D11 | `access.require_occupant`, `access.require_manager`, `WHERE user_id = %s`. Planned |
```

## §4 API contract: changed and new rows

Change the 404 text of the three S-1 rows from "caller not a resident there" to "caller has no
active `resident` or `tenant` membership there (INV-31, INV-33)". Add to the two schedule rows and the
payments row: "includes tenants (INV-32)". Add "or the caller's manager membership is not active
(INV-31)" to the manual-payment and payment-run rows.

New rows:

```
| `GET /communities/{community_id}/notices` | — | `200 list[NoticeOut]`, newest first | 401; 404 (bad id, or no active resident or tenant membership there) | AC-30, AC-31, AC-53 |
| `POST /notices/{notice_id}/read` | — | `200 NoticeOut` (idempotent) | 401; 404 (bad id, missing, another person's notice, or membership no longer active) | AC-30 |
| `GET /me/notification-preferences` | — | `200 PreferencesOut` | 401 | AC-53 |
| `PUT /me/notification-preferences` | `{"request_updates_email": bool}` | `200 PreferencesOut` | 401; 422 "Invalid request body" (not an object, missing field, not a JSON bool) | AC-53 |
| `GET /communities/{community_id}/notification-failures` | — | `200 list[FailureOut]`, newest first | 401; 404 (not an active manager there) | AC-55 |
```

New response models:
- `NoticeOut` = `{id, community_id, unit_id, request_id, kind, title, body, created_at, read_at}`
- `PreferencesOut` = `{request_updates_email}`
- `FailureOut` = `{id, unit_id, request_id, recipient_role, attempts, last_error, created_at}`

Page calls: the page adds `listNotices`, `markNoticeRead`, `getPreferences`, `putPreferences` and
`listNotificationFailures` to `web/src/api/data.js`; "the eight routes above" becomes thirteen.

## §5 Check order

Replace step 3 with:

3. Role and membership, including unit-in-community **and the active date window (INV-31)**: 404.

No other change. `/me/...` routes have no step 2 or 3.

## §6 Runtime settings

```
| EMAIL_SENDER | `COMMUNITYCONNECT_EMAIL_SENDER` | `fake` | `fake` only until a provider is chosen (S-12 OQ1); any other value stops start-up |
| EMAIL_FROM | `COMMUNITYCONNECT_EMAIL_FROM` | placeholder | Sender address; unused by `fake` |
```

Add to the closing paragraph: "NOTIFY_MAX_ATTEMPTS (5), NOTIFY_RETRY_DELAY_SECONDS (60),
NOTIFY_CLAIM_TIMEOUT_SECONDS (300) and NOTIFY_BATCH_SIZE (100) are named settings in
`app/settings.py` (S-12 D10); provisional, not interview-set."

## Consequential edits elsewhere (for the human)

- `docs/design/S-1.md` §8: OQ1 → "Settled by the decision of 2026-12-08: yes, see S-9." D10 and D19
  gain "A `tenant` is served as in S-9."
- `docs/design/S-6.md` §8 D7 and D8: add "A `tenant` gets `404 "Not found"` (S-9, INV-32)."
- `AGENTS.md` repository layout: `app/notify.py` and `app/email_sender.py` hold no SQL; SQL stays in
  `app/db.py` and `app/access.py`.
