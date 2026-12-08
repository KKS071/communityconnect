# CommunityConnect

A web portal for a property-management company that runs several homeowner associations (HOAs).
Residents submit maintenance requests and pay monthly dues; managers work each community's
request queue; an admin sees an overview of the whole estate. Each person has one account and
sees only what their role in each community allows.

CS 690 AI-Assisted Software Engineering, Fall 2026. Team: Gustavo Abreu (project lead),
Kundan Singh (requirements, quality and test lead), Sandeep Garg (architecture lead).

**No real money is ever charged.** Payments use a fake processor (or Stripe test mode).

---

## 1. What you need

Install these first. `make check` (step 2) tells you if anything is missing and how to fix it.

| Tool | Version | Get it | Check |
|---|---|---|---|
| Git | any recent | https://git-scm.com/downloads | `git --version` |
| Python | 3.11 or newer (3.12 recommended) | https://www.python.org/downloads/ · macOS: `brew install python@3.12` | `python3.12 --version` |
| Node.js and npm | 22 or 24 LTS | https://nodejs.org/ · macOS: `brew install node@22` | `node --version` |
| Docker with Compose v2 | Docker Desktop, running | https://www.docker.com/products/docker-desktop/ | `docker compose version` |
| make | any | macOS: `xcode-select --install` · Ubuntu: `sudo apt install make` | `make --version` |

- **Windows:** use WSL 2 (Ubuntu) and run every command inside it.
- **Free ports:** 5432 (database), 8000 (app), 8081 (Adminer, optional). If 5432 is taken by
  another PostgreSQL, see [Troubleshooting](#7-troubleshooting).
- **Disk and network:** about 2 GB for the Docker images and dependencies, downloaded once.

## 2. Get the code and check your machine

```bash
git clone https://github.com/KKS071/communityconnect.git
cd communityconnect
cp .env.example .env
make check
```

Every line in **Part 1** must say `PASS` (a `WARN` is fine). If one says `FAIL`, do what its
`fix:` line says and run `make check` again. **Part 2** shows `....` for the steps below that you
have not done yet; that is expected now.

## 3. Install, set up the database and load the demo data

```bash
make install         # Python virtual environment (.venv) and page dependencies (node_modules)
make setup-db        # start PostgreSQL in Docker, create the schema, apply the Liquibase migrations
make demo-data       # load the sample communities, people and requests (prints the users)
make demo-admin      # optional: add the ADMIN user for the estate overview
```

If `python3` on your machine is older than 3.11, run `make install PYTHON=python3.12` instead.
The first `make setup-db` builds the Liquibase image, which takes a minute or two.

## 4. Run it

```bash
make run
```

Wait for `Application startup complete`, then open **http://localhost:8000/app/**.
`make run` stays in the foreground; stop it with Ctrl+C. Your data stays in the Docker volume,
so it is still there the next time you run it.

**Try it:** pick a person in the user selector at the top.
- **R1** (resident, Mountain Ridge): submit a request, look one up, see its status history.
- **M1** (manager of Mountain Ridge and Pine Hollow): move requests to In progress and Resolved,
  record a manual payment, start a demo payment run.
- **ADMIN** (after `make demo-admin`): the Estate overview, with charts of requests and money paid.

There is no password: in local demo mode you choose who you are. Real sign-in is planned.

## 5. Check that everything works

```bash
make check     # every line PASS: prerequisites, .venv, node_modules, database, migrations, data, app
make test      # all backend tests (coverage at least 80%), then the page tests
make report    # the same tests, as one Allure report; open it with: make report-open
```

`make test` starts the database if needed and takes about 20 minutes, mostly the backend suite; each test uses its own schema in a separate test database, so your demo data is never
touched. When it ends, the last backend line says `passed` with no `failed`, and the page tests end
with `Tests  … passed`.

## 6. Where to look

| What | Where | How |
|---|---|---|
| The app | http://localhost:8000/app/ | `make run` |
| API reference (OpenAPI) | http://localhost:8000/docs | `make run`; the exported contract is `docs/openapi.json` |
| The data, in a browser | http://localhost:8081 | `docker compose --profile tools up -d adminer`; log in with System **PostgreSQL**, Server **db**, Username and Password **postgres**, Database **communityconnect**, then choose schema **demo** |
| Ready-made data queries | [docs/sample-data.md](docs/sample-data.md) | the people, requests and payments views |
| Test report | `allure-report/` | `make report`, then `make report-open` |
| Architecture diagrams | [docs/architecture/](docs/architecture/) | context, containers, components, deployment, flows, data model, constraints |

Other commands: `make dev` (API with auto-reload), `make migrate-status` (pending migrations),
`make openapi` (re-export the contract). The page can also run with hot reload: `make dev` in one
terminal, `npm run dev` in another, then open the address Vite prints.

## 7. Troubleshooting

| Problem | Fix |
|---|---|
| `make check` says port 5432 is in use | Another PostgreSQL is running. Stop it, or in `.env` set `COMMUNITYCONNECT_DB_PORT=5433` and change `5432` to `5433` in both database URLs, then `make setup-db` again |
| `Cannot connect to the Docker daemon` | Start Docker Desktop and wait until it says it is running |
| `make demo-data` says the schema is not empty | The demo is already loaded. Nothing to do; to start over, a person deletes the `pgdata` Docker volume deliberately |
| `make demo-admin` says `Unsupported demo layout` | It only works on the untouched standard demo, in demo mode with the fake processor (the defaults in `.env.example`) |
| `npm` error about a missing `@rolldown/binding-…` package | Run `npm ci` again with the Node version from step 1 |
| `make mutation` fails building `libcst` on an Intel Mac | Install Rust (https://rustup.rs) first; mutation testing is optional |
| The page shows "Not found" for a record | That is the privacy rule: anything you may not see looks missing |

## 8. How the project is organised

```
app/                 API (FastAPI, PostgreSQL through psycopg; no ORM)
web/                 the page (React + Vite), served by the API at /app/
db/changelog/        Liquibase migrations: the only definition of the database schema
tests/               backend tests; tests/acceptance and tests/api are locked
scripts/             demo data, setup check, OpenAPI export, review helpers
docs/                design docs, contract (backend-design.md), ADRs, architecture, plans
LEDGER.md, prompts/  how AI tools were used: every agent change and its prompt
evidence/            raw tool output kept as evidence
```

- **The API contract** is [docs/backend-design.md](docs/backend-design.md); stories are in
  [docs/design/](docs/design/), decisions in [docs/adr/](docs/adr/).
- **For AI coding tools and contributors:** [AGENTS.md](AGENTS.md) has the working rules.
- **Milestone history:** [MILESTONE2.md](MILESTONE2.md) and [FINAL.md](FINAL.md). Production v1
  work and what is left: [docs/plans/production-v1-handover.md](docs/plans/production-v1-handover.md).
