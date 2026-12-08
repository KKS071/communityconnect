# ADR 0001: PostgreSQL with psycopg 3, without an ORM

**Status:** accepted (Milestone 1; recorded as an ADR in the final milestone).

## Context

CommunityConnect stores requests, schedules and payments for several HOAs. Payments need
row-level locking and partial unique indexes, so the database can prevent a second `Paid`
payment for a unit and month (S-6 R1, D32). Data must survive restarts (handout; S-1 D12).

The team works with an AI agent. Readable, explicit SQL in a few known files (AGENTS.md: SQL
lives only in `app/db.py`, `access.py`, `auth.py`, `seed.py` and `main.py`) makes the agent's
changes easier to review. Tests need full isolation: each test gets its own schema (S-1 D18).

## Options

Quality attributes from `docs/architecture.md`: DI = data integrity, PI = privacy and isolation,
R = reproducibility.

| Option | DI | PI | R | Notes |
|---|---|---|---|---|
| SQLite (handout default) | − no row locks, so concurrent manual payment and run cannot be serialized | 0 | + no server to install | Simplest, but weak for INV-9 under concurrency |
| **PostgreSQL + psycopg 3, plain SQL** | + `SELECT … FOR UPDATE`, partial unique index, READ COMMITTED control | + one schema per test | − needs a server (Docker) | Explicit SQL, easy to review |
| PostgreSQL + an ORM (SQLAlchemy) | + same database features | 0 | − one more dependency and abstraction | Locking and partial indexes are less visible in review |

## Decision

Use PostgreSQL 14 or newer (16 in Docker Compose) through `psycopg` 3 with plain parameterized SQL
(`%s` placeholders), and no ORM.

**Decided by:** Sandeep Garg (architecture lead), as stated by Gustavo Abreu on 2026-12-07.

## Consequences

- **Easier:**
  - The integrity rules are enforced in the database (partial unique index, CHECKs, row locks).
    INV-9, INV-10 and INV-13 do not depend on application code alone.
  - The SQL is reviewable line by line.
  - Per-test schemas give clean isolation.
- **Harder, and the later cost:**
  - Every developer and the fresh-clone check need a running PostgreSQL (Docker, or a local
    server). It clashes with a local install on port 5432 (seen on 2026-12-07).
  - Schema changes are hand-written `ALTER … IF NOT EXISTS` in `init_db`, with no migration
    tool. A larger schema change later would need one.
