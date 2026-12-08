# NFR-2 Authorization for tenants, board members and role end dates: design note

**Status:** DRAFT prepared by Claude Code on 2026-12-08 for team review. Review row NFR-2 (P0):
"Extend role checks to tenants, board members and role end dates. Tests in the INV-1/INV-16 style
prove tenants never see payments and removed board members get 404." Builds on INV-1 to INV-3,
INV-16, INV-17, ADR 0002, S-9 and DD-3 / DD-4. New rules INV-30 to INV-33 are in
`backend-design-amendment-S9-S12.md`.

## 1. Problem

Access today is decided by one `memberships` row per user and community, which never expires
(`app/access.py`). A former board member kept the board folder for six months (E-6); a former
occupant kept receiving or seeing another owner's data (E-18); a tenant must never see the owner's
account (E-11). The checks must cover the new `tenant` role and roles that end.

## 2. Model

| Role | Unit | Dates | Grants (today; later stories add rows) |
|---|---|---|---|
| `resident` (owner, S-9 D1) | required | optional (`ends_on` set by S-15 on a sale) | own requests (INV-1); own unit's schedule and payments (INV-3, INV-16) |
| `tenant` (S-9) | required | both required | own requests (INV-33, backend amendment); **nothing** about payments or schedules (INV-32) |
| `board_member` | none | optional term end (DD-3) | nothing yet; S-4 board folder, S-8/S-13 reports later. Payments: `404` (S-6 OQ4) |
| `manager` | none | optional | community payments (INV-16), manual payments (INV-17), runs (INV-15), notification failures (S-12) |
| `admin` | none | optional | nothing yet (S-4 AC-15 removes roles) |

**One rule for every role (INV-31):** a membership grants something only on dates from `starts_on`
to `ends_on` inclusive (UTC date, S-9 D3, OQ3). Outside that window, and after the row is deleted,
every endpoint answers exactly as for a non-member: `404 {"detail": "Not found"}` (ADR 0002).

## 3. Decisions

- **A1: Enforced in one place.** The date window is applied inside `access.require_member` and
  `access.require_any_manager`, and in the S-12 recipient query, so every current and future
  `require_*` function inherits it. Endpoints never read `memberships` or compare dates (AGENTS.md
  access rule). **Proposed (review NFR-2 / agent), owner: Kundan Singh.**
- **A2: Removal is immediate.** Deleting the membership (`seed.remove_membership`) or setting
  `ends_on` to a past date ends access on the caller's next request, because every request reads
  `memberships` again and nothing caches roles. NFR-1 sessions must keep this: a session stores the
  user id, never the roles. **Proposed (review DD-3), owner: Kundan Singh.**
- **A3: Board term end date.** A board membership may carry `ends_on` (DD-3 "term end date that
  expires on its own"). The quarterly confirmation list for managers is S-4 work, not this note.
  **Proposed (review DD-3), owner: Kundan Singh.**
- **A4: Tenants on payments.** `require_payment_viewer` keeps its allow-list (active `resident` with
  a unit, or active `manager`); `tenant` is not on it, so it gets `NotFound`. Schedules keep
  `require_resident`. No code path ever returns a tenant a payment. **Proposed (review NFR-2,
  decision 2026-12-08), owner: Gustavo Abreu.**
- **A5: Board members and payments.** Unchanged (`404`, S-6 OQ4, settled) until S-8/S-13 decide
  what a board member sees; the review's S-13 "units only, no names" applies then.
  **Human decision (S-6 OQ4); owner of the change: Team.**
- **A6: Allow-lists only.** Every `require_*` names the roles it accepts; an unknown or new role is
  refused by default. **Proposed (agent), owner: Team.**

## 4. INV-style tests needed

Each test tries to break one rule and asserts the exact `404 {"detail": "Not found"}` body, the
same body as an id that does not exist (INV-2). Proposed file `tests/test_nfr2_authorization.py`
(outside the locked scopes). Fixtures: Mountain Ridge (MR) with units 7, 12, 20; O7 owner of unit 7;
T1 active tenant of unit 7; T0 tenant of unit 7 whose lease ended yesterday; R1 owner-occupant of
unit 12; M1 manager; B1 board member; `app.clock.now` replaced.

| Test | Rule | Tries to |
|---|---|---|
| `test_inv32_tenant_cannot_list_payments` | INV-16 ext, INV-32 | T1 `GET /communities/MR/payments?month=…` while unit 7 and unit 12 have payments: `404` (also for a valid and an invalid month, so the 404 comes before 422) |
| `test_inv32_tenant_cannot_read_or_create_schedule` | INV-3 ext, INV-32 | T1 `GET .../payment-schedules/mine` and `POST .../payment-schedules`: `404`; schedule count unchanged |
| `test_inv32_tenant_cannot_record_manual_payment_or_run` | INV-17, INV-32 | T1 `POST .../units/7/manual-payments` and (demo mode) `POST /payment-runs`: `404`; payment count unchanged |
| `test_inv32_tenant_payment_404_equals_missing_community` | INV-2 | T1's payments 404 body equals the body for community id 999999 |
| `test_inv33_tenant_sees_only_own_requests` | INV-1 ext, INV-33 | O7 and T1 each submit for unit 7; T1's list has only T1's; T1 `GET /requests/{O7's id}`: `404` |
| `test_inv33_tenant_request_unit_is_lease_unit` | INV-33 | T1 sends `"unit_id": 12` in the body: ignored; stored `unit_id` is unit 7 |
| `test_inv31_lease_ended_tenant_gets_404_everywhere` | INV-31 | T0 on every S-1 endpoint, including a request T0 submitted during the lease: `404`; T0's request still exists for the manager |
| `test_inv31_lease_end_is_inclusive` | INV-31, S-9 D6 | clock at `ends_on`: `200`; clock at `ends_on + 1 day`: `404` |
| `test_inv31_lease_not_started_gets_404` | INV-31 | clock at `starts_on - 1 day`: `404` |
| `test_inv31_removed_board_member_gets_404` | INV-31, DD-3 | Unit-level: `access.require_member` for B1 succeeds, then raises `NotFound` after `seed.remove_membership` and, separately, after `set_membership_end(yesterday)`. API-level: becomes S-4 AC-15 / AC-59 once a board endpoint exists (until then every board call is already `404`, so an API test alone proves nothing) |
| `test_inv31_ended_manager_loses_manager_routes` | INV-31 | M1 with `ends_on` yesterday: payments list, manual payment and `POST /payment-runs` → `404` |
| `test_inv30_tenant_membership_needs_unit_and_dates` | INV-30 | `seed.add_membership(..., "tenant")` without unit, without a date, with a unit of another community, with `starts_on > ends_on`: `ValueError`; direct INSERT violating the CHECK: rejected |
| `test_inv16_board_member_still_404_on_payments` | INV-16 | B1 active: payments `404` (guards S-6 OQ4 until S-8 changes it) |
| Property test (Hypothesis, if allowed) | INV-31 | for random `starts_on <= ends_on` and `today`, access granted iff `starts_on <= today <= ends_on` |

Mutation targets: the two date comparisons in `require_member` (`<=` vs `<`), the role allow-lists,
and the `submitted_by` filter.

## 5. Open questions

- **NQ1:** Local date or UTC for "end of that date" (S-9 OQ3). Owner: Team.
- **NQ2:** Does a manager whose `ends_on` passes keep read-only access for handover? Default: no.
  Owner: Kundan Singh.
- **NQ3:** Who may set role end dates in production (manager, admin), and is each change written to
  the NFR-5 audit log? Owner: Kundan Singh.
