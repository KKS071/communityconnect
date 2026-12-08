# 1. System context: who uses CommunityConnect, and what it talks to

**Level:** C4 level 1 (system context). **Sources:** `README.md`; `docs/design/S-1.md`, `S-2.md`,
`S-6.md`; `docs/proposals/production-v1/README.md`; `docs/proposals/production-v1/user-journeys.md`.

CommunityConnect is one web application, run by a property-management company, for the
homeowner associations (HOAs) it manages. Each person has one account and sees only what their
role in each community allows (S-1 R2: anything hidden looks exactly like something missing).

```mermaid
C4Context
  title CommunityConnect: system context

  Person(resident, "Resident (owner)", "Submits and follows maintenance requests; schedules and pays monthly dues")
  Person(tenant, "Tenant", "Planned (S-9): submits requests for the unit they rent")
  Person(manager, "Community manager", "Works the request queue of each community they manage; records manual payments")
  Person(board, "Board member", "Oversees their community; never sees payments (S-6 OQ4)")
  Person(admin, "Management-company admin", "Sees the estate overview of the communities where they hold the admin role (S-19)")

  Enterprise_Boundary(company, "Property-management company") {
    System(cc, "CommunityConnect", "Web page and JSON API: maintenance requests, request status, dues schedules and payments")
  }

  System_Ext(processor, "Payment processor", "FakeProcessor in tests and demo; Stripe in test mode only (planned, ADR 0009 draft). No real money")
  System_Ext(email, "Email", "Mailpit in development (planned, S-12 and sign-in links); production provider not chosen")
  System_Ext(scheduler, "Scheduler", "Starts the daily payment run (planned, NFR-4); today a demo button or a Python call")

  Rel(resident, cc, "Uses", "HTTPS, browser")
  Rel(tenant, cc, "Uses", "HTTPS, browser")
  Rel(manager, cc, "Uses", "HTTPS, browser")
  Rel(board, cc, "Uses", "HTTPS, browser")
  Rel(admin, cc, "Uses", "HTTPS, browser")
  Rel(cc, processor, "Charges a saved card token", "processor.charge(token, amount, idempotency key)")
  Rel(cc, email, "Sends notifications and sign-in links", "SMTP")
  Rel(scheduler, cc, "Starts a payment run", "planned")
```

## Boundaries

| Inside CommunityConnect | Outside it (never stored or done by us) |
|---|---|
| Requests, their status history, schedules, payments, memberships | Card and bank numbers: only the processor's token is kept, and never returned (INV-8) |
| Deciding who may see what (`app/access.py`) | Real money movement: Stripe test mode only; no real payments are authorized |
| The demo data and the sample-data views | Email delivery: handed to SMTP (Mailpit in development) |
| | Sign-in today: the `X-User-Id` header (S-1 D1); magic-link sign-in is planned (NFR-1) |

## Constraints that shape everything

- One login per person; roles are per community (`resident`, `board_member`, `manager`, `admin`).
- A record the caller may not see returns exactly `404 {"detail": "Not found"}` (S-1 R2, INV-2).
- Board members get 404 on payments (S-6 OQ4).
- Payments are charged at most once per unit and month (INV-9 to INV-13).
