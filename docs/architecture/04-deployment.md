# 4. Deployment and build artifacts

**Level:** C4 deployment. **Sources:** `docker-compose.yml`, `db/liquibase.Dockerfile`,
`Makefile`, `.env.example`, `.gitignore`, `vite.config.js`, `scripts/`.

Today CommunityConnect runs on one developer machine. There is no production deployment yet;
production rules already decided are listed at the end.

```mermaid
C4Deployment
  title CommunityConnect: local deployment (make run)

  Deployment_Node(laptop, "Developer machine", "macOS, Linux or Windows with WSL") {
    Deployment_Node(venv, "Python 3.12 virtual environment", ".venv/") {
      Container(api, "API and page host", "uvicorn app.main:app, :8000", "Serves /app/ from web/dist and the JSON API")
    }
    Deployment_Node(node, "Node 22 / 24", "node_modules/") {
      Container(vite, "Vite build", "npm run build", "web/ into web/dist")
      Container(allure, "Allure 3", "npx allure", "allure-results/ into allure-report/")
    }
    Deployment_Node(docker, "Docker Engine with Compose v2", "docker-compose.yml") {
      ContainerDb(db, "db", "postgres:16, host port 5432 (COMMUNITYCONNECT_DB_PORT)", "Volume pgdata; databases communityconnect and communityconnect_test")
      Container(liquibase, "liquibase", "profile tools; built from db/liquibase.Dockerfile", "make migrate")
      Container(adminer, "adminer", "profile tools; 127.0.0.1:8081", "Browse data and views")
    }
  }

  Rel(vite, api, "web/dist is served by")
  Rel(api, db, "psycopg 3", "localhost:5432")
  Rel(liquibase, db, "JDBC", "db:5432 inside Compose")
  Rel(adminer, db, "PostgreSQL protocol", "db:5432 inside Compose")
```

## Artifacts

| Artifact | Built by | Source | In git? |
|---|---|---|---|
| `web/dist/` | `npm run build` (part of `make run`) | `web/` | No |
| `db/changelog/` (schema) | written by hand, reviewed | ADR 0010 | Yes |
| Liquibase image | `docker compose build liquibase` | `db/liquibase.Dockerfile` (pgJDBC checksum-pinned) | Dockerfile only |
| `docs/openapi.json` | `make openapi` | `scripts/export_openapi.py` | Yes |
| `allure-report/` | `make report` | `allure-results/` from pytest and Vitest | No |
| `coverage/`, `.coverage` | `make test` | pytest-cov, Vitest v8 | No |
| Demo data | `make demo-data` | `scripts/load_demo_data.py` through `app/seed.py` | No (in the database) |
| Dependencies | `make install` | `requirements.txt`, `package.json` + `package-lock.json` (exact versions) | Yes |

## Settings (environment, read from `.env` by `make run`, `make dev`, `make demo-data`)

| Variable | Default | Meaning |
|---|---|---|
| `COMMUNITYCONNECT_DATABASE_URL` | `postgresql://postgres:postgres@localhost:5432/communityconnect` | App database |
| `COMMUNITYCONNECT_TEST_DATABASE_URL` | `…/communityconnect_test` | Test database (tests never read `.env`) |
| `COMMUNITYCONNECT_DB_SCHEMA` | `public` | Schema the app (and Liquibase) uses, for example `demo` |
| `COMMUNITYCONNECT_DB_PORT` | `5432` | Host port of the Docker database |
| `COMMUNITYCONNECT_PROCESSOR` | `stripe_test` | `fake` or `stripe_test`; anything else stops the start |
| `COMMUNITYCONNECT_FAKE_DECLINED_TOKENS` | `pm_card_chargeDeclined` | Tokens the fake processor declines |
| `COMMUNITYCONNECT_DEMO_MODE` | off | `true` registers `POST /payment-runs` (demo only) |

## Production rules already decided (not yet deployed)

- Production refuses `DEMO_MODE` and header (`X-User-Id`) sign-in (decision of 2026-12-08).
- Developer tools (Liquibase is run as a release step, never by the app; Adminer, Mailpit, Allure)
  are never exposed in production.
- Payments stay in Stripe test mode; no real payment processing is authorized.
