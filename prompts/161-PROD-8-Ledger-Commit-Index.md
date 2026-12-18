# Prompt 161 — Commit Index for the 37 Commits No Entry Named by SHA

## Objective

Answer the instructor's final-milestone feedback on 8 ("37 commits, mostly from Milestone 2, are
not named by SHA in the ledger"): find those commits, and name each one in `LEDGER.md` with the
entry it belongs to, or say that no entry records it.

## Execution

- Date: 2026-12-18.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent; no subagents.
- Human: Gustavo Abreu.
- Outputs: `AGENT-180` (the commit-index section of `LEDGER.md`); `AGENT-181` (Entry 151);
  `AGENT-182` (this prompt).

## 1. Human prompts (verbatim)

The instructor's feedback that started the session is quoted in
`prompts/156-PROD-5b-Characterization-Isolated-Rerun.md`, section 1; the line answered here is:

> - 37 commits, mostly from Milestone 2, are not named by SHA in the ledger (8).

> list the 37 commits missing from the ledger

> draft the commit-index table as a patch

> apply AGENT-180, draft Entry 151 and prompt 161, and commit

## 2. What was done

1. Took the ledger as it was at `v1.0` and collected every 7- to 40-character hexadecimal string
   in it. Listed the commits reachable from `v1.0` whose SHA none of them matched: 43, of which 37
   are not merge commits (the instructor's number). Checked the current ledger: none of the 37 is
   named as its own record.
2. Grouped them: 3 final-milestone commits (Gustavo Abreu), 33 Milestone 2 commits (Sandeep Garg),
   1 Milestone 1 commit (Kundan Singh); one of the 33, `38e1fb8`, changes application code.
3. For each commit, read its own diff of `LEDGER.md`: the entry headings it adds, and the entries
   whose lines it changes (a changed separator line just before an added entry was not counted as
   an edit). For commits with no ledger change, read the files they change and searched the
   ledger for an entry that records them.
4. Drafted the section "Commit index: commits up to `v1.0` that no entry names by SHA" with one
   row per commit (SHA, date, author, subject, ledger mapping), the six unnamed merge commits
   below it, and an introduction that says how it was built and that Sandeep Garg should check
   it. Three commits are marked **No entry found**.
5. Recommended that Sandeep Garg check and commit the table, since 33 of the commits are his; the
   human chose to apply and commit it himself. After approval, applied `AGENT-180`, then
   `AGENT-181` and `AGENT-182`, and committed.

## 3. Open for the team

- Sandeep Garg to check the table, in particular `38e1fb8` → Entry 51, and to name himself as
  reviewer in Entry 151.
- Decide whether `362a869`, `6ab756e` and `2ad085e` (S-6 design, backlog, traceability and review
  record changes) need a ledger entry.
- Name by SHA the commits of Entries 146 to 151, which also say only "the commit that adds this
  entry".
