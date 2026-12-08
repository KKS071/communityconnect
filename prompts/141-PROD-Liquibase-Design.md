# Prompt 141 — T1 Liquibase Design

## Objective and execution

Record ADR 0010 and amend S-1 D16 and backend design §1/§6 before tests and implementation.
Date: 2026-12-08. Tool: OpenAI Codex, main agent with a read-only design reviewer.
Human: Gustavo Abreu. Patch: `agent-patches/AGENT-129-PROD-liquibase-design.patch`.

## Human prompt (verbatim)

> Yes, I approve the T1 documentation plan. Go ahead and prepare, check, apply, and commit it.

## Approved plan

- `docs/adr/0010-liquibase-owns-the-schema.md`: record Liquibase as the schema source.
- `docs/design/S-1.md`: amend D16 to describe changelog-based initialization.
- `docs/backend-design.md`: update schema ownership and migration settings.
- This prompt and `LEDGER.md`: record the request, checks and review status.

Prepare a unique patch, check it, apply it and commit this documentation step before tests
or code. Context: the user supplied the production v1 handover from
`docs/plans/production-v1-handover.md`; its T1 design retains fresh-schema `init_db()` using
the same SQL files as Liquibase. The image tag is not selected or approved by this task.
