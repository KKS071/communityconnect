# Prompt 140 — Production v1 Handover Plan

## Objective

Write down everything still to do on `feat/production-v1`, with the rules, decisions, numbering
and environment, so another coding agent (ChatGPT Codex) can continue if this session stops.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Human: Gustavo Abreu.
- Outputs: `AGENT-128` (`docs/plans/production-v1-handover.md`, this prompt and Entry 130).

## 1. Human prompts (verbatim)

> let's create the remaining plan in case you run out of tokens to hand over to our Chatgpt codex

Requests the plan carries forward (same session):

> We will want to make sure that all the database and persistent data is managed through liquidbase for db migrations and that we have clear views of the sample data to ensure there is something we can look at.

> As an administrator I also want to make sure that we can manage a holistic view of the data that is being viewed with some visualization on communities served, work orders, total money raised and that it's persistent across the estate.

Answers to the agent's questions: Liquibase from Docker with SQL changelogs; read-only SQL views,
Adminer and documented queries; admin-only dashboard as a new story; Recharts; diagrams in
`docs/architecture/`; the agent writes and applies the README.
