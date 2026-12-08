# Prompt 142 — T1 Liquibase Tests First

Date: 2026-12-08. Tool: OpenAI Codex and migration_test_writer (test-writer).
Human: Gustavo Abreu.

## Human prompts (verbatim)

> Let's continue with T1. Show me the plan for the migration tests and implementation, and recommend a pinned Liquibase image tag for approval.

Approval of the plan for two separate commits, checks and liquibase/liquibase:5.0.4:

> approved

## Approved scope

Write `tests/test_migrations.py` from ADR 0010, S-1 D16/D18 and backend design: schema
shape/types, repeated initialization/data preservation, schema isolation, ordered forward
changesets without rollback, and clear format/file failures. Use the test-writer role without
application-code inspection. Run before implementation; record actual results, then commit
with this prompt and Ledger Entry 132 through unique patches. Existing tests stay untouched.
