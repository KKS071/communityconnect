# Production v1: handover plan (for the next coding agent)

**Written:** 2026-12-08 by Claude Code (Claude Opus 5.5), at Gustavo Abreu's request, so another
agent (for example ChatGPT Codex) can continue if this session stops. **Branch:**
`feat/production-v1`. **Last commit when written:** the commit that adds this file (after
`ac4c782`). Nothing on this branch is pushed: a human pushes.

Read in this order before doing anything:
1. `AGENTS.md` (standing rules; Codex loads it automatically). `CLAUDE.md` adds the patch workflow.
2. This file.
3. `docs/proposals/production-v1/README.md` (the P0 proposals, the decisions made, the open ones).
4. `LEDGER.md`, the last five entries (how each commit is recorded).

## 1. Rules that are easy to break

- **Show a plan and wait** for a team member before editing (AGENTS.md workflow rule 1). Gustavo
  Abreu has asked for all stages below to be carried through; still state the plan per task.
- **One task per commit.** Every commit has a `LEDGER.md` entry (fields: artifact, tool, prompts,
  review, checks, evidence, risk) and a prompt file `prompts/<n>-PROD-<Title>.md` quoting the human
  prompt verbatim. Never invent a human review: write "has not reviewed" when that is true.
- **Patch workflow.** Changes are prepared in the git-ignored `agent-patches/.work/<folder>/a|b/`,
  saved as `agent-patches/AGENT-<n>-PROD-<name>.patch` (unified diff, never overwrite an existing
  patch), then applied and committed. Work inside the repository; `/tmp` triggers permission
  prompts.
- **Contract rule.** Design doc (`docs/design/<story>.md`), then `docs/backend-design.md`, then
  backlog ACs, then tests (written first, by the `test-writer` role, from the docs only, never from
  code), then code. Each step is its own commit.
- **Never change:** `tests/acceptance/`, `tests/api/` (locked at tag `final-tests-locked`),
  `tests/conftest.py`, `tests/__init__.py`, `pytest.ini`, `AGENTS.md`, `CLAUDE.md`, `.claude/`. Never
  change a test's expected value without a human's approval.
- **Leave out of every commit** the user's local edits to `.claude/settings.json` and the line
  `.claude/settings.json` in `.gitignore` (stage `.gitignore` hunks selectively).
- No real payments (Stripe test mode only), no keys or `.env` in git, no new dependency without
  asking, never push, merge or tag.
- Named settings live only in `app/settings.py`.

## 2. Numbering (next free values)

| Series | Next |
|---|---|
| LEDGER entry | **Entry 131** (Entry 130 is this handover) |
| Prompt file | **141** (`prompts/141-PROD-…`) |
| Patch | **AGENT-129** |
| Acceptance criterion | AC-46 to AC-49 are free; AC-50 to AC-59 are taken by S-9, S-12, NFR-2 proposals; use **AC-60+** for new stories after that |
| Invariant | INV-18..24, 30..51 and 60..76 are taken; use **INV-77+** |
| ADR | 0007 to 0009 are drafted in `docs/proposals/production-v1/`; the next new ADR is **0010** |

## 3. Environment (as used on the developer's Intel Mac)

- Python 3.12 venv in `.venv/`; run tests with `.venv/bin/python -m pytest`.
- PostgreSQL 16 in Docker (`docker compose up -d db`, container `communityconnect-db-1`, port 5432,
  databases `communityconnect` and `communityconnect_test`). A leftover PostgreSQL 18 with
  `pgagent` may also run on the host; it can drop connections during long runs.
- Node from `/usr/local/opt/node@22/bin` (prepend it to `PATH`); `npm test`, `npm run coverage`,
  `npm run build` at the repository root (the page lives in `web/`).
- The full backend suite takes about 17 minutes (1028 tests at `965d1a0`). Run it in the
  background and save output under `agent-patches/.work/runs/`.
- `make run` serves the API and page on http://localhost:8000 (page at `/app/`); demo mode needs
  `COMMUNITYCONNECT_DEMO_MODE=true`, `COMMUNITYCONNECT_PROCESSOR=fake`.

## 4. Done on this branch

| Commit | What | Ledger |
|---|---|---|
| `6967577` | AC-1 date on request rows; community titles on member sections | 120 |
| `36f6dca` | P0 design proposals (`docs/proposals/production-v1/`) | 121 |
| `0284227`, `832312a` | S-2 design accepted into `docs/design/S-2.md`, contract, backlog AC-39..43 | 122, 124 |
| `03a6ea3` | Personas and user journeys | 123 |
| `1faf4c8` | S-2 tests first (138 failed before code) | 125 |
| `965d1a0` | S-2 backend: 5 routes, `request_status_changes`, row lock, S-12 hook (full suite 1028 passed) | 126 |
| `dea60d7` | S-2 page: manager list, reopen, status history (81 page tests, 99.33% lines) | 127 |
| `21418c4` | Second-round decisions recorded (see §5) | 128 |
| `ac4c782` | Allure 3 reports: `make report`, `make report-open` | 129 |

