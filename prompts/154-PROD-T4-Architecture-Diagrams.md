# Prompt 154 — T4 Mermaid / C4 Architecture Diagrams

## Objective

Explain the whole application in Mermaid diagrams (C4 where it fits): its boundaries,
constraints, technical architecture and deployment artifacts, as task T4 of
`docs/plans/production-v1-handover.md` sets out.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent. Drafted while ChatGPT
  Codex built T3; committed only after T3's last commit (`0249555`), so the two never edited the
  ledger at the same time.
- Human: Gustavo Abreu.
- Outputs: `AGENT-157` (`docs/architecture/01-context.md` to `07-constraints.md`,
  `docs/architecture.md`, this prompt and Entry 144).

## 1. Human prompts (verbatim)

> We will want to have Allure for the tests reports and the documentation should be equiped with mermaid/c4 diagrams explaining the whole application, boundaries, constraints, technical architecture and deployment artifacts.  The read me should be as simple to follow as possible to make sure that a cold reader can actually bring up the environment. I alsso want you to put the prerequisites and everything needed to help ensure the person can bring this up and follow the same instrctions to validate if they are setup or setup

> T3 is being built - can you please confirm if we are good with T4

> yes

Answer to the agent's question on placement: "New docs/architecture/ (Recommended)".

## 2. How it was done

1. Seven pages: context, containers, components, deployment and artifacts, main flows, data
   model, constraints. Each names its sources; `docs/backend-design.md` wins if they differ.
2. Every table, column, view, route, error message, setting, default, port and panel named was
   checked against the code at `0249555`. The first draft had four errors, fixed before commit:
   the run-lock message, which code takes the run lock (the route), the fake processor's
   declined-token default, and what each view leaves out.
3. The S-19 parts were drawn from `docs/design/S-19.md` and then checked against Codex's
   `app/main.py`, `web/src/panels/EstatePanel.jsx`, `web/src/App.jsx` and `vite.config.js`.
4. `docs/architecture.md` gains a contents section; its final-milestone diagram is kept, labelled.
