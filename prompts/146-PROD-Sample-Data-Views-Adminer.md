# Prompt 146 — T2 Sample-Data Views and Adminer Implementation

Date: 2026-12-08. Tool: OpenAI Codex with t2_impl_review (read-only code-reviewer).
Human: Gustavo Abreu. Contract: 7af5dba; tests-first: 6cd48c8.

## Human prompt (verbatim)

> Approved. Go ahead with all three T2 commits and adminer:6.3.1-standalone, run the checks, and commit the changes.

## Approved third commit

Add db/changelog/sql/002-sample-data-views.sql with repeatable definitions and rollback
statements, include it after the unchanged baseline, and add Adminer to docker-compose.yml
with exact tag adminer:6.3.1-standalone, tools profile, loopback 8081:8080 and server db.
Implement the exact view contract in docs/sample-data.md and backend design §1. No application
code, demo loader, base table, API or dependency beyond the approved image changes.

Prepare/apply a unique patch, run focused tests and full backend suite, validate real fresh,
upgrade and repeat Liquibase migrations/status in an isolated database, verify seeded queries
and Adminer HTTP/PostgreSQL login connectivity, then review and commit with Ledger Entry 136.
Preserve all locked files and the user's unrelated local edits. Never push.