## 5. Decisions already made by Gustavo Abreu (do not re-ask)

- Sign-in: email magic link (ADR 0008 draft), invite-only, TOTP for managers and board. Header
  `X-User-Id` sign-in stays the default outside production; production refuses header mode and
  `DEMO_MODE`. Demo mode offers pre-filled sample accounts, **one click, no password**.
- S-9 (owner and tenant): accepted as proposed (new `tenant` role; memberships get start/end dates).
- Card fee: follow DD-9, credit cards only; AC-38 must be reworded by a human; fee stays off until
  the legal check. ACH charging behind `ACH_CHARGING_ENABLED`, default off.
- Email in development: **Mailpit** (`axllent/mailpit`, SMTP 1025, inbox http://localhost:8025)
  through `smtplib`; no new Python dependency.
- Stripe: test mode only, hosted forms (ADR 0009 draft).
- Allure 3 (Node, no Java): done.
- **Liquibase:** run from the official `liquibase/liquibase` Docker image (no Java on the host);
  formatted-SQL changelogs under `db/changelog/` are the single source of the schema.
- **Sample data views:** read-only SQL views, **Adminer** in docker-compose (dev only, port 8081),
  and a docs page of ready-to-run queries.
- **Admin estate dashboard:** a new story, admin only, computed live from the database; uses the
  **Recharts** npm dependency (approved).
- **Diagrams:** Mermaid with C4 in a new `docs/architecture/` folder; `docs/architecture.md`
  becomes the index; keep `docs/architecture.svg`.
- **README:** Gustavo Abreu authorized, for this task only, the agent to rewrite `README.md` and
  commit it (it replaces the pending patches AGENT-77 and AGENT-104).

## 6. Remaining tasks, in order

Each task: plan, then patch, then checks, then commit with ledger entry and prompt. "Check" is
what must pass before the commit.

### T1. Liquibase migrations (architecture change)

1. **ADR 0010 "Liquibase owns the schema"** in `docs/adr/`, plus amendments: S-1 D16 (tables no
   longer created ad hoc at start-up), `docs/backend-design.md` §1 (schema source) and §6
   (settings). Commit docs first.
2. **Changelogs:** `db/changelog/db.changelog-master.yaml` including formatted-SQL files
   `db/changelog/sql/001-baseline.sql` (today's tables: exactly the DDL in `app/db.py` lines
   ~16–80 plus the `ALTER TABLE … ADD COLUMN` lines in `init_db`), `002-sample-data-views.sql`.
   Use `--liquibase formatted sql` with `--changeset <author>:<id>` and rollback statements.
3. **Constraint you must respect:** `tests/conftest.py` is locked and gives each test a fresh
   schema, then the app's start-up (`db.init_db()`) creates the tables there. So `init_db()` must
   keep working for tests: make it **apply the same changelog SQL files in order** (read each
   `--changeset` block, execute it in the current schema), instead of its own inline DDL. Real
   Liquibase applies the same files to the dev/demo/production databases.
4. **docker-compose:** add a `liquibase` service (image `liquibase/liquibase`, pinned tag, profile
   `tools`, mounts `db/changelog`, `--url=jdbc:postgresql://db:5432/communityconnect`,
   `--default-schema-name` from `COMMUNITYCONNECT_DB_SCHEMA`). Make targets `make migrate`,
   `make migrate-status`.
5. **Check:** a new test (`tests/test_migrations.py`) that the changelog-applied schema equals the
   expected tables and columns; the full backend suite passes; `make migrate` on a fresh database
   succeeds (record output).
6. Ask before: Liquibase image tag choice is a new dependency only in docker-compose (approved
   in principle by the Liquibase decision).

### T2. Sample-data views and Adminer

1. Changeset `002-sample-data-views.sql`: read-only views `v_people_and_roles` (user, community,
   role, unit), `v_requests_by_community` (community, unit, category, status, created_at, last
   change), `v_payments_by_month` (community, unit, billing month, method, status, amount). No
   tokens or secrets in any view (INV-8).
2. `docker-compose.yml`: `adminer` service (image `adminer`, pinned tag, port 8081, profile
   `tools`); must not run in production.
3. `docs/sample-data.md`: who the demo users are (from `scripts/load_demo_data.py` /
   `app/seed.py`), how to open Adminer (server `db`, user/password `postgres`, database
   `communityconnect`, schema `demo`), and ready-to-run `psql` queries for each view.
4. **Check:** test that each view exists and returns the seeded rows; full suite passes.

### T3. Admin estate dashboard (new story, tests first)

1. **Design** `docs/design/S-19.md` (S-19 is the next free story ID: the review's stories go up to
   S-18): the admin (management-company `admin` role) sees, across every community they
   administer: communities served (count, names), units and residents per community, work orders
   (requests) by status and by age, money raised = sum of `payments.amount_cents` with status
   `Paid` (the status string in `app/payments.py`) by month and by community.
   Everyone else gets 404 `{"detail": "Not found"}` (S-1 R2); board members stay excluded
   (S-6 OQ4). Data is computed live from the database (persistent by construction).
2. **Contract:** `GET /admin/estate-summary` → `EstateSummaryOut`; add to
   `docs/backend-design.md` §2 (new INV-77+), §4, §5; backlog ACs AC-60+ with Given/When/Then.
3. **Tests first** (`tests/test_estate_summary.py`), then `app/access.py`
   (`require_admin_anywhere`), `app/db.py` (aggregate queries, `%s` placeholders only),
   `app/models.py`, `app/main.py`; `tests/test_export_openapi.py` route list updated as a contract
   change.
4. **Page:** install `recharts` (exact version, approved), `web/src/api/data.js`
   `getEstateSummary`, new `web/src/panels/EstatePanel.jsx` (bar chart of requests by status per
   community, line chart of money raised by month, a table of communities), shown only for admins;
   charts need text alternatives (a table or `aria-label`). Page tests via `web/src/test/fakeApi.js`.
5. **Check:** full backend suite; `npm run coverage` (80% gate); `npm run build`.

### T4. Mermaid / C4 diagrams (`docs/architecture/`)

Files, each with a short text explanation and its sources:
- `01-context.md`: C4 context (`C4Context`): residents, tenants, managers, board, admin; the
  system; external systems (email provider/Mailpit, Stripe test mode, scheduler). Boundaries.
- `02-containers.md`: C4 containers: React page (`web/`), FastAPI API (`app/`), PostgreSQL,
  Liquibase, Adminer (dev), Mailpit (dev), Allure (dev).
- `03-components.md`: API components: `auth.py`, `access.py`, `models.py`, `main.py` routes,
  `payments.py`, `processor.py`, `db.py`, `events.py`, `settings.py`, `clock.py`.
- `04-deployment.md`: deployment and artifacts: docker-compose services and ports, `web/dist`
  served at `/app/`, `docs/openapi.json`, `allure-report/`, the changelogs; dev vs production.
- `05-sequences.md`: `sequenceDiagram` for submit request, manager status change (row lock,
  history, S-12 hook), scheduled payment run (claim before charge, ADR 0003), manual payment.
- `06-data-model.md`: `erDiagram` of all tables.
- `07-constraints.md`: invariants INV-1..n mapped to where enforced; settings; non-goals.
Check: every diagram renders on GitHub (Mermaid C4 syntax is experimental: keep it simple) and
every table and route named exists in the code.

### T5. Cold-reader README and setup check

1. `scripts/check_setup.sh` (new; read-only): prints PASS or FAIL with the fix for each
   prerequisite: `git`, Python ≥ 3.11 (3.12 recommended), Docker running with Compose v2, Node 22
   (or 24) and npm, `make`, free ports 5432, 8000, 8025, 8081; then, after install, that `.venv`
   imports `app`, `node_modules` exists, the database answers, migrations are applied.
2. `README.md` rewrite: one screen to a running app. Sections: what it is; prerequisites table
   with install links and the check command; 5 numbered steps (`git clone`, `make check`,
   `make install`, `make run` and `make demo-data`, open http://localhost:8000/app/); how to
   verify (`make check`, `make test`, `make report`); where to look (Adminer, Mailpit, Allure,
   `/docs`); troubleshooting (port 5432 taken, Intel Mac Rust for mutmut, rolldown binding);
   links to `docs/architecture/`. Add `make check` to the Makefile.
3. **Check:** follow the README on a fresh clone exactly as written (human), record the output.

### T6. Then the remaining P0 stories (from the proposals)

In this order, each: accept the proposal into `docs/` (design, `backend-design.md`, backlog), then
tests first, then code, then page:
1. **NFR-2 + S-9** (authorization, owner/tenant model).
2. **S-12** (request notifications; outbox table; Mailpit service in docker-compose; the
   `app/events.py` hook already exists as a no-op).
3. **NFR-1** (magic link, sessions, TOTP, one-click demo accounts; header mode default outside
   production). Note `tests/characterization` pins `web/src/api/data.js`: moving the page to
   cookie sessions needs a human-approved update.
Then the P1 proposals: S-3, S-16, NFR-4, NFR-5, S-6 finish / NFR-3 (Stripe test mode).

## 7. Open items owned by humans

- Push the branch and open a PR (never the agent).
- The 5d screenshots, the fresh-clone run, the team's parts of `FINAL.md`, the report and slides.
- DD-9 legal check; reword AC-38; Kundan Singh to confirm DD-5 (`REOPEN_WINDOW_DAYS = 7`).
- Production email provider choice. Stop the host PostgreSQL 18 `pgagent`.
- The S-2 page has no follow-up button yet (AC-42 is tested through `data.followUpRequest`).
- `npm audit`: 6 moderate advisories in dev-only `glob`/`minimatch` via the Allure CLI.
