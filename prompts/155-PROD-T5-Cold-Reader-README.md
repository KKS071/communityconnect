# Prompt 155 — T5 Cold-Reader README and Setup Check

## Objective

A README that a cold reader can follow to bring the environment up, with every prerequisite, and
a command that checks whether they are set up, as task T5 of
`docs/plans/production-v1-handover.md` sets out.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Human: Gustavo Abreu.
- Outputs: `AGENT-158` (`README.md`, `scripts/check_setup.sh`, `Makefile`, `.env.example`, this
  prompt and Entry 145).

## 1. Human prompts (verbatim)

> We will want to have Allure for the tests reports and the documentation should be equiped with mermaid/c4 diagrams explaining the whole application, boundaries, constraints, technical architecture and deployment artifacts.  The read me should be as simple to follow as possible to make sure that a cold reader can actually bring up the environment. I alsso want you to put the prerequisites and everything needed to help ensure the person can bring this up and follow the same instrctions to validate if they are setup or setup

> Let's continue

Answer to the agent's question on README.md (which AGENTS.md lists as human-only): "I write +
apply it (Recommended)": for this task only, the agent rewrites README.md and commits it; it
replaces the pending patches AGENT-77 and AGENT-104.

## 2. What was done

1. `scripts/check_setup.sh` (read-only): Part 1 checks the prerequisites (Git, make, Python 3.11+,
   Node and npm against `package.json` engines, Docker running, Compose v2, ports 5432, 8000,
   8081) and prints a `fix:` line for each failure; Part 2 shows which README steps are done
   (`.env`, `.venv`, `node_modules`, database, Liquibase changesets, demo data, the app).
2. `Makefile`: `make check`; `make setup-db` (creates the schema named in `.env`, refusing a name
   that is not a plain identifier, then `make migrate`); `make demo-admin`.
3. `.env.example`: `COMMUNITYCONNECT_DB_SCHEMA=demo`, so the README, `docs/sample-data.md` and the
   Adminer steps all use one schema.
4. `README.md`: rewritten around eight short sections: what you need, get the code and check,
   install and set up, run, check that everything works, where to look, troubleshooting, layout.
   The milestone history moved to links (MILESTONE2.md, FINAL.md).
