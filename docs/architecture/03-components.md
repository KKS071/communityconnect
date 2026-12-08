# 3. Components: inside the API and the page

**Level:** C4 level 3 (components). **Sources:** the modules in `app/` and `web/src/`;
`AGENTS.md` (repository layout, access rule); `docs/backend-design.md` §5 (check order).

```mermaid
C4Component
  title CommunityConnect API: components

  Container(page, "Page", "React", "web/src/api/data.js is the only module that calls the API")
  ContainerDb(db, "Database", "PostgreSQL 16")
  System_Ext(processor, "Payment processor")

  Container_Boundary(api, "API (app/)") {
    Component(main, "Routes", "main.py", "Every route; ordered dependencies 401, then 404, then 422, then 409; serves /app/")
    Component(auth, "Caller", "auth.py", "Reads X-User-Id; unknown caller is 401")
    Component(access, "Access rules", "access.py", "Membership and role checks; the only place that reads memberships; hidden is 404")
    Component(models, "Typed models", "models.py", "Request bodies (strict) and response models; to_invalid maps errors to 422 messages")
    Component(payments, "Payments", "payments.py", "Payment run (claim before charge), retries, manual payments")
    Component(processorc, "Processor adapter", "processor.py", "FakeProcessor; StripeTestProcessor placeholder; chosen from settings at start")
    Component(dbm, "Data access", "db.py", "All SQL; row locks; schema initialization from db/changelog (ADR 0010)")
    Component(events, "Events", "events.py", "request_status_changed hook for S-12; no-op today")
    Component(settings, "Settings", "settings.py", "Named values and environment settings")
    Component(clock, "Clock", "clock.py", "now() and today() in UTC; replaced in tests")
    Component(seed, "Seed", "seed.py", "Creates communities, users, memberships, dues; demo data; provision_demo_admin (S-19 D18 to D21)")
  }

  Rel(page, main, "HTTP JSON")
  Rel(main, auth, "1. who is calling")
  Rel(main, access, "2. may they see it")
  Rel(main, models, "3. is the body valid")
  Rel(main, payments, "payment routes")
  Rel(main, dbm, "queries")
  Rel(main, events, "after a status change")
  Rel(payments, processorc, "charge")
  Rel(processorc, processor, "charge", "fake or test mode")
  Rel(payments, dbm, "claim, finish")
  Rel(access, dbm, "membership queries")
  Rel(dbm, db, "SQL", "psycopg 3")
  Rel(seed, dbm, "inserts")
```

## Page components (`web/src/`)

```mermaid
flowchart TD
  main["main.jsx"] --> App["App.jsx<br/>user selector (X-User-Id), one section per membership"]
  App --> Req["panels/RequestsPanel.jsx<br/>resident: submit, list, look up, reopen, history"]
  App --> MReq["panels/ManagerRequestsPanel.jsx<br/>manager: community requests, Start work, Mark resolved"]
  App --> Pay["panels/SchedulePanel.jsx, PaymentsPanel.jsx,<br/>ManagerPanel.jsx: schedule, history, manual payment, demo run"]
  App --> Estate["panels/EstatePanel.jsx (S-19)<br/>admin: Estate overview, summary cards,<br/>Recharts bar + line charts (loaded on demand),<br/>a text table for every chart; shown when the user holds admin"]
  Req --> Data["api/data.js<br/>the only network module"]
  MReq --> Data
  Pay --> Data
  Estate --> Data
  Data -- "fetch, JSON" --> API[("API :8000")]
```

## Request check order (every route)

1. `auth.current_user`: unknown or missing `X-User-Id` → `401`.
2. Path ids and access (`access.py`): bad id, missing record or no permission → the same `404`.
3. Body (`models.py`, inside a dependency that depends on step 2) → `422` with the exact message.
4. State rules (under a row lock where it matters) → `409` with the exact message.
5. Otherwise the success status (`200` or `201`) and a typed response model.
