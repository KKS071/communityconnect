# Prompt 134 — Fix: S-2 Design Doc Status Line, and D11 for an Unchanged Status

## Objective

Correct two things in `docs/design/S-2.md`:
1. **The status line.** Commit `0284227` meant to mark the doc ACCEPTED, but its status line still
   said "DRAFT". The agent's replacement did not match: a regex anchored at the start of the file
   missed a line further down. `test-writer` noticed it while writing the S-2 tests.
2. **D11.** It said `seed.set_request_status` inserts a history row, but the table requires
   `from_status <> to_status`. D11 now says a row is inserted only when the status actually
   changes. This settles test-writer's open point 4 and keeps the existing
   `tests/test_seed.py` Open→Open case valid.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Human: Gustavo Abreu.
- Output: `AGENT-119` (the S-2 design doc, this prompt and Entry 124).

## 1. Human prompt (verbatim)

> Yes, please start the next stage and continue until you are complete with all stages
