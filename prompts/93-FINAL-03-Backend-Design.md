# Prompt 93 — FINAL-03: Backend Design (`docs/backend-design.md`)

## Objective

Draft `docs/backend-design.md` for handout Deliverable 2 (2a data model and invariants, 2b API
contract, 2c spec-layer plan). This is Phase 1 of the approved final-milestone plan (prompt 92),
done before any build commit (SEQ-1).

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent. No subagent.
- Human: Gustavo Abreu, in a single Claude Code session.
- Output: `agent-patches/AGENT-29-FINAL-backend-design.patch` (new file `docs/backend-design.md`),
  applied and committed on branch `feat/final-milestone`.

## 1. Human prompts (verbatim)

> let's continue after the branches have been created

The agent read this as a request to continue with the next phase of the approved plan. Neither
branch had been pushed, so the agent started drafting Phase 1 and told the human that the push
was still the human's to do. Then:

> I would only work on the branch for this work and then commit to that branch, I'll do a final Pull request once we are done.

The agent then created the single working branch `feat/final-milestone` from
`docs/final-design-amendments` (`4faeefc`). It now commits finished work there, and the human
opens one final pull request.

## 2. Agent instructions to itself (no separate human prompt)

Following plan Phase 1 (`~/.claude/plans/let-s-go-ahead-and-foamy-hamster-of-e4ae94c2-a3ba-4580-a3bf-51ca5be9796b.md`), the agent:
- built §1 from the schema in `app/db.py:13-66` and the `init_db` ALTERs;
- derived INV-1 to INV-17 from S-1 R1–R5, S-6 R1–R5, D8, D23, D27, D32 and FA-2 (D36, D37);
- gave each INV its enforcement points at `4faeefc` (found with `grep -n` in `app/main.py`,
  `app/access.py`, `app/db.py` and `app/payments.py`), or marked it as planned with its Phase 5
  task;
- copied the existing six routes from S-1 §4 and S-6 §4 and added the two FA-2 routes from S-6
  D36 and D37;
- stated the single error shape once;
- recorded the check order, the runtime settings (S-6 D38) and the spec-layer plan (FA-3).

## 3. Result summary

`docs/backend-design.md` has seven sections: data model, invariants, error shape, API contract,
check order, runtime settings and spec layer. It contains 17 invariants. INV-15 and INV-17 are
planned (tasks 6 and 5); the others cite current code or constraints. The contract has eight
routes plus the unknown-path and 405 rules.

The team has not yet reviewed it. The human chose to review all of the work in one final pull
request.
