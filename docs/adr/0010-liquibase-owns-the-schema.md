# ADR 0010: Liquibase owns the schema

**Status:** accepted for T1 documentation by Gustavo Abreu on 2026-12-08;
implementation pending. The Docker image tag still requires approval.

## Context

S-1 D16 currently creates tables and applies additive alterations in `app/db.py::init_db()`.
Persistent development, demo and production databases need ordered, reviewable migrations.
S-1 D18 and locked `tests/conftest.py` require initialization of a fresh schema for each test.
ADR 0001's PostgreSQL and psycopg decision remains in force; this decision supersedes its
consequence that schema changes are hand-written inline in `init_db()`.

## Decision

Use the official Liquibase Docker image with formatted-SQL changelogs as the single source
of schema DDL. No host Java installation or new Python dependency is needed.

- `db/changelog/db.changelog-master.yaml` includes SQL files in explicit order.
- `db/changelog/sql/001-baseline.sql` preserves the existing tables, columns, foreign keys,
  checks and indexes, including the additive alterations currently in `init_db()`.
- `db/changelog/sql/002-sample-data-views.sql` is reserved for T2's read-only views. View design
  and seeded-row tests belong to that task.
- SQL files start with `--liquibase formatted sql`; each changeset has a stable
  `--changeset <author>:<id>` and explicit rollback directives. Add later changesets rather
  than editing ones already applied. Rollbacks can destroy data and require a separate
  operational decision; this task does not authorize running them.
- Real Liquibase migrates development, demo and production databases before serving the app,
  maintaining its own change history and lock metadata. The baseline remains repeatable for
  databases initialized by the old startup DDL and must not remove their data.
- `init_db()` keeps the fresh-schema compatibility path required by the locked tests: create
  the selected schema if missing, read the same ordered files, and execute the forward SQL
  from each changeset block in that schema. Remove its independent inline table definitions.
  This runner neither executes rollback directives nor emulates Liquibase history, checksums
  or locks. It must preserve data on repeated initialization. Future changesets must remain
  compatible with this path; unsupported Liquibase constructs must not be silently ignored.
- The Compose service is named `liquibase`, is opt-in through profile `tools`, and mounts the
  changelog directory read-only. Pin the official image tag after human approval. Its JDBC
  URL targets `db:5432/communityconnect`; its default schema uses
  `COMMUNITYCONNECT_DB_SCHEMA` (default `public`), the same selection as the app. The operator
  provisions that schema before migration. `make migrate` applies the master;
  `make migrate-status` reports pending changesets. Production runs Liquibase as a deployment
  step with the production database configuration, not the local Compose credentials.

**Decided by:** Gustavo Abreu's Liquibase decision recorded in the production v1 handover,
with explicit approval to prepare, check, apply and commit this documentation plan on
2026-12-08. He has not reviewed the resulting text.

## Consequences and validation

Schema review has one SQL source shared by Liquibase and isolated test initialization.
The compatibility runner supports only the documented formatted-SQL subset; it is not proof
that Liquibase execution succeeds. Implementation checks must cover expected tables and
columns in `tests/test_migrations.py`, the full backend suite, and a real `make migrate` on
a fresh database with saved output. T2 separately checks view existence and seeded results.
No test, application code, Compose file, Make target or dependency is changed by this ADR.

References: S-1 D16 and D18; backend design §1 and §6; ADR 0001;
`docs/plans/production-v1-handover.md` T1–T2.
