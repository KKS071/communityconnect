# Inspect the sample data (production v1 T2)

This page defines the T2 view contract and the local inspection workflow. The contract was
approved for implementation by Gustavo Abreu on 2026-12-08; implementation follows the
separate documentation and tests-first commits. These are database inspection tools for
development/demo use, not API endpoints or authorization boundaries.

## View contract

The views live in the selected `COMMUNITYCONNECT_DB_SCHEMA` (`demo` in this guide), use live
base-table data, and expose no tokens, processor IDs, idempotency keys or other secrets.
All three are joined, non-updatable PostgreSQL views: INSERT, UPDATE and DELETE through a
view are rejected. They do not make the base tables read-only. The local `postgres` login in
Adminer has administrative access to those tables. Do not deploy Adminer to production.
Queries need their own ORDER BY; view rows have no guaranteed order.

| View | Exact columns, in order | Row meaning |
|---|---|---|
| `v_people_and_roles` | `user_id BIGINT`, `community_id BIGINT`, `community_name TEXT`, `role TEXT`, `unit_id BIGINT`, `unit_label TEXT` | One row per membership; also retain a user without membership with null community, role and unit. Keep managers and board members with null units. |
| `v_requests_by_community` | `request_id BIGINT`, `community_id BIGINT`, `community_name TEXT`, `unit_id BIGINT`, `unit_label TEXT`, `category TEXT`, `status TEXT`, `created_at TEXT`, `last_changed_at TEXT` | One row per request. `last_changed_at` is the `changed_at` of the history row with the greatest ID for that request; fall back to request `created_at` when no history exists. Timestamps use the existing UTC format. |
| `v_payments_by_month` | `payment_id BIGINT`, `community_id BIGINT`, `community_name TEXT`, `unit_id BIGINT`, `unit_label TEXT`, `billing_month TEXT`, `method TEXT`, `status TEXT`, `amount_cents BIGINT`, `attempt INTEGER` | One row per payment attempt, not a monthly aggregate. Preserve Paid, Failed and Pending amounts and attempts; monthly totals require an explicit grouped query. |

`db/changelog/sql/002-sample-data-views.sql` defines the views after the unchanged baseline.
Use repeatable CREATE OR REPLACE VIEW statements so `init_db()` can initialize test schemas
and preserve data on repeated calls. Include explicit DROP VIEW rollback statements. Real
Liquibase records the changeset; the compatibility initializer executes the same forward SQL
(ADR 0010). No new tables, API fields or runtime settings are introduced.

## Start the demo and Adminer

From the repository root, after `make install`:

1. If `.env` does not exist, copy `.env.example` to `.env`. Edit the existing file rather than
   overwrite it. Set `COMMUNITYCONNECT_DB_SCHEMA=demo`, `COMMUNITYCONNECT_PROCESSOR=fake`
   and `COMMUNITYCONNECT_DEMO_MODE=true`. Keep the local database URL/port consistent with
   Docker Compose. Never commit `.env`.
2. Start the database and provision the schema:

   ```sh
   make db
   docker compose exec -T db psql -U postgres -d communityconnect -v ON_ERROR_STOP=1 -c 'CREATE SCHEMA IF NOT EXISTS demo;'
   make migrate
   make migrate-status
   ```

3. Load an **empty** demo schema, then start the app and Adminer:

   ```sh
   make demo-data
   docker compose --profile tools up -d adminer
   make run
   ```

   `make run` stays in the foreground. The loader refuses an already populated schema and
   adds nothing on that second run; inspect the existing demo instead of deleting its data.
4. Open the app at http://localhost:8000/app/ and Adminer at http://localhost:8081.
   Adminer is pinned to `adminer:6.3.1-standalone`, profile `tools`, with loopback-only host
   binding `127.0.0.1:8081:8080` and default server `db`. A normal `docker compose up -d`
   does not start it. Keep the tools profile out of production deployment.

In Adminer's login form choose **PostgreSQL**, server **db**, username **postgres**, password
**postgres**, and database **communityconnect** (local placeholders only). After login select
schema **demo**. `db` resolves inside Compose; a host PostgreSQL client instead uses localhost
and `COMMUNITYCONNECT_DB_PORT` (default 5432). Stop Adminer with `docker compose stop adminer`.

## Who and what is loaded

The source is `scripts/load_demo_data.py`, using `app/seed.py` and the API. The loader prints
the actual user IDs. R1, M1 and similar names below are demo aliases; they are not database
columns, email addresses or passwords. Do not assume fixed IDs. No ADMIN account is loaded.

