# CommunityConnect architecture (final milestone)

**Status:** draft prepared by Claude Code (AGENT-30) for team review. The architecture lead
(Sandeep Garg) owns it. See `docs/backend-design.md` for the data model, invariants and API
contract, and `docs/adr/` for the decisions.

## Diagrams for production v1 (`docs/architecture/`)

Mermaid diagrams, rendered by GitHub, with C4 levels where they fit. Each page names its sources;
`docs/backend-design.md` stays the contract and wins if they differ.

| Page | Shows |
|---|---|
| [1. System context](architecture/01-context.md) | Users, the system boundary and external systems (C4 level 1) |
| [2. Containers](architecture/02-containers.md) | Page, API, database and the developer tools (C4 level 2) |
| [3. Components](architecture/03-components.md) | The API modules, the page panels and the request check order (C4 level 3) |
| [4. Deployment and artifacts](architecture/04-deployment.md) | Docker Compose services, ports, build outputs and settings |
| [5. Main flows](architecture/05-sequences.md) | Submit a request, change its status, the payment run, a manual payment, the estate summary |
| [6. Data model](architecture/06-data-model.md) | Every table and the read-only sample-data views |
| [7. Constraints](architecture/07-constraints.md) | Technical constraints, invariants by area, non-goals |

## Diagram (final milestone)

The diagram below is the final-milestone view, updated to the system as built at `v1.0`. The pages
above are current and also cover what was added after `v1.0`.

![CommunityConnect architecture](architecture.svg)

The image is `docs/architecture.svg`. Here is the same structure in Mermaid, which GitHub renders.
Dotted arrows are paths used only in development or setup: the Vite proxy and the demo-data loader.

```mermaid
flowchart LR
  subgraph Browser
    P["React page (web/, served at /app/)<br/>user selector → X-User-Id<br/>web/src/api/data.js"]
  end
  V["Vite dev server<br/>(dev only, proxy)"]
  subgraph API["FastAPI app (app/main.py, uvicorn :8000)"]
    A["auth.py → 401"] --> M["access.py → 404<br/>models.py (typed bodies)"]
    M --> R["routes: requests, schedules,<br/>payments, payment-runs (demo mode), manual-payments"]
    R --> PAY["payments.py"]
    R --> DB["db.py (SQL, unit-row locks)"]
    PAY --> DB
  end
  PR["processor.py<br/>FakeProcessor | StripeTestProcessor (placeholder)"]
  PG[("PostgreSQL 16 (Docker)<br/>communityconnect, volume pgdata<br/>communityconnect_test")]
  L["scripts/load_demo_data.py<br/>→ app/seed.py"]
  T["pytest + TestClient<br/>tests/acceptance, tests/api"]
  P -- "HTTP JSON" --> R
  P -. dev .-> V -. proxy .-> R
  PAY -- "charge(token, amount, key)" --> PR
  DB -- "psycopg" --> PG
  L -.-> DB
  T --> R
  T -- "schema per test" --> PG
```

`POST /payment-runs` exists only when `DEMO_MODE` is on (S-6 D36); the manual-payment endpoint is
S-6 D37.

**Parts:**
- **Browser page** (S-1 FA-1, ADR 0005): a React app built with Vite, served by the same FastAPI
  app under `/app/` once `web/dist` has been built (`make run` builds it). All network calls go through one data module, `web/src/api/data.js`. A user
  selector chooses the caller (no real sign-in, S-1 D1).
- **API** (`app/`):
  - `auth.py` identifies the caller (401).
  - `access.py` decides roles and returns 404 for anything hidden.
  - `models.py` (FA-3, ADR 0004) validates bodies.
  - `payments.py` holds the payment run and manual payments.
  - `db.py` holds the SQL and the unit-row locks.
  - `seed.py` creates communities, users and dues.
- **Payment processor:** `FakeProcessor` in tests and the demo. `StripeTestProcessor` is a
  placeholder that never charges. No real payments are processed.
- **Database:** PostgreSQL 16 in Docker Compose. App data lives in the `pgdata` volume, so it
  survives a backend restart. Tests use `communityconnect_test`, with a new schema per test.

## One request, end to end (S-1, AC-1: submit a maintenance request)

1. Resident R1 picks their name in the page's user selector, fills in category "Plumbing" and
   description "Kitchen sink leaks", and clicks Submit.
2. Picking the name calls `setCurrentUser(userId)` in `web/src/api/data.js`; Submit calls
   `submitRequest(communityId, {category, description})` in the same module. That sends `POST /communities/{id}/requests` with header
   `X-User-Id: <R1's id>` and a JSON body (through the Vite proxy in development, or same-origin
   under `/app/` in production).
3. FastAPI calls `auth.current_user`, which checks the header against `users` (otherwise
   `401 "Unknown user"`).
4. The membership dependency calls `access.require_resident`, which checks R1's `resident` role in
   that community and finds their unit (otherwise `404 "Not found"`).
5. Only then is the body validated against the typed request model (otherwise `422` with the
   exact message). The description is trimmed, then checked: required, length, then category.
6. `app/main.py` inserts one row into `requests` with status `Open`, R1's unit, R1's user id and a
   UTC `created_at`. The connection commits and closes.
7. The API returns `201` with `RequestOut`. The page shows the new request at the top of R1's list,
   which it re-reads with `GET /communities/{id}/requests`.

Because the row is in the PostgreSQL volume, it is still there after the backend restarts and the
page reloads (handout 5d).

## Quality attributes

These are the three that matter most for CommunityConnect's users, as chosen by the team on
2026-12-07.

1. **Data integrity of payments.** A resident's dues must never be charged twice for a month, and
   a declined charge must be retried exactly as the rules say. Residents were burned by exactly
   this: a double payment took three weeks to refund (E-9). This is why the design has the unit
   lock and the partial unique index for one `Paid` per month (INV-9), idempotency keys (INV-10),
   never overwriting a completed payment (INV-13), and the single-run lock (INV-15).
2. **Privacy and isolation between residents and communities.** A resident must not see a
   neighbor's requests or another unit's payments. A property manager must not reach communities
   they do not manage. A hidden record must look exactly like a missing one, so its existence is
   not leaked (INV-1, INV-2, INV-16, INV-17). Residents share sensitive details (problems in their
   home, payment history), and managers serve several HOAs at once.
3. **Reproducibility.** Anyone (the instructor, a new teammate) must be able to get the same
   system and the same test results from a fresh clone with the README alone. Data must persist
   across restarts. This matters to the people who grade, maintain and extend the system, and it
   is what makes the evidence in `evidence/` trustworthy. Tools: pinned dependencies, one command
   per job, `.env.example`, Docker for the database, and a schema per test.

The ADRs in `docs/adr/` compare their options against these three attributes.
