# 2. Containers: the running pieces

**Level:** C4 level 2 (containers). **Sources:** `docker-compose.yml`, `Makefile`,
`vite.config.js`, `app/main.py`, `docs/adr/0005-react-vite-page-served-by-fastapi.md`,
`docs/adr/0010-liquibase-owns-the-schema.md`, `allurerc.mjs`.

```mermaid
C4Container
  title CommunityConnect: containers

  Person(user, "Any user", "Resident, manager, board member or admin")
  Person(dev, "Developer or grader", "Runs the app, the tests and the tools locally")

  System_Boundary(cc, "CommunityConnect") {
    Container(page, "Page", "React 19, Vite 8", "web/ built into web/dist; every network call goes through web/src/api/data.js")
    Container(api, "API", "Python 3.12, FastAPI, uvicorn :8000", "app/: JSON API; also serves the built page at /app/")
    ContainerDb(db, "Database", "PostgreSQL 16 (Docker)", "communityconnect (app data, volume pgdata); communityconnect_test (one schema per test)")
  }

  System_Boundary(tools, "Developer tools (never in production)") {
    Container(liquibase, "Liquibase", "liquibase/liquibase 5.0.4 + pgJDBC (Docker, profile tools)", "Applies db/changelog to a database: make migrate")
    Container(adminer, "Adminer", "adminer 6.3.1 (Docker, profile tools, 127.0.0.1:8081)", "Browse tables and the read-only sample-data views")
    Container(allure, "Allure 3", "npm allure CLI", "One HTML report for backend and page tests: make report")
    Container(mailpit, "Mailpit", "axllent/mailpit (planned, S-12)", "Catches outgoing email; inbox on :8025")
  }

  System_Ext(processor, "Payment processor", "FakeProcessor or Stripe test mode")

  Rel(user, page, "Uses", "browser, http://localhost:8000/app/")
  Rel(page, api, "Calls", "JSON over HTTP, X-User-Id header")
  Rel(api, db, "Reads and writes", "psycopg 3, SQL with %s placeholders")
  Rel(api, processor, "Charges", "processor.charge")
  Rel(api, mailpit, "Sends email", "SMTP :1025, planned")
  Rel(liquibase, db, "Migrates", "JDBC")
  Rel(adminer, db, "Browses", "PostgreSQL protocol")
  Rel(dev, adminer, "Opens", "http://localhost:8081")
  Rel(dev, allure, "Builds and opens the report")
```

## The containers

| Container | Where it lives | How it starts | Notes |
|---|---|---|---|
| Page | `web/` | `make run` builds it into `web/dist` | In development `npm run dev` (Vite) proxies the API paths to :8000, so no CORS |
| API | `app/` | `make run` (uvicorn) | Creates no tables of its own: it applies the same changelog SQL as Liquibase (ADR 0010) |
| Database | Docker service `db` | `make db` | `db/init/01-test-database.sql` creates `communityconnect_test` on first start |
| Liquibase | Docker service `liquibase` | `make migrate`, `make migrate-status` | The changelog in `db/changelog/` is the single source of the schema |
| Adminer | Docker service `adminer` | `docker compose --profile tools up -d adminer` | Bound to 127.0.0.1 only; see `docs/sample-data.md` |
| Allure | `node_modules` | `make report`, `make report-open` | Results in `allure-results/`, report in `allure-report/` (both git-ignored) |
| Mailpit | planned | planned (S-12) | Decided by Gustavo Abreu, 2026-12-08 |
