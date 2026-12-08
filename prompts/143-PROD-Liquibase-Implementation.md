# Prompt 143 — T1 Liquibase Implementation

Date: 2026-12-08. Tool: OpenAI Codex; read-only migration_impl_review code-reviewer.
Human: Gustavo Abreu. Tests-first commit: dd1f96d.

## Human prompts (verbatim)

> Let's continue with T1. Show me the plan for the migration tests and implementation, and recommend a pinned Liquibase image tag for approval.

Approval of both commits, their checks and liquibase/liquibase:5.0.4:

> approved

Answer to the follow-up request to add PostgreSQL JDBC 42.7.15 through a checksum-verified
new db/liquibase.Dockerfile based on liquibase/liquibase:5.0.4:

> Approve pinned driver and Dockerfile

## Approved execution

After the separate tests-first commit, add the ordered YAML master and unchanged formatted-SQL
baseline with rollback directives, replace app/db.py inline DDL with a limited shared-source
compatibility reader, add the tools-profile Compose service and migrate/migrate-status Make
targets. Prepare, check and apply unique patches, run migration tests and the full backend
suite, then validate fresh/repeat real Liquibase migrations, status, schema parity and data
preservation in an isolated database. Record this prompt and Ledger Entry 133, review and
commit. No locked test edits. No views placeholder: SQL 002 belongs to T2.

## Dependency evidence

Liquibase image reports 5.0.4. The base contains no PostgreSQL JDBC driver; the approved
Dockerfile downloads https://jdbc.postgresql.org/download/postgresql-42.7.15.jar and verifies
SHA-256 9776fca62dfc84f312d5c1aff9791f6f3cf56d518a8eca4a3a8dca7a95ef8881.
Its SHA-1 also matched Maven Central metadata. No host Java or Python dependency was added.
