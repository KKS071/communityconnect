# Prompt 94 — FINAL-04: Architecture Overview, Diagram and ADRs (Deliverable 3)

## Objective

Draft `docs/architecture.md` with a diagram image in `docs/`, one end-to-end request paragraph and
the quality attributes (handout 3a). Draft at least two ADRs in `docs/adr/` with Title and Status,
Context, Options compared against the quality attributes, Decision with who decided, and
Consequences (handout 3b). This is Phase 1 of the approved plan (prompt 92).

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent. No subagent.
- Human: Gustavo Abreu.
- Output: `agent-patches/AGENT-30-FINAL-architecture-and-adrs.patch`, applied and committed on
  branch `feat/final-milestone`. It adds:
  - `docs/architecture.md`
  - `docs/architecture.svg`
  - `docs/adr/0001` to `0006`

## 1. Context the agent gave before the prompt

The agent asked for two inputs only the team can give: who decided each ADR, and which two or
three quality attributes matter most. It suggested data integrity, privacy and isolation, and
reproducibility.

## 2. Human prompt (verbatim)

> use your suggested attributes; Sandeep decided the ADRs

## 3. How the agent applied it

- **Quality attributes:** data integrity of payments, privacy and isolation, and reproducibility.
  The architecture doc says the team chose them on 2026-12-07.
- **Who decided:** every ADR says "Decided by: Sandeep Garg (architecture lead), as stated by
  Gustavo Abreu on 2026-12-07". ADRs 0004, 0005 and 0006 also record that the gate choices G-4,
  G-1 and G-2 were entered by Gustavo Abreu in the Claude Code session that day.
- **Diagram:** exporting Mermaid to an image needs `@mermaid-js/mermaid-cli`, a new tool that
  downloads Chromium, and installing tools needs team approval (AGENTS.md). So the agent wrote
  the image directly as SVG (`docs/architecture.svg`; checked as valid XML) and kept a Mermaid
  version in `docs/architecture.md`, which GitHub renders. The diagram marks planned parts with
  dashed boxes or `*`.
- **ADRs:**
  - 0001 PostgreSQL without an ORM
  - 0002 hidden records return 404
  - 0003 claim-before-charge idempotent payments
  - 0004 typed request models in an ordered dependency
  - 0005 React and Vite page served by FastAPI at `/app/`
  - 0006 payment run and manual payment over the API

  Each compares at least two options in a table against the three attributes. ADR 0006 lists the
  four details still open for the team.
