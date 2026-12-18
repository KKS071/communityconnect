# Prompt 159 — 6d End-to-End Column of the Traceability Matrix

## Objective

Answer the instructor's final-milestone feedback on handout 6d ("The end-to-end column of the
traceability matrix says 'NOT DONE YET' for every criterion"): fill the column from the 5d
screenshots (Entry 148), saying for each acceptance criterion what the screenshots do and do not
show.

## Execution

- Date: 2026-12-18.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent; no subagents.
- Human: Gustavo Abreu.
- Outputs: `AGENT-173` (`FINAL.md` §7 6d, §1 row 6d, remaining-items table); `AGENT-174`
  (Entry 149); `AGENT-175` (this prompt).

## 1. Human prompts (verbatim)

The instructor's feedback that started the session is quoted in
`prompts/156-PROD-5b-Characterization-Isolated-Rerun.md`, section 1; the line answered here is:

> - The end-to-end column of the traceability matrix says "NOT DONE YET" for every criterion (6d).

> draft the 6d end-to-end column update

> apply AGENT-173, draft Entry 149 and prompt 159, and commit

## 2. What was done

1. Found the matrix in `FINAL.md` §7 6d (11 rows, AC-1 to AC-6 and AC-18 to AC-22, each ending in
   "NOT DONE YET") and its status row in §1.
2. Read each AC's Then clause in `docs/requirements/backlog.md` and compared it with the five
   screenshots in `evidence/final/screens/` (Entry 148). A cell says **Shown** only when a
   screenshot shows the Then clause, **Partly shown** when it shows part of it (the missing part
   is named), and Not shown otherwise. Using a panel that belongs to an AC's flow was not counted
   as showing the AC.
3. Result: Shown AC-1, AC-19; Partly shown AC-6, AC-18, AC-21, AC-22; Not shown AC-2 to AC-5,
   AC-20.
4. Updated the matrix introduction (the grading rule, Entry 148, commit `821b61e`, not yet
   reviewed), §1 row 6d (done, with the counts, **TEAM TO CONFIRM**) and the remaining-items row.
5. After approval, applied `AGENT-173`, then `AGENT-174` and `AGENT-175`, and committed.

## 3. Open for the team

- Check the column against the screenshots and name the reviewer in Entry 149.
- Decide whether to capture more screenshots through the page for AC-2 to AC-6, AC-18 (R5's ACH
  schedule) and AC-21 (manual payment before the run). AC-20 and AC-22's retry are shown by
  their API tests only.
- Update the three places in `FINAL.md` that still say 5d is not done: §1 row 5d, the S-1 and
  S-6 story summary, and §6 5d.
