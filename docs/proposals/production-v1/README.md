# Production v1: P0 design proposals (for team approval)

**Status: PROPOSED.** Nothing in this folder is a contract yet. These drafts implement the P0
part of the production-readiness review (Claude Doc "CommunityConnect — Production Readiness &
Enhancement Requirements", Gustavo Abreu, 2026-12-08,
https://claude.ai/artifact/91vBa9x8LSrKGxZ4HbqD5A).

Under AGENTS.md's "API contract rule", the order is:
1. The team accepts or changes each proposal.
2. Accepted text is moved into `docs/design/` (new story docs), `docs/backend-design.md`,
   `docs/requirements/backlog.md` and `docs/adr/`, each with a ledger entry.
3. Only then are tests written, then code, one story per commit.

Every decision a human has not made is marked **Proposed** with an owner.

Agents drafted these files (Claude Code, Claude Opus 5.5, four parallel subagents, 2026-12-08).
No human has reviewed them yet.

## Contents

| Area | Files | New ACs | New INVs |
|---|---|---|---|
| S-2 Manager updates status | `S-2.md` | AC-39 to AC-43 | INV-18 to INV-24 |
| S-3 Switch communities | `S-3.md` | AC-44, AC-45 | (in S-2's range) |
| S-9 Tenant request | `S-9.md` | AC-50 to AC-52 (keeps AC-27) | INV-30 to INV-38 |
| S-12 Request notifications | `S-12.md` | AC-53 to AC-58 (keeps the review's AC-30, AC-31) | (in S-9's range) |
| NFR-2 Authorization | `NFR-2-authorization.md` | AC-59 | (in S-9's range) |
| S-16 Emergency bypass (911) | `S-16.md` | the review's AC-36 | INV-39 to INV-43 |
| NFR-4 Scheduled payment runs | `NFR-4-scheduled-runs.md`, `adr-0007-scheduled-payment-runs.md` | none | INV-44 to INV-47 |
| NFR-5 Audit log | `NFR-5-audit-log.md` | none | INV-48 to INV-51 |
| NFR-1 Sign-in (magic link + TOTP) | `NFR-1-sign-in.md`, `adr-0008-magic-link-sign-in.md` | none | INV-60 to INV-76 |
| S-6 finish / NFR-3 (Stripe test mode), S-14, S-17, S-18 | `S-6-finish-NFR-3-stripe.md`, `adr-0009-stripe-test-mode-processor.md` | the review's AC-34, AC-37, AC-38 | (in NFR-1's range) |
| Contract rows | `backend-design-amendment-*.md` (4 files) | | |
| Backlog rows | `backlog-amendment-*.md` (2 files) | | |

**Numbering:**
- The INV numbers above are final for review. There are no duplicates: INV-18 to 24, 30 to 51
  and 60 to 76.
- The sign-in and Stripe set was shifted from INV-50..66 to INV-60..76 because it clashed with the
  audit log's INV-50 and INV-51.
- AC numbers do not overlap. AC-30 to AC-38 are the review's own; AC-46 to AC-49 are free.

## Decisions already made by a human (2026-12-08)

- Card payments and real ACH are in v1. The resident pays the card fee, and DD-9 limits it to
  credit cards where the law allows.
- One flat dues amount per unit. Tenants use the app and are notified. The board sees time and
  money. Life-safety emergencies go to 911. Every story S-1 to S-11 is in scope.
- Sign-in is an **email magic link**, invite-only, with TOTP for managers and board members.
- Payments use **Stripe, in test mode only**, through Stripe's hosted forms. No real money.

## Decisions made by Gustavo Abreu, second round (2026-12-08, after the team discussed them)

1. **Sign-in mode for tests (blocking 1): accepted as recommended.**
   - Header mode (`X-User-Id`) stays the default outside production, so the locked tests keep
     working.
   - Production refuses header mode and DEMO_MODE.
   - **In demo mode** the sign-in screen offers **pre-filled sample accounts**: the demo users,
     one click each.
   - The magic-link design has no passwords. See the note on "passwords" below.
2. **Owner/tenant model (blocking 2): S-9 accepted, discussed offline with the team.**
   - `resident` stays the account holder.
   - A new `tenant` role is added.
   - Memberships get `starts_on` and `ends_on`.
3. **AC-38 versus DD-9 (blocking 3): follow DD-9.**
   - The card fee applies to **credit cards only**, never to debit or ACH. AC-38 is to be
     reworded to match before S-18 is accepted.
   - **DD-9's legal check is still required**, and the fee stays off (`CARD_FEE_ENABLED` false)
     until it is done.
4. **ACH charging (blocking 4): accepted as recommended,** behind `ACH_CHARGING_ENABLED`, off by
   default.
5. **Email provider (blocking 5): Mailpit,** for development and the demo.
   - Mailpit is a local SMTP mail catcher with a web inbox, run as a dev-only service in
     `docker-compose.yml` (image `axllent/mailpit`; SMTP port 1025, inbox at
     http://localhost:8025).
   - The app sends with Python's standard `smtplib`, so there is no new Python dependency.
   - A production email provider is still to be chosen before launch.

**"Passwords" in item 1, decided by Gustavo Abreu (2026-12-08):** follow the recommendation.
- Demo mode signs a sample account in with **one click and no password**.
- The real sign-in stays the magic link (ADR 0008), which stores no passwords.

## Decisions the team must make before any P0 code

**Blocking**
1. **Default sign-in mode for tests** (NFR-1). The locked `tests/api` and `tests/acceptance` send
   `X-User-Id`. The recommendation is that header mode is the default outside production and
   refused in production.
2. **Owner and tenant model** (S-9 D1, owner Gustavo Abreu). `resident` stays the unit's account
   holder, a new `tenant` role is added, and memberships get start and end dates. Limitation: no
   lease history, and one person cannot be a tenant in one unit and an owner in another in the
   same community (S-15 would add an occupancy table).
3. **AC-38 contradicts DD-9.** AC-38 adds the card fee to debit too; DD-9 says credit only. AC-38
   must be reworded. **DD-9 needs a legal check** (NJ, PA and each community's state). The fee is
   off by default.
4. **ACH charging** (S-6 D34 and OQ2 must be amended first). Proposed: behind
   `ACH_CHARGING_ENABLED`, off by default, so the existing tests keep passing.
5. **Email provider** for S-12 and the sign-in links. Only a protocol and a fake are designed.
   Still to choose: the provider, idempotency support, sending domain and data terms.

**Conflicts between the drafts**

6. Status history is recorded twice: in S-2's `request_status_changes` and in NFR-5's audit event
   `request.status_changed`. Keep one, or keep both for different purposes.
7. Two `notifications` table designs, one in the NFR-1 amendment and one in S-12's outbox. The
   recommendation is S-12's.
8. `users.email` is unique (NFR-1), so a tenant and an owner cannot share an address (S-12 OQ2).
9. Who owns the S-12 hook: S-12 names Gustavo Abreu; S-2 names Sandeep Garg as architecture lead.
10. The NFR-5 audit export would show board members payment amounts, which conflicts with S-6 OQ4
    (board members get 404 on payments).

**Proposed values to accept or change**
- `REOPEN_WINDOW_DAYS = 7` (DD-5, Kundan Singh).
- The emergency list (DD-7, Team).
- `NOTIFY_MAX_ATTEMPTS`, session and link durations.
- `returned_payment_fee_cents` per community.
- `ENVIRONMENT=production` start-up refusals: `DEMO_MODE`; also `PROCESSOR=fake`, which goes
  beyond the review.

**Open questions:**
- May a manager move a request back?
- Is the reopen window set per community?
- How are Resolved requests ordered, and is the list paged?
- Should the page remember the last community chosen?
- Who records a tenancy?
- Is "end of date" in UTC or the community's local time?
- Is the owner notified when a tenant submits a request?
- Can a manager resend failed emails?
- Who exports the audit log for accounting, given there is no accounting role?
- Which scheduler runs payments, and at what time?
- How long are audit rows kept?
- One Stripe customer per user, or per unit?

## New dependencies that need approval (none added)

| Kind | Packages |
|---|---|
| Python | `stripe`, `pyotp` (or about 40 lines of standard library), `cryptography` (to encrypt TOTP secrets); optional `qrcode`; an email provider SDK, or the standard library's `smtplib` |
| Page (npm) | `@stripe/stripe-js`, `@stripe/react-stripe-js` |
| Developer tool | Stripe CLI, to forward webhooks in test mode |

## Changes to existing documents these proposals need first

- **S-1:**
  - D1, D14 (header sign-in);
  - the "No real sign-in" non-goal;
  - §8 OQ1;
  - D10 and D19.
- **S-6:**
  - OQ1 and OQ2 (now settled by the 2026-12-08 decisions);
  - D2, D7, D8, D20, D25, D34 and D35;
  - §5.
- **`docs/backend-design.md` §1 to §6:**
  - its line "no invariant is enforced only in the page" needs an exception for S-16's INV-41;
  - S-16 and S-2 add routes, so `tests/test_export_openapi.py`'s list of eight routes and
    `docs/openapi.json` change through the contract process.
- **Mutation-tested code changes:**
  - NFR-4 adds a community filter to `run_due_payments`, `db.due_schedules` and
    `db.pending_payments`;
  - NFR-5 adds `actor_user_id` to `record_manual_payment`;
  - the mutation run must be repeated afterwards.
- **`tests/characterization` pins `web/src/api/data.js`,** so moving the page to cookie sessions
  needs a human-approved update.
