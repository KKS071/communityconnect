# Prompt 131 — Production v1: P0 Design Proposals (for team approval)

## Objective

Draft the design for the P0 part of the production-readiness review (Claude Doc
https://claude.ai/artifact/91vBa9x8LSrKGxZ4HbqD5A).
- **Stories:** S-2, S-3, S-9, S-12, S-16, and the rest of S-6 (with S-14, S-17, S-18).
- **Requirements:** NFR-1, NFR-2, NFR-3, NFR-4 and NFR-5.

Each is drafted as a proposal for the team to approve **before** any test or code, as AGENTS.md's
"API contract rule" requires.

## Execution

- Date: 2026-12-08.
- Branch: `feat/production-v1`.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - four `general-purpose` subagents drafted in parallel, writing only to the agent's scratch
    folder: (1) S-2 + S-3; (2) S-9 + S-12 + NFR-2; (3) S-16 + NFR-4 + NFR-5 + ADR 0007;
    (4) NFR-1 + S-6 finish / NFR-3 + ADRs 0008, 0009;
  - the main agent consolidated their output.
- Human: Gustavo Abreu.
- Outputs:
  - `docs/proposals/production-v1/` (20 files, including `README.md`);
  - `AGENT-115` (this prompt, Entry 121 and the proposals).

## 1. Human prompts and answers (verbatim)

> Let's implement these changes following our review https://claude.ai/artifact/91vBa9x8LSrKGxZ4HbqD5A#8e01a96e-3ca9

Answers to the agent's questions:
- "Quick fixes, then P0 design (Recommended)".
- "New branch feat/production-v1 (Recommended)".
- "Email magic link (Recommended)".
- "Design Stripe, test mode only (Recommended)".

## 2. How it was done

1. **Briefs.** Each subagent was briefed with:
   - the review text;
   - the backlog and evidence log;
   - the structure of S-1.md and S-6.md;
   - the contract's style in `docs/backend-design.md`;
   - the current code.

   Every decision a human has not made is to be marked "Proposed" with an owner, and no interview
   evidence may be invented.
2. **Consolidation by the main agent:**
   - **Invariant clash:** the sign-in and Stripe set used INV-50 to INV-66, colliding with the
     audit log's INV-50 and INV-51, so that set was renumbered to INV-60 to INV-76. No invariant
     number is defined twice now.
   - **AC check:** each new acceptance criterion is defined by one story only.
   - **`README.md`:** an index, the decisions already made, a single list of decisions and
     conflicts for the team, the new dependencies that need approval, and the existing documents
     that must change first.
3. **Where the files go.** The proposals sit in a new folder, so no existing design doc, contract,
   backlog or ADR changes until the team accepts them.
