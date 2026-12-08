# Prompt 127 — FINAL.md, Factual Draft (Deliverable 9)

## Objective

Write the factual parts of FINAL.md in the handout's order, each fact cited by SHA, ledger entry or
file. Mark everything the team must write (`> TEAM TO WRITE`) or confirm (**TEAM TO CONFIRM**), and
everything not done yet (**NOT DONE YET**).

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - a `general-purpose` subagent wrote the draft, twice: at `2ed58d7`, then updated at `0f384a5`;
  - the main agent updated the native-controls rows for `b7b2a8c` and committed it.
- Human: Gustavo Abreu.
- Outputs:
  - `FINAL.md`;
  - `AGENT-109` (FINAL.md, this prompt and Entry 117).

## 1. Human prompts (verbatim)

> Is there a way to parallelize the work

> yes, start B to E in parallel

> let's continue

> yes

## 2. How it was done

1. **Facts only.** The subagents read the repository, the ledger and `git log`. They wrote facts
   only, never a human review, decision, name or date.
2. **Discrepancies flagged, not fixed:**
   - Entry 111 lists 22 distinct 5a notes; the file has 26 comments, grouped as 24 rows.
   - The 876-passed run of Entry 114 has no raw output file.
3. **What the team still writes.** The closing table lists every TEAM TO WRITE and TEAM TO CONFIRM
   item.
