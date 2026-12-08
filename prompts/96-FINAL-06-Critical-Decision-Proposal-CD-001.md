# Prompt 96 — FINAL-06: Critical-Decision Proposal CD-001 for Sandeep Garg

## Objective

Write a proposal that the architecture lead, Sandeep Garg, can accept, change or reject, covering
the architecture decisions recorded so far in his name or left open:
- CD-1 (critical): the payment-run endpoint;
- CD-2: confirmation of ADRs 0001–0006;
- CD-3: the status code when dues are not set;
- CD-4: the wording of the new error messages.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent. No subagent.
- Human: Gustavo Abreu.
- Output: `agent-patches/AGENT-33-FINAL-critical-decision-proposal.patch`
  (`docs/decisions/CD-001-architecture-decisions-for-acceptance.md`, this prompt and Entry 86),
  applied and committed on `feat/final-milestone` after the Phase 2 commit.

## 1. Human prompt (verbatim)

> apply AGENT-31 for me and commit but also make sure there is a proposal for Sandeep to accept as a critical decision

## 2. How the agent handled it

- **Applying AGENT-31: declined.** AGENT-31 changes `AGENTS.md` and `.claude/agents/`. CLAUDE.md
  says "Never modify AGENTS.md, CLAUDE.md, or .claude/settings.json", and AGENTS.md makes
  `.claude/` human-only. The agent gave the human the one-line `git apply` command instead. The
  Phase 2 commit waits until the human has applied it.
- **The proposal:**
  - CD-1 is marked critical, because the payment-run endpoint is the only route that charges
    money and it touches both data integrity and privacy and isolation.
  - Options A (as drafted), B (community-scoped run) and C (no endpoint) are compared against the
    three quality attributes, with A recommended for the course release under stated safeguards.
  - CD-2 to CD-4 cover the ADR attribution and the open details from FINAL-02.
  - G-3 and G-5 are listed as not Sandeep's to decide.
  - An acceptance table and a signature line are left for Sandeep to fill in himself.