| Alias | Role | Community | Unit |
|---|---|---|---|
| R1 | resident | Mountain Ridge | 12 |
| R3 | resident | Mountain Ridge | 20 |
| R5 | resident | Mountain Ridge | 14 |
| R2 | resident | Pine Hollow | 3 |
| R4 | resident | Elm Court | 5 |
| M1 | manager | Mountain Ridge and Pine Hollow (two memberships) | none |
| M2 | manager | Elm Court | none |
| B1 | board_member | Mountain Ridge | none |

A successful load creates 3 communities, 5 units, 8 users, 9 memberships, 2 requests and
3 schedules. Both requests belong to R1 in Mountain Ridge unit 12: the kitchen leak is
In progress with one history row; the gate-keypad request is Open without history.
Mountain Ridge's sample monthly dues are 18,500 cents. R1 and R3 have debit schedules;
R5 has an ACH schedule. Payment tokens are intentionally excluded from the inspection views.

**The loader creates zero payments.** The payment view and its monthly totals are initially
empty. To demonstrate payment results, use the app's existing demo payment-run/manual-payment
flows with the fake processor. T2 tests use dedicated Paid, Failed and Pending fixtures;
they do not change the demo loader or process real money. A Paid-only total represents money
recorded as paid; summing all attempts would also include unsuccessful attempts.

## Ready-to-run queries

These commands run psql in the existing database container, so no host psql installation is
needed. The same SELECT statements can be pasted into Adminer's SQL command screen. Replace
`demo` if you deliberately configured a different schema.

### People and roles

```sh
docker compose exec -T db psql -U postgres -d communityconnect -v ON_ERROR_STOP=1 <<'SQL'
SELECT user_id, community_name, role, unit_label
FROM demo.v_people_and_roles
ORDER BY community_name, role, user_id;
SQL
```

### Requests and last status change

```sh
docker compose exec -T db psql -U postgres -d communityconnect -v ON_ERROR_STOP=1 <<'SQL'
SELECT request_id, community_name, unit_label, category, status, created_at, last_changed_at
FROM demo.v_requests_by_community
ORDER BY community_name, created_at, request_id;
SQL
```

### Payment attempts by month

```sh
docker compose exec -T db psql -U postgres -d communityconnect -v ON_ERROR_STOP=1 <<'SQL'
SELECT payment_id, community_name, unit_label, billing_month, method, status, amount_cents, attempt
FROM demo.v_payments_by_month
ORDER BY billing_month, community_name, unit_label, attempt, payment_id;
SQL
```

### Monthly money recorded as Paid

```sh
docker compose exec -T db psql -U postgres -d communityconnect -v ON_ERROR_STOP=1 <<'SQL'
SELECT community_id, community_name, billing_month,
       SUM(amount_cents) AS paid_cents,
       SUM(amount_cents) / 100.0 AS paid_amount
FROM demo.v_payments_by_month
WHERE status = 'Paid'
GROUP BY community_id, community_name, billing_month
ORDER BY billing_month, community_name, community_id;
SQL
```

## Checks and sources

T2 validation covers view columns and seeded rows, last-change ordering, null units,
read-only behavior, secret exclusion and repeated initialization; real Liquibase fresh and
repeat migrations; Adminer HTTP/login connectivity; and the full backend suite. Tests inspect
base tables separately from view columns so the original table contract remains unchanged.

Sources: ADR 0010; `docs/backend-design.md` §1; production v1 handover T2;
`scripts/load_demo_data.py`; `app/seed.py`; the committed baseline changelog.

## Optional T3 estate admin (implementation follows S-19)

The ordinary loader above still creates exactly eight users and no admin. To exercise the
estate dashboard, after loading the standard demo and configuring .env for demo mode with
the fake processor, explicitly provision its optional admin:

```sh
set -a
. ./.env
set +a
.venv/bin/python scripts/add_demo_admin.py
```

The command prints `ADMIN user_id=9`, grants admin in Mountain Ridge and Pine Hollow only,
and is idempotent for that standard layout. The page's ADMIN choice uses ID 9. Elm Court is
excluded from its estate. No existing users, memberships, payments or IDs are overwritten;
the eight-user loader is unchanged. The optional state has nine users and eleven memberships.
A schema whose original IDs, memberships, community/unit layout or users identity sequence
no longer matches the standard demo is refused with `Unsupported demo layout`; do not reset
or delete it to force this command. It also refuses without demo mode and fake processor.
See S-19 §6 for the exact checks. This is local demo provisioning, not production sign-in.

Select ADMIN in the page to see one Estate overview. The existing sample requests appear,
but money starts at zero because the loader creates no payments. Use the existing manager
fake/demo manual-payment or payment-run flow, then ADMIN's Refresh, to observe recorded Paid
money. No real payment processing is authorized. The page reports the current server as_of;
status-age groups come from API bounds rather than a browser clock.
