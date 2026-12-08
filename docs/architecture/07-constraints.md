# 7. Constraints, invariants and non-goals

**Sources:** `docs/backend-design.md` §2 (the full invariant table, with where each is enforced
and its tests); `AGENTS.md`; `docs/adr/`; the decisions in
`docs/proposals/production-v1/README.md`. This page is a map; the contract wins if they differ.

## Technical constraints

| Constraint | Why | Where recorded |
|---|---|---|
| PostgreSQL without an ORM; SQL only in `db.py`, `access.py`, `auth.py`, `seed.py`, `main.py`, with `%s` placeholders | Plain, reviewable SQL; no injection | ADR 0001, AGENTS.md |
| Hidden records return the same 404 as missing ones | Do not leak that a record exists | ADR 0002, S-1 R2 |
| Claim a payment row before charging; idempotency keys | Never charge twice (E-9) | ADR 0003 |
| Typed bodies checked after access (401, 404, 422, 409) | Errors never reveal hidden data | ADR 0004 |
| React + Vite page served by FastAPI at `/app/`; one data module | Same origin, no CORS; one place for API calls | ADR 0005 |
| Payment run and manual payment over the API; run only in demo mode | Demonstrable, never in production | ADR 0006 |
| Liquibase changelog owns the schema; the app applies the same SQL to test schemas | One schema source, tests stay fast | ADR 0010 |
| Named values only in `app/settings.py` | Values the interviews did not settle stay in one place | AGENTS.md |
| No new dependency without asking; exact versions | Reproducible installs | AGENTS.md |

## Invariants by area (INV IDs from `docs/backend-design.md` §2)

```mermaid
mindmap
  root((Invariants))
    Access and privacy
      INV-1 residents see only their own requests
      INV-2 hidden equals missing, 404
      INV-3 resident role for requests and schedules
      INV-16 payments visible to the unit's resident or a manager
      INV-17 manual payments by a manager of that community
      INV-18 status changes by a manager of that community
      INV-21 reopen and follow-up by the submitter only
      INV-22 manager lists hold only that community
    Valid data
      INV-4 category and description rules
      INV-5 new requests are Open
      INV-6 one schedule per unit
      INV-7 schedule method, day 1 to 28, token
      INV-8 token never returned
      INV-14 amount and billing month format
    Payment integrity
      INV-9 one Paid per unit and month
      INV-10 unique idempotency keys
      INV-11 a run skips Paid months
      INV-12 manual payment refused while Pending or Paid
      INV-13 completed payments never overwritten
      INV-15 one payment run at a time
    Estate summary
      INV-77 only communities where the caller is admin
      INV-78 counts and sums never multiplied by joins
      INV-79 ages from one whole-second as_of
      INV-80 only Paid amounts, zero-filled months
      INV-81 one read-only snapshot per call
      INV-82 aggregates only, no secrets or people
      INV-83 demo admin only in demo mode with the fake processor
    Request lifecycle
      INV-19 Open to In progress to Resolved; reopen in window
      INV-20 one history row per accepted change
      INV-23 follow-ups link to a Resolved request
```

## Non-goals today (and what is planned instead)

| Not built | Planned in |
|---|---|
| Real sign-in (header `X-User-Id` only) | NFR-1: email magic link, sessions, TOTP; one-click demo accounts |
| Tenants as users | S-9 (accepted) |
| Email notifications | S-12, with Mailpit in development |
| Real card or ACH charging | Stripe test mode only (ADR 0009 draft); ACH behind `ACH_CHARGING_ENABLED`, off |
| A scheduler for the daily run | NFR-4 (ADR 0007 draft) |
| An audit log | NFR-5 |
