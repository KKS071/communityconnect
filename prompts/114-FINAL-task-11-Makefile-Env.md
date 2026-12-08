# Prompt 114 — Backend Plan Task 11: Makefile, `.env.example` and the Database Port Setting (FM-7-1, FM-7-3)

## Objective

Implement `docs/plans/backend-plan.md` task 11:
- a `Makefile` with one command per job (install, db, run, dev, test, demo-data, mutation,
  openapi);
- `.env.example` with every setting;
- the Docker database host port set from `COMMUNITYCONNECT_DB_PORT`.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-69` (`Makefile`, `.env.example`, `docker-compose.yml`);
  - `AGENT-78` (this prompt and Entry 104).

## 1. Human prompts (verbatim)

> continue with Phase 5, task 11

> commit task 11 when the suite finishes

## 2. How the agent did it

1. **Prepared early.** The patch was prepared while earlier tasks' suites ran, and applied only
   when no other test run was using the database.
2. **Checked every target.** Each target was checked with `make -n`, and the port mapping with
   `docker compose config`.
3. **Ran `make test` for real.** It was the full suite with the coverage gate.
   - The page scaffold for Phase 6 had been applied by mistake during the run.
   - It was un-applied before `make test` reached its page step, so that step skipped as
     designed.
