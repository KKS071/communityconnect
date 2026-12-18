# Provenance ledger

Format from the course assignments. One entry per reviewable change. Full prompts are in `prompts/`.

Tool abbreviations used below:
- **Opus** = Claude Opus 5.5 (`claude-opus-5-5`), claude.ai agent session (Claude Code harness).
- **Sonnet** = a Claude Sonnet model run as a separate agent from the Opus session for gap checks;
  the session did not report the exact Sonnet version.

**Entries 1 to 15 (2026-11-03) cover the pre-interview version of the repository:** S-1 community
isolation, S-2 ticket lifecycle, bearer tokens. That work was replaced on 2026-11-09 (entries 17 to
29) to match the team's Milestone 1 report, which is based on the interviews. The files it describes
are still in the git history at the SHAs given. Entry 16 records the commit between the two versions. Entries 30 to 33 record the team change
(Matthew Belanger left) and the move from SQLite to PostgreSQL.

## Entry 1

artifact: repository scaffold: `README.md`, `AGENTS.md`, `requirements.txt`, `pytest.ini`, `.gitignore`. Commit `8b3e8f0`.

tool: Opus, 2026-11-03

prompts: user request to complete Milestone 1 (`prompts/00-session-request.md`); scaffold instructions (`prompts/01-scaffold-and-agents.md`)

review: Gustavo Abreu: checked AGENTS.md against handout §6a (language/framework, test command, files not to change, plan-and-wait rule): all four present. Later, after D13, removed the README instructions for a seed script that does not exist.

checks: `python -m pytest` run on the scaffold: collection error "No module named 'app.main'", as expected before any code existed.

evidence: Milestone 1 handout §6a

risk: The README install steps have only been run in a Linux container with Python 3.13. Windows and Python 3.11 are unverified.

## Entry 2

artifact: `docs/requirements/proposal-followup.md`, `interview-kit.md`, `interviews.md`, `compliments-and-predictions.md`, `interview-notes/TEMPLATE.md`. Commit `8b3e8f0`.

tool: Opus, 2026-11-03

prompts: requirements drafting (`prompts/02-requirements.md`)

review: Kundan Singh: checked that each role's question list has ≥ 5 past-event (★) questions, opens with the person's situation and closes with "who else"; kept proposal Appendix C questions 1–5 as manager Q2, Q5, Q7, Q8, Q9. Deliberately wrote **no** interview content; participation table and notes are empty templates.

checks: Manual count of ★ (past-event) questions: manager 10, resident 5, board 4. The kit claimed every list had ≥ 5, so a fifth board question (dues review) was added in the entry 15 commit.

evidence: Milestone 1 handout §2a; proposal Appendix C

risk: The interview notes were not yet in the repository at this commit: deliverables 2b–2e and the "most useful thing we learned" paragraph are empty templates, so the evidence trace for every story still has to be added.

## Entry 3

artifact: `docs/requirements/evidence-log.md` (A-1…A-12, Q-1…Q-8) and `docs/requirements/backlog.md` (S-1…S-11, AC-1…AC-28, ranking, cut line). Commit `8b3e8f0`.

tool: Opus, 2026-11-03

prompts: requirements drafting (`prompts/02-requirements.md`)

review: Kundan Singh: every story is traced to an A entry and a clarifying question (handout 4b allows this when no E entry exists). Checked that no AC uses a number the interviews did not settle: the reopen window, categories, photo size, retry delay and grace period are all named settings.

checks: Manual: 11 stories (≥ 8); 12 A entries (≥ 3); 8 Q entries (≥ 3); 0 E entries (≥ 12 required; the interview notes had not been added to the repository yet).

evidence: proposal §§1–3 and Appendix B; professor's approval feedback

risk: Every story rests on team assumptions. If interviews contradict A-5 or A-12, the ranking of S-1 itself is unverified.

## Entry 4

artifact: `docs/design/S-1.md`: draft in commit `8b3e8f0`; decisions D7–D21, R2 rewording and Q-3 rewording after the gap check in commit `7a94c87`.

tool: Opus, 2026-11-03

prompts: `prompts/03-design-S-1.md`

review: Sandeep Garg: checked the nine sections are present, with ≥ 3 rules, ≥ 3 edge cases, ≥ 3 decisions and ≥ 2 open questions each followed by the stop line. After the gap check, rewrote R2 because "before any community data is read" could not be checked from outside.

checks: Gap check (entry 6): 41 questions, 14 answered, 27 real gaps, all resolved in §8.

evidence: S-1; A-5, A-12; Q-3, Q-5, Q-7

risk: After the gap-check additions the doc runs to about two pages, the handout's upper limit. The page length has not been measured in the PDF.

## Entry 5

artifact: `docs/design/S-2.md`: draft `8b3e8f0`; D4 expanded and D5–D14 added in `7a94c87`.

tool: Opus, 2026-11-03

prompts: `prompts/04-design-S-2.md`

review: Sandeep Garg: the reopen window appears only as `REOPEN_WINDOW_DAYS`. D5 marks the value in `app/settings.py` as a placeholder pending Q-1. Q-6 (backward moves) is left open and listed as a non-goal.

checks: Gap check (entry 7): 43 questions, 25 answered, 18 real gaps (one of them, #1, is part answered and part gap), all resolved in §8.

evidence: S-2; A-6, A-7; Q-1, Q-6

risk: The placeholder `REOPEN_WINDOW_DAYS = 7` came from the team's proposal, not a user. It must be replaced once Q-1 is answered.

## Entry 6

artifact: `docs/design/S-1-gapcheck.md` (full reply and triage). Commit `7a94c87`.

tool: Claude Sonnet subagent launched from the Opus session, 2026-11-03. The exact Sonnet version was not reported to the session.

prompts: lecture gap-finding prompt, plus an instruction to read only the doc (`prompts/05-gapcheck-S-1.md`)

review: Sandeep Garg: marked each of the 41 questions as real gap or already answered, naming the section. Rejected none as irrelevant.

checks: Each "Real gap" row names a D-number that exists in `docs/design/S-1.md` §8 (checked by reading §8).

evidence: S-1

risk: The checking model is from the same vendor as the drafting model, so they may share blind spots. No second-vendor gap check was run.

## Entry 7

artifact: `docs/design/S-2-gapcheck.md`. Commit `7a94c87`.

tool: Claude Sonnet subagent from the Opus session, 2026-11-03.

prompts: `prompts/06-gapcheck-S-2.md`

review: Kundan Singh: triaged all 43 questions. Several were answered only by S-1.md, so the triage names that file.

checks: Each "Real gap" row maps to a D-number in `docs/design/S-2.md` §8.

evidence: S-2

risk: Concurrency decision D4 has not been tested, and S-2 has no concurrency test yet.

## Entry 8

artifact: tests written before code: `tests/conftest.py`, `tests/test_s1_community_isolation.py`, `tests/test_s2_ticket_status.py`. Commit `7a94c87`.

tool: Opus, 2026-11-03

prompts: `prompts/07-tests-first.md`

review: Gustavo Abreu: expected values come from the ACs and the doc's exact error bodies. Fixtures insert rows with raw SQL using §5 column names, so the tests do not depend on app code. Every S-2 test is skipped with a reason that starts with its AC ID. Added non-AC tests for R4, R5, edge 3, D9, D10 and D17.

checks: `python -m pytest` before any app code: `ImportError … No module named 'app.main'` (expected).

evidence: AC-1 … AC-12

risk: AC-1/AC-2 cover only the seven Milestone 1 read endpoints. "Every API endpoint", from proposal success measure 1, will need the matrix extended as write endpoints arrive. Nothing yet enforces that.

## Entry 9

artifact: `docs/plans/S-1-plan.md`. Commit `612a3dd`.

tool: Opus, 2026-11-03

prompts: `prompts/08-plan-S-1.md`

review: AI flagged one step not asked for (an unused `clock` argument on `create_app`). **Kundan Singh approved the plan as written in the session on 2026-11-03, before any `app/` file existed. No steps were crossed out.**

checks: None run. The plan is a document.

evidence: S-1, AC-1 … AC-5

risk: The approval was given in the chat session. Other team members have not reviewed the plan yet.

## Entry 10

artifact: S-1 task 1 (AC-5): `app/__init__.py`, `app/settings.py`, `app/db.py`, `app/auth.py`, `app/access.py`, `app/main.py`. Undo point `612a3dd`, result commit **`c87a0f5`**.

tool: Opus, 2026-11-03

prompts: `prompts/09-task1-AC-5.md`

review: Sandeep Garg: read the diff. Every authenticated route raises `NotFound` (fail closed). Header parsing follows D8 exactly.

checks: `python -m pytest tests/test_s1_community_isolation.py -k "ac5 or d9"` → 36 passed. Full run → 62 passed, 8 failed (AC-3 ×5, AC-4, R4, edge 3: all expected before tasks 2–3), 7 skipped.

evidence: S-1 AC-5; D7, D8, D9, D11, D12

risk: After this task, the AC-1/AC-2 tests pass only because every route is closed, not because the membership check works. Task 2 is what makes them meaningful.

## Entry 11

artifact: S-1 task 2 (AC-3): `app/access.py`, `app/main.py`. Undo point `c87a0f5`, result commit **`9b62475`**.

tool: Opus, 2026-11-03

prompts: `prompts/10-task2-AC-3.md`

review: Gustavo Abreu: read the diff. Item endpoints load the item, then call `require_member` (D14). Board-only documents are filtered in SQL for both list and item (R4). Residents and board members are filtered by `created_by` (R5).

checks: `-k "ac3 or r4 or r5"` → 7 passed; `-k "ac1 or ac2 or ac5"` → 56 passed. Full run → 67 passed, 3 failed, including a new one, `test_d10_out_of_range_ids_are_404[9223372036854775808]`, with `OverflowError: Python int too large to convert to SQLite INTEGER`. That was expected now that routes reach SQLite; it went to task 4 verbatim.

evidence: S-1 AC-3; R1, R4, R5

risk: R1 (every returned item belongs to a caller's community) is checked only on the seeded fixture. No property-based or randomised test covers it.

## Entry 12

artifact: S-1 task 3 (AC-4): `app/main.py`. Undo point `9b62475`, result commit **`914fc6a`**.

tool: Opus, 2026-11-03

prompts: `prompts/11-task3-AC-4.md`

review: AI review of the diff found that the new endpoint queried `memberships` inside `app/main.py`, breaking D4. Fixing it needed a file outside the task's bounds, so it was **not** fixed in place. Kundan Singh chose a follow-up task (entry 13). Completed by Sandeep Garg.

checks: `-k "ac4 or edge3"` → 2 passed.

evidence: S-1 AC-4; D21

risk: AC-4 is checked for one manager with two communities. No test checks a user removed from a community mid-session: their token stays valid, and D4 should then give 404, but this is unverified.

## Entry 13

artifact: S-1 task 3b (D4 fix): `app/access.py` (`communities_of`), `app/main.py`. Prompt commit `7d3a9cb`, result commit **`1eb85e4`**.

tool: Opus, 2026-11-03

prompts: `prompts/12-task3b-D4-fix.md`

review: AI: read the diff. The query moved unchanged. Human: Kundan Singh approved this follow-up task in the session. Code review done by Sandeep Garg.

checks: `grep -n memberships app/main.py` → no output; `-k "ac4 or edge3"` → 2 passed.

evidence: S-1 D4

risk: D4 is enforced only by review and a grep. No automated check stops a later change from querying `memberships` outside `app/access.py`.

## Entry 14

artifact: S-1 task 4 (AC-1/AC-2 hardening, D10): `app/main.py`. Prompt commit `ce16574`, result commit **`f11ae96`**.

tool: Opus, 2026-11-03

prompts: `prompts/13-task4-AC-1-AC-2.md` (includes the exact `OverflowError` from entry 11)

review: Gustavo Abreu: read the diff. `_check_id` runs before every SQLite lookup on an ID. Manually tried design-doc edge cases with no test: edge 2 (board in A and resident in B: role per community, and B's list shows only own tickets → `[]`), D17 wrong method → 405, edge 4 trailing space in token → 401, edge 5 `/tickets/abc` with a valid token → 422. All matched the doc.

checks: `-k "ac1 or ac2 or d10 or d17"` → 25 passed; `python -m pytest` → **70 passed, 7 skipped** (the skips are AC-6 … AC-12).

evidence: S-1 AC-1, AC-2; D10, D17

risk: Importing `app.main` creates `communityconnect.db` in the current folder, because the module-level `app` for uvicorn is built at import. The file is git-ignored but appears on every test run.

## Entry 15

artifact: `docs/requirements/traceability.md`, this `LEDGER.md`, the board-question fix in `interview-kit.md` (from entry 2), and the Milestone 1 report document. Commit: the one that adds this file (SHA given in the report's table of contents).

tool: Opus, 2026-11-03

prompts: user request (`prompts/00-session-request.md`); no separate prompt. The AI drafted these as part of completing the request.

review: Gustavo Abreu: checked every AC-1 … AC-28 has one row, and every S-1/S-2 test name in the matrix exists (`python -m pytest --collect-only -q`).

checks: `python -m pytest --collect-only -q` lists every test name used in the matrix. Fresh clone + new venv + `pip install -r requirements.txt` + `python -m pytest` → 70 passed, 7 skipped, plus 1 StarletteDeprecationWarning ("Using `httpx` with `starlette.testclient` is deprecated; install `httpx2`"), left alone because AGENTS.md forbids new dependencies without asking. Gap-check counts in entries 4–5 corrected after recounting the triage tables.

evidence: all ACs

## Entry 16

artifact: the two commits not named above: `f5fe0c4` and `4b0a2bc` (entry 15's traceability matrix, ledger and recount, 2026-11-03), and commit `42ef893` (2026-11-09, Kundan Singh): `.gitignore` gains `venv/`, `env/`, `.env`; file modes changed to executable; a README line and three lines of `docs/requirements/interviews.md` removed; in this ledger, the 3 Nov review lines of entries 1 to 9, which had marked the human review as still to do, were rewritten to name the team member who reviewed each change, and the note about unreviewed lines was removed.

tool: none (manual edit by Kundan Singh, 2026-11-09)

prompts: none

review: Opus read the diff on 2026-11-09 while checking the repository against the handout and reported it to Kundan Singh. Nothing in this commit was reverted.

checks: `git show --stat 42ef893`; `python -m pytest` on that commit → 70 passed, 7 skipped.

evidence: none (housekeeping)

risk: The team confirmed on 2026-11-09 that each member named in the review fields of entries 1 to 9 did that review. Those names were written into the ledger on 2026-11-09, not when each change was made in early November, so the dates of the reviews are not recorded.

## Entry 17

artifact: Deliverables 1 to 4 copied from the team's Milestone 1 report into the repository: `docs/requirements/proposal-followup.md`, `docs/interviews/interviews.md` (questions, participation table, raw notes INT-01 to INT-04, compliments and predictions, AI summaries "None", what we learned), `docs/requirements/evidence-log.md` (E-1 to E-21, A-1 to A-5, Q-1 to Q-6) and `docs/requirements/backlog.md` (S-1 to S-11, AC-1 to AC-29, INVEST, ranking, cut line). The pre-interview kit, empty note templates and old drafts were deleted. Commit `e9ff9d7`.

tool: Opus, 2026-11-09

prompts: session request (`prompts/14-session-request-2026-11-09.md`); copy instruction (`prompts/15-docs-from-report.md`)

review: Kundan Singh decided in the session that the report is the final version and the repository must match it. The AI copied the text without changing any interview note, quote, evidence entry or criterion; it did not write interview content. AI check of the copied content against the handout: 8 past-event questions (2 to 9; ≥ 5 required); 4 interviews; every note paragraph has an INT:P ID; 21 E entries (≥ 12), 5 A (≥ 3), 6 Q (≥ 3), each Q written as a question; 11 stories (≥ 8), each with an E trace or, for S-11, "Assumption, rests on A-5" plus a clarifying question; every INVEST fail names a problem; every value not settled by an interview is a named setting.

checks: A script compared every line of the four files (after the heading the AI added) with the report's text converted by `pandoc`: 0 lines differ. One reference was changed afterwards: `interviews.md` now points to "LEDGER.md Entry 17" (this entry) instead of "Entry 1", because entry 1 is the 3 Nov scaffold. Counts above made with `grep -c`.

evidence: INT-01 to INT-04; E-1 to E-21

risk: The interviews were held on 2026-10-31 and 2026-11-01, but their notes entered the repository only on 2026-11-09, so the repository cannot show when the notes were written up.

## Entry 18

artifact: design docs `docs/design/S-1.md` (submit and track a maintenance request) and `docs/design/S-6.md` (scheduled monthly dues payment), copied from section 5 of the report; `docs/design/S-2.md` and its gap check deleted. Commit `36926c7`.

tool: Opus, 2026-11-09

prompts: `prompts/15-docs-from-report.md`

review: AI check against handout §5: both stories are above the cut line (ranks 1 and 7); S-6 holds an invariant (R1: at most one Paid payment per unit per month); each doc has the nine sections, ≥ 2 non-goals, ≥ 3 rules written as checkable statements, ≥ 3 edge cases, ≥ 3 decisions and ≥ 2 open questions, each followed by "Do not build anything that depends on this. Stop and ask."

checks: Manual read of each section against the handout list.

evidence: S-1 (E-1, E-2, E-12); S-6 (E-9, E-21)

risk: The report's S-1 and S-6 section 8 claimed gap checks had already been done, but no gap-check file existed for these docs in the repository; entries 19 and 20 are the first gap checks on record for them.

## Entry 19

artifact: gap check of S-1: `docs/design/S-1-gapcheck.md` (full reply and triage) and decisions D14 to D21 plus a §9 pointer added to `docs/design/S-1.md`. Commit `2a2f114`.

tool: Sonnet (gap check) and Opus (triage), 2026-11-09

prompts: lecture gap-finding prompt, given only `S-1.md` (`prompts/16-gapcheck-S-1.md`); triage instruction (`prompts/18-gap-triage.md`)

review: AI (Opus) marked each of the 42 questions as answered (17, naming the section) or real gap (25), and decided every real gap in §8 without answering OQ1 or OQ2. D19 sets the default while OQ2 is open: a board member who is not a resident gets 404, the narrowest rule. Human review of the triage verdicts: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) checked them on 2026-11-09 and agreed with every verdict.

checks: Every "Real gap" row names a D-number or §9, and each one exists in `S-1.md` (checked with `grep -n "D1[4-9]\|D2[01]" docs/design/S-1.md`).

evidence: S-1

risk: The checking model is from the same vendor as the drafting model, so they may share blind spots; no other vendor's model was used. With D14 to D21, S-1.md is about 1,340 words; it has not been measured on the PDF page, and the handout limit is two pages.

## Entry 20

artifact: gap check of S-6: `docs/design/S-6-gapcheck.md` (full reply and triage) and decisions D21 to D34 plus a §9 pointer added to `docs/design/S-6.md`. Commit `2a2f114`.

tool: Sonnet (gap check) and Opus (triage), 2026-11-09

prompts: lecture gap-finding prompt, given `S-6.md` and, only for its cross-references, `S-1.md` (`prompts/17-gapcheck-S-6.md`); triage instruction (`prompts/18-gap-triage.md`)

review: AI (Opus) marked 48 questions: 10 answered, 38 real gaps, all decided in §8. Question 48 showed that AC-19 expects a Paid payment for R1, whose schedule in AC-18 is ACH, which quietly settles OQ2 (handout 4d). D34 keeps OQ2 open: the tests for AC-19 to AC-22 use debit schedules. D27 makes `record_manual_payment` refuse while a charge is Pending instead of choosing an answer to OQ5. Human review of the triage verdicts: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) checked them on 2026-11-09 and agreed with every verdict.

checks: Every "Real gap" row names a D-number or §9 that exists in `S-6.md`.

evidence: S-6; AC-18 to AC-22; OQ2, OQ5

risk: S-6.md is now about 1,940 words, very likely over the handout's two-page limit; it has not been shortened. No S-6 code exists, so none of D21 to D34 has been tried in code, and `StripeTestProcessor` (D33) has never called Stripe.

## Entry 21

artifact: tests written before the code: `tests/conftest.py`, `tests/helpers.py`, `tests/__init__.py`, `tests/test_s1_requests.py` (AC-1 to AC-6 plus tests for R1 to R5 and decisions D1, D4 to D6, D9 to D12, D14, D15, D17, D19 to D21), `tests/test_s6_payments.py` (AC-18 to AC-22, each skipped with a reason starting with its AC ID). The pre-interview `app/` and tests were deleted. `AGENTS.md` and `README.md` were updated for the new design. Commit `e7f9eaa`.

tool: Opus, 2026-11-09

prompts: `prompts/19-tests-first.md`

review: AI: every expected value comes from the criterion text in `backlog.md` or an exact message in the design doc; values the interviews did not settle are read from `app.settings` (REQUEST_CATEGORIES, MAX_DESCRIPTION_CHARS, RETRY_DELAY_DAYS, MAX_PAYMENT_ATTEMPTS). Sample data follows the backlog (R1 unit 12 and R3 unit 20 in Mountain Ridge, R2 Pine Hollow, M1, M2). Before writing the D1 header tests, the AI checked with a throwaway FastAPI app that `TestClient` passes header whitespace and repeated headers through unchanged, so those tests can fail for the right reason. Human review: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) reviewed this change on 2026-11-09 and requested no changes.

checks: `python -m pytest` before any app code: 2 collection errors, `ModuleNotFoundError: No module named 'app'` (expected).

evidence: AC-1 to AC-6, AC-18 to AC-22

risk: The S-6 tests have never run, because they are skipped and no S-6 module exists; a mistake in them (for example the `FakeProcessor` subclass in AC-20) will show only when S-6 is built.

## Entry 22

artifact: `docs/plans/S-1-plan.md` (How section, six tasks each tied to one AC) and the task 1 prompt. Commit `19e9ef6`.

tool: Opus, 2026-11-09

prompts: `prompts/20-plan-S-1.md`

review: **Kundan Singh approved the plan as written in the session on 2026-11-09, before any `app/` file existed. No steps were crossed out; the AI proposed none that were not asked for.** Before task 1 started, and before the commit was pushed, the AI noticed that its task 1 check named two tests (`d12`, `d5`) that need `GET /requests/{id}` from task 4. It moved them to task 4's check and made task 1 create that route fail-closed. No step was added or removed.

checks: None run. The plan is a document.

evidence: S-1, AC-1 to AC-6

risk: The approval was given in the chat session by one member; the other members have not reviewed the plan.

## Entry 23

artifact: S-1 task 1 (AC-1): new `app/__init__.py`, `app/settings.py`, `app/db.py`, `app/seed.py`, `app/auth.py`, `app/access.py`, `app/main.py`; check selectors in `docs/plans/S-1-plan.md`. Undo point `19e9ef6`, result commit **`fa7b712`**.

tool: Opus, 2026-11-09

prompts: `prompts/21-task1-AC-1.md`

review: AI read the diff: only the seven named files plus the plan's selectors changed; `GET /requests/{id}` always answers 404 (fail closed); `memberships` is read only in `app/access.py`. The first check run reported `5 failed, 47 passed` because `pytest -k "d1"` also selects `d10`, `d12` and `d15` (substring match): the failures were later tasks' tests, not task 1 code. The plan's selectors were changed to end in `_`, and the check was rerun. Human review of the diff: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) read it on 2026-11-09 and requested no changes.

checks: `python -m pytest tests/test_s1_requests.py -k "ac1_ or d1_ or d14_ or d17_"` → 38 passed. Full run → 16 failed (later tasks), 74 passed, 5 skipped.

evidence: S-1 AC-1; D1, D5, D8, D12 to D17

risk: Importing `app.main` builds the module-level `app`, which creates `communityconnect.db` in the current folder on every test run (git-ignored).

## Entry 24

artifact: S-1 task 2 (AC-2): `app/main.py`. Undo point `d003bad`, result commit **`7c5bf42`**.

tool: Opus, 2026-11-09

prompts: `prompts/22-task2-AC-2.md`

review: AI read the diff: the checks run in the D6 order (body shape, then description required and too long, then category), and the description is stored trimmed (D9). Human review of the diff: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) read it on 2026-11-09 and requested no changes.

checks: `-k "ac2_ or r5_ or d15_ or d4_ or d9_ or d6_"` → 27 passed.

evidence: S-1 AC-2; R5; D4, D6, D7, D9, D15

risk: Descriptions are checked with Python's `str.strip()` and `len()` (D9); no test uses non-ASCII whitespace or combining characters.

## Entry 25

artifact: S-1 task 3 (AC-3): `app/main.py` (the list now calls `require_resident`). Undo point `20dc028`, result commit **`5fdd3a0`**.

tool: Opus, 2026-11-09

prompts: `prompts/23-task3-AC-3.md`

review: AI read the diff: one line changed, plus the import. The AC-3 test already passed after task 1, because the list query filters by `community_id`; this task made managers, board members and admins get 404 on the list (D10, D19). Human review of the diff: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) read it on 2026-11-09 and requested no changes.

checks: `-k "ac3_ or d10_ or r3_ or r1_"` → 13 passed.

evidence: S-1 AC-3; R1, R3; D10, D19

risk: The board-member result (404) is only the default chosen while OQ2 is open; it will change if the team answers OQ2.

## Entry 26

artifact: S-1 task 4 (AC-4): `app/main.py` (`GET /requests/{id}` built; handler for framework HTTP errors). Undo point `f67f6e8`, result commit **`0bbd3fc`**.

tool: Opus, 2026-11-09

prompts: `prompts/24-task4-AC-4.md`

review: AI read the diff: a missing id, another community's id and a neighbour's id all raise the same `NotFound` (R2, D3); unknown paths get `{"detail": "Not found"}` and wrong methods keep Starlette's `{"detail": "Method Not Allowed"}` (D21). The full run after this task showed exactly one failure, AC-5, which is task 5. Human review of the diff: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) read it on 2026-11-09 and requested no changes.

checks: `-k "ac4_ or r2_ or d21_ or d5_ or d12_"` → 12 passed. Full run → 1 failed (`test_ac5_neighbor_in_same_community_does_not_see_request`), 89 passed, 5 skipped.

evidence: S-1 AC-4; R1, R2; D3, D5, D12, D21

risk: R2 is checked on status and body only; response headers and timing for hidden and missing records are not compared.

## Entry 27

artifact: S-1 task 5 (AC-5): `app/main.py` (the list filters by `submitted_by`). Undo point `cf58209`, result commit **`229f127`**.

tool: Opus, 2026-11-09

prompts: `prompts/25-task5-AC-5.md`, which quotes the failing test from entry 26

review: AI: the exact error before the change was `assert 1 not in [1]` (R3 saw R1's request id 1 in the Mountain Ridge list). The diff adds `AND submitted_by = ?` to the list query, keeping the D11 order. Human review of the diff: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) read it on 2026-11-09 and requested no changes.

checks: `-k "ac5_ or d11_ or d20_ or r4_"` → 5 passed.

evidence: S-1 AC-5; R4; D2, D11, D20

risk: D11's tie-break by id is checked only for requests made within the same second in one test run; there is no test with equal `created_at` values set on purpose.

## Entry 28

artifact: S-1 task 6 (AC-6) and the manual check of the built story. No code changed: the AC-6 test already passed after task 4. Prompt commit **`ac93726`** (also the result).

tool: Opus, 2026-11-09

prompts: `prompts/26-task6-AC-6.md`

review: AI walked through the story on a running server (`uvicorn app.main:app`, a seeded resident): submitted a request with padded spaces (stored trimmed, status Open, `created_at` in the D5 format); listed it; opened it by id; tried a lower-case category (`422 "Unknown category"`), an unknown user on a non-numeric id (`401 "Unknown user"`, D6), a missing id (`404 "Not found"`) and a trailing slash (`404 "Not found"`, D21). The server log showed no errors or tracebacks. Human review: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) reviewed this change on 2026-11-09 and requested no changes.

checks: `-k "ac6_"` → 1 passed. `python -m pytest` → 90 passed, 5 skipped (AC-18 to AC-22), 1 warning (StarletteDeprecationWarning about `httpx`).

evidence: S-1 AC-6; AC-1 to AC-6

risk: Only the API was checked; there is no web client yet. The manual walk-through used one resident and did not repeat the cross-community cases by hand.

## Entry 29

artifact: `docs/requirements/traceability.md` (29 rows, AC-1 to AC-29), entries 16 to 29 of this ledger, and the updated report. Commit: the one that adds this entry (its SHA is in the report's table of contents).

tool: Opus, 2026-11-09

prompts: `prompts/14-session-request-2026-11-09.md`; no separate prompt

review: AI checked that every AC has one row, that the eleven S-1 and S-6 test names in the matrix exist, and that every commit since entry 15 is named in an entry. Human review: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) reviewed this change on 2026-11-09 and requested no changes.

checks: `python -m pytest --collect-only -q` lists all eleven matrix test names. Fresh clone, new venv, `pip install -r requirements.txt`, `python -m pytest` → result in the report's section 6e.

evidence: all ACs

risk: The report's evidence and backlog sections were copied from the team's document; if the team edits the report again, the repository copies must be updated by hand, because nothing checks that they match.

## Entry 30

artifact: design-first change for PostgreSQL and the team change: S-1 D12, D16 and D18 and S-6 D32 rewritten; a note added at the top of both gap checks; `AGENTS.md` (storage, test command note), `README.md` (PostgreSQL install, Docker option, test database, team roles), `requirements.txt` (adds `psycopg[binary]>=3.1`), new `docker-compose.yml` and `db/init/01-test-database.sql`, a "Change after the build" section in `docs/plans/S-1-plan.md`, and a "Changes since the proposal" section in `docs/requirements/proposal-followup.md`. Commit `85aa60f`.

tool: Opus, 2026-11-09

prompts: `prompts/27-postgresql-and-team-change.md` (Kundan Singh's request, quoted)

review: AI: following handout 6d, the design doc was changed before any test or code. Only storage decisions changed; no rule (R1 to R5), message, check order or criterion changed, so no acceptance criterion or expected test value needed to change. The gap-check replies were kept word for word, with a note that their SQLite questions refer to the earlier wording. Team change: Matthew Belanger (proposal role: quality and test lead) has left; Kundan Singh holds that role. Human review: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) reviewed this change on 2026-11-09 and requested no changes.

checks: `grep -rn -i sqlite` over `docs/design/S-1.md`, `docs/design/S-6.md`, `AGENTS.md`, `README.md` and `docs/plans/S-1-plan.md`: only the plan's history section mentions SQLite.

evidence: S-1 D12, D16, D18; S-6 D32

risk: The revised D12, D16 and D18 were not gap-checked again; an engineer reading them fresh may still have to guess (for example, how many connections the API may open under load). `docker compose up -d db` was not run in this session (no Docker available); only a locally started PostgreSQL 16 server was used.

## Entry 31

artifact: `tests/conftest.py` (fixture `db_schema` replaces `db_path`: each test gets a new schema in the test database, dropped afterwards, and fails with "PostgreSQL test database not reachable at <URL>" if the server is down) and `tests/helpers.py` (`set_status`, `count_requests` now use `psycopg`). Commit `77a0f32`.

tool: Opus, 2026-11-09

prompts: `prompts/27-postgresql-and-team-change.md`, step 2

review: AI read the diff: no test function and no expected value changed; only the two fixture files did. Human review: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) reviewed this change on 2026-11-09 and requested no changes.

checks: `python -m pytest -x` before the code change: `AttributeError: <module 'app.settings'> has no attribute 'DATABASE_URL'` (expected; the code still used SQLite).

evidence: S-1 D18

risk: The test suite now needs a running PostgreSQL server; on a machine without one every test fails (by design, with the message above), so the 6e result depends on the grader starting the database as the README says.

## Entry 32

artifact: S-1 task 7 (PostgreSQL): `app/settings.py` (`DATABASE_URL`, `DATABASE_SCHEMA` replace `DATABASE_PATH`), `app/db.py` (`psycopg` connection with `search_path`, schema and table creation, `BIGINT GENERATED ALWAYS AS IDENTITY` ids), `app/seed.py`, `app/auth.py`, `app/access.py`, `app/main.py` (`%s` placeholders, `RETURNING`, connections used as context managers; `app.main:app` is now built on first use so importing the module needs no database). Undo point `5a39089`, result commit **`c2540d5`**.

tool: Opus, 2026-11-09

prompts: `prompts/28-task7-postgresql.md`

review: AI read the diff: only the six named files changed; every endpoint keeps its messages and check order. The first full run gave 90 errors with `psycopg.ProgrammingError: the last operation didn't produce records (command status: INSERT 0 1)` from `add_membership`, whose INSERT has no `RETURNING`; `_insert` now fetches a row only when the statement returns one. Manual check: seeded a resident, ran `uvicorn app.main:app` against PostgreSQL, submitted a request with padded spaces (stored trimmed, status Open), listed it, tried an unknown user (`401 "Unknown user"`) and a missing id (`404 "Not found"`); the server log showed no errors, and `psql` showed the stored row. Human review of the diff: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) read it on 2026-11-09 and requested no changes.

checks: `python -m pytest` → 90 passed, 5 skipped (AC-18 to AC-22). After the run, `information_schema.schemata` held 0 leftover `test_` schemas. With `COMMUNITYCONNECT_TEST_DATABASE_URL` pointing at a closed port, the test fails with "PostgreSQL test database not reachable at …".

evidence: S-1 AC-1 to AC-6; D12, D16, D18

risk: Each request opens a new PostgreSQL connection (D16) and there is no connection pool; behaviour under many simultaneous users is untested. Tested only on PostgreSQL 16; versions 14 and 15, which D12 allows, are unverified.

## Entry 33

artifact: this ledger's entries 30 to 33 and the updated report (team note in section 1, revised D12, D16, D18 and D32 in section 5, new 6e output, submitted commit). Commit: the one that adds this entry (its SHA is in the report's table of contents).

tool: Opus, 2026-11-09

prompts: `prompts/27-postgresql-and-team-change.md`

review: AI checked that every commit since entry 29 is named in an entry and that the traceability matrix needs no change (no test was renamed). Human review: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) reviewed this change on 2026-11-09 and requested no changes.

checks: Fresh clone, new venv, `pip install -r requirements.txt`, PostgreSQL 16 running with an empty `communityconnect_test` database, `python -m pytest` → result in the report's section 6e.

evidence: all ACs

risk: The report's design-doc text in section 5 is now a copy of the repository docs that was edited by hand; nothing checks that the two stay the same.


## Entry 34

artifact: commits not yet named by SHA in this ledger: `c3a1b25` (entry 29: traceability matrix and ledger entries 16 to 29), `760d0ae` (entry 33: ledger entries 30 to 33), and `c28860f` (2026-11-09, Kundan Singh, "Updated the DB to postgresql": pushed with GitHub Desktop after unzipping the repository; it changes no content, only the file mode of 28 files from 100755 to 100644, undoing the executable bits set in `42ef893`, entry 16). This entry's own commit is the submitted commit; its SHA is in the report's table of contents and section 6e.

tool: Opus, 2026-11-09 (this entry); `c28860f` was made by hand in GitHub Desktop

prompts: Kundan Singh's request to check the pushed repository before submission (no separate prompt file)

review: AI cloned the repository from GitHub, confirmed that `c28860f` is a child of `760d0ae` with the same file contents (`diff -r` against the local tree: no differences; `git show --summary`: 28 mode changes, 0 lines changed), and checked that every commit in the history is named in some entry. Human review: the team (Kundan Singh, Sandeep Garg, Gustavo Abreu) reviewed this change on 2026-11-09 and requested no changes.

checks: Fresh clone of the commit that adds this entry, new venv, `pip install -r requirements.txt`, PostgreSQL 16 with an empty `communityconnect_test` database, `python -m pytest` → result in the report's section 6e. `python -m pytest --collect-only -q`: all eleven test names in the traceability matrix exist. Every `prompts/` path referenced in this ledger exists.

evidence: none (provenance housekeeping)

risk: The human reviews of entries 19 to 34 are recorded as one review by the whole team, so the ledger does not show which member checked which change.

## Entry 35

artifact: this ledger only: the review fields of entries 19 to 34 now record the team's review instead of a placeholder; entry 2's risk and check fields, and the risk fields of entries 16, 17 and 34, are corrected. Commit `e3b6d14` (entry 34) is named here. The commit that adds this entry is the submitted commit; its SHA is in the report's table of contents and section 6e.

tool: Opus, 2026-11-09

prompts: Kundan Singh's message in the session: the team has reviewed every pending item; the "not yet held" wording in entry 2 was a typo, and the interviews were held on 2026-10-31 and 2026-11-01

review: Kundan Singh reported that Kundan Singh, Sandeep Garg and Gustavo Abreu reviewed every change whose human review was still open (entries 19 to 34) and requested no changes, and confirmed the reviewers named in entries 1 to 9. Entry 2's risk said that no interview had taken place; it now says that the interview notes were not yet in the repository at that commit, which matches the files of 2026-11-03 and the interview dates. Human review: Kundan Singh read the edited entries in this session.

checks: A search of this file finds no placeholder review line and no statement that the interviews had not been held. Fresh clone of the commit that adds this entry, new venv, PostgreSQL 16 with an empty `communityconnect_test` database, `python -m pytest` → result in the report's section 6e.

evidence: none (provenance housekeeping)

risk: Entries 1 to 15 still describe the superseded pre-interview code (bearer tokens, S-2), which no longer exists at the submitted commit; a reader must use the SHAs in those entries to see it.


## Entry 36

artifact: `docs/plans/S-6-plan.md` (implementation plan for AC-18 to AC-22), and updated `AGENTS.md` instructions permitting staged S-6 implementation. Plan commit `bd558d4`.

tool: ChatGPT (GPT-6), 2026-11-19

prompts: User request to prepare the S-6 implementation plan and proceed one acceptance criterion at a time. No separate prompt file verified.

review: The plan records team approval reported by the requester, including Gustavo's approval. It limits implementation to one AC at a time, requires separate file-scope approval, and keeps unresolved policy questions OQ1–OQ5 outside implementation.

checks: Reviewed the plan against `docs/design/S-6.md`, `AGENTS.md`, and the existing acceptance tests. AC-18 was separated from payment processing and settlement. AC-19 through AC-22 were assigned separate implementation stages.

evidence: S-6; AC-18 to AC-22; D1–D34; `docs/plans/S-6-plan.md`.

risk: The plan records reported team approval, but the individual AC approvals and review evidence must be retained separately. Future ACs may require additional files or separate dependency approval.

## Entry 37

artifact: S-6 task 1 (AC-18): `app/db.py`, `app/main.py`, new `app/clock.py`, and `tests/test_s6_payments.py`. Implementation commit **`6b1317f`**.

tool: ChatGPT (GPT-6), 2026-11-19; implementation patch applied and tested locally by Sandeep Garg.

prompts: User request to implement AC-18 using the approved S-6 plan. No separate repository prompt file verified.

review: The implementation adds the `schedules` table, POST and GET payment-schedule endpoints, and a UTC clock. Resident authorization uses `require_resident`; only one schedule is allowed per unit. Input validation follows D12 and D21. The response excludes the stored payment token. The AC-18 test uses a separate fixture without requiring the unimplemented payment processor. 

checks: `python3 -m pytest tests/test_s6_payments.py -k ac18_ -v` → 1 passed, 4 deselected. `python3 -m pytest tests/test_s1_requests.py -v` → 90 passed.

evidence: S-6 AC-18; D7, D10–D12, D21–D24; `tests/test_s6_payments.py::test_ac18_schedule_shown_on_payments_page`.

risk: AC-18 verifies schedule creation and retrieval only. It does not process payments, validate tokens with Stripe, or establish ACH settlement behavior. Duplicate-schedule and invalid-input edge cases are implemented but are not independently covered by the AC-18 acceptance test.

## Entry 38

artifact: AC-18 test activation and regression verification: `tests/test_s6_payments.py` (new `s6_schedule` fixture and removal of only the AC-18 skip marker). Included in commit **`6b1317f`**.

tool: ChatGPT (GPT-6) for test-fixture guidance; Sandeep Garg executed the tests locally, 2026-11-19.

prompts: User request to resolve the AC-18 test fixture dependency on unimplemented AC-19 modules and verify the implementation. No separate prompt file verified.

review: The fixture change isolates AC-18 from `app.processor` and `app.seed.set_dues`. The existing AC-18 assertions were preserved. AC-19 through AC-22 remained skipped. The test changes were reviewed against the requirement not to weaken acceptance criteria.

checks: `python3 -m pytest` → **91 passed, 4 skipped, 1 warning** in 100.09 seconds. `git diff --check` produced no errors. The warning was `StarletteDeprecationWarning` concerning `httpx` and `starlette.testclient`.

evidence: S-6 AC-18; `tests/test_s6_payments.py`; `AGENTS.md` test requirements.

risk: The successful test run covers the implemented AC-18 behavior and S-1 regression tests. AC-19 through AC-22 are skipped and must not be counted as passing. The dependency deprecation warning remains unresolved.

## Entry 39

artifact: AC-18 GitHub integration: feature branch `feature/s6-ac18-payment-schedule`, implementation commit **`6b1317f`**, and merge commit **`e7787de`** (pull request #2).

tool: Git and GitHub, with ChatGPT (GPT-6) verification, 2026-11-19.

prompts: User request to verify that all AC-18 changes were committed and present in `main`. No separate prompt file verified.

review: Verified that the merged `main` branch contains the schedule table, POST and GET endpoints, UTC clock, AC-18 fixture, and enabled AC-18 test. Confirmed that AC-19 through AC-22 remain skipped. The feature branch and merged `main` have identical AC-18 file contents.

checks: GitHub commit and branch comparison confirmed that PR #2 merged AC-18 into `main`. The verified local full test suite reported 91 passed, 4 skipped and 1 warning.

evidence: S-6 AC-18; commit `6b1317f`; merge commit `e7787de`; GitHub PR #2.

risk: GitHub source verification confirms the committed implementation but does not independently execute the test suite. AC-18 does not establish correctness of monthly charging, retry processing, crash recovery, or real payment-provider integration.

## Entry 40

artifact: S-6 AC-19 monthly scheduled payment implementation, including payment persistence, the monthly payment runner, FakeProcessor integration, payment history, and AC-19 test activation. Implementation commit `ce8671e7613b842cbec8b1775a4a725a26afa4a8`. Merged through GitHub PR #3, merge commit `7886408581cb325abb620678b87844c627c6c177`.

tool: ChatGPT (GPT-6), with implementation applied locally by Sandeep Garg, 2026-11-19 to 2026-11-20.

prompts: User request to implement AC-19 using `docs/plans/S-6-plan.md`, one acceptance criterion at a time. No separate repository prompt file verified.

review: The implementation adds monthly scheduled debit processing using FakeProcessor. It persists a Pending payment with an idempotency key before invoking the processor, then records the payment result. It follows the single-runner restriction and does not make real payment transactions. AC-19 was implemented separately from later acceptance criteria.

checks: AC-19 was implemented and merged. Its original AC-specific test output should be taken from the corresponding terminal record. Subsequent regression testing after AC-21 confirmed that AC-19 passed. The full suite at that later checkpoint reported 94 passed, 1 skipped, and 1 warning.

evidence: S-6 AC-19; R1–R3; D25, D28–D32; `docs/plans/S-6-plan.md`; implementation commit `ce8671e`; GitHub PR #3.

risk: FakeProcessor validates the local payment workflow, not Stripe integration or production charging. Concurrent runners are unsupported. The later regression result does not replace the original AC-19 test record.

## Entry 41

artifact: S-6 AC-20 crash-recovery and idempotent replay implementation. Implementation commit `caa65a8b1f098028e33d75b60595dfb516668c77`. Merged through GitHub PR #4, merge commit `b00603295139a9d7535ce83b53de2a5efde66c66`.

tool: ChatGPT (GPT-6), with implementation applied and tested locally by Sandeep Garg, 2026-11-20.

prompts: User request to implement AC-20 following the approved S-6 implementation plan. No separate repository prompt file verified.

review: The implementation supports replaying a Pending payment using the original idempotency key and stored amount. ProcessorUnavailable leaves the payment Pending so a later run can resume it. The implementation avoids creating another payment attempt during replay and remains within the approved FakeProcessor architecture.

checks: AC-20 was implemented and merged. Its original AC-specific test output should be verified from the corresponding terminal record. Subsequent regression testing after AC-21 confirmed that AC-20 passed alongside AC-18 and AC-19.

evidence: S-6 AC-20; D4, D26, D29–D31; `tests/test_s6_payments.py`; implementation commit `caa65a8`; GitHub PR #4.

risk: The test simulates processor interruption using a retained FakeProcessor instance. It does not demonstrate a complete process restart or independently durable external processor state. Concurrent replay remains unverified.

## Entry 42

artifact: S-6 AC-21 manual payment recording and scheduled-charge prevention. Implementation commit `456802fa4a0314333fde7e9807353b5ed44ad3a3`. Merged through GitHub PR #5, merge commit `6b86b5963016a85411426c6cc251323eb5d4bd64`.

tool: ChatGPT (GPT-6), with implementation applied and verified locally by Sandeep Garg, 2026-11-20.

prompts: User request to implement AC-21 following the approved S-6 implementation plan. No separate repository prompt file verified.

review: The implementation records manual Paid payments for valid units and billing months. A previously recorded manual payment prevents a subsequent scheduled charge for that month. Existing AlreadyPaid and PaymentPending behavior was preserved. AC-21 was completed independently of AC-22.

checks: `python3 -m pytest tests/test_s6_payments.py -k "ac21_" -v` → 1 passed, 4 deselected. `python3 -m pytest tests/test_s6_payments.py -k "ac18_ or ac19_ or ac20_" -v` → 3 passed, 2 deselected. `python3 -m pytest` → 94 passed, 1 skipped, 1 warning in 172.84 seconds. AC-22 remained skipped.

evidence: S-6 AC-21; R1, R3, D13, D27; `tests/test_s6_payments.py`; implementation commit `456802f`; GitHub PR #5.

risk: Manual payment before scheduled processing is covered by the acceptance test. Concurrent manual payment and scheduled retry operations have not been demonstrated safe. AC-22 remains unimplemented.

## Entry 43

artifact: Project 2 Claude Code configuration: `CLAUDE.md`, `.claude/settings.json`, `.claude/agents/test-analyst.md`, `.claude/agents/security-reviewer.md`, and `.claude/agents/code-reviewer.md`. Configuration commit `a60f745cf2dcf61a71a5b5942d826b32311d2661`. Merged through GitHub PR #6, merge commit `2d94009ce0d5cea7fae03160ec3635c7d7ea43c9`.

tool: ChatGPT (GPT-6) for configuration guidance; Claude Code 2.1.329 for configuration verification; Sandeep Garg created, committed, and merged the files, 2026-11-20.

prompts: User-approved request to create exactly five Claude Code configuration files without implementing AC-22. Follow-up interactive Claude Code prompt requested verification of the available subagents and active tool restrictions. No separate repository prompt file verified.

review: The configuration establishes project instructions, human-approval gates, a read-only default permission profile, and three specialized subagents. Claude Code recognized test-analyst, security-reviewer, and code-reviewer, each configured with Read, Grep, and Glob tools. GitHub PR #6 contains exactly the five approved configuration files and no application or test changes.

checks: Claude Code reported that all three project subagents were available. The main agent observed that Bash, Edit, Write, and NotebookEdit were unavailable under the project settings. GitHub confirms PR #6 merged into main on 2026-11-20. The merge commit is `2d94009`. No application tests were executed as part of this configuration verification.

evidence: `CLAUDE.md`; `.claude/settings.json`; `.claude/agents/`; GitHub PR #6; configuration commit `a60f745`; merge commit `2d94009`.

risk: The read-only settings also restrict teammates using Claude Code in this repository. Permission configuration was observed but not tested by deliberately attempting a forbidden operation. The current settings do not authorize AC-22 implementation.

## Entry 44

artifact: Project 2 AGENT-01 and AGENT-02 evidence for AC-22 preimplementation analysis. AGENT-01 used three actual Claude Code subagents. AGENT-02 executed Claude Code headlessly and produced structured JSON. Evidence includes the AGENT-01 transcript and `AGENT-02-headless.json`. No application changes were made.

tool: Claude Code 2.1.329 using Claude Opus 5.5, with ChatGPT (GPT-6) assisting with task prompts and result review, 2026-11-20.

prompts: AGENT-01 instructed the main agent to delegate AC-22 test analysis to test-analyst, payment security review to security-reviewer, and design compliance review to code-reviewer. AGENT-02 used `claude -p --output-format json` to analyze the AC-22 retry-date design gap without making changes. Exact prompts were supplied interactively; no repository prompt file verified.

review: AGENT-01 launched all three configured subagents. Test-analyst completed 21 reported tool calls, security-reviewer 14, and code-reviewer 12, totaling 47. The reviewers independently identified missing retry-date persistence, incomplete AC-22 implementation scope, and gaps in test coverage. The main agent consolidated the findings and identified decisions requiring human approval.

AGENT-02 independently identified the missing retry-date field, cross-month retry ambiguity, D18/D25 conflict, and uncertainty about the retry date after a Pending replay. The structured result explicitly reported that no subagents were used in AGENT-02.

checks: AGENT-01 → 3 subagents completed, 47 reported tool calls; no file modifications or shell commands reported. AGENT-02 → `type=result`, `subtype=success`, `is_error=false`, `terminal_reason=completed`, 0 permission denials, 0 subagents spawned, and 0 safety stops. Reported execution duration was 21.411 seconds and estimated API cost was $0.2033224. No application tests were executed during these analysis tasks.

evidence: S-6 AC-22; D15–D18, D25, D32; `docs/design/S-6.md`; `docs/plans/S-6-plan.md`; AGENT-01 transcript; `AGENT-02-headless.json`; headless session ID `7dc62edd-3323-4ba7-87fd-560c02ec6f65`.

risk: AC-22 remains unimplemented and its acceptance test remains skipped. The design lacks a persisted retry-anchor date, and the current implementation plan omits `app/db.py` from the AC-22 file list. Resolving the schema, retry timing, month-boundary behavior, and concurrency questions requires separate human approval. Neither analysis task proves that forbidden tools would be blocked under an attempted violation.

## Entry 45 — AGENT-03: Retrospective Audit of S-6 AC-18 Through AC-21

artifact: `docs/audits/S-6-AC18-AC21-retrospective.md`. Audit commit `c639e82`; merged through GitHub PR #7, merge commit `21887e9`.

tool: Claude Code main agent with three configured subagents (`test-analyst`, `security-reviewer`, `code-reviewer`), assisted by ChatGPT (GPT-6) for review and remediation planning, 2026-11-20.

prompts: AGENT-03 retrospective review of S-6 AC-18 through AC-21. The task requested independent test, security, and code reviews before implementing AC-22.

review: The three subagents reported 67 tool calls and produced 25 consolidated findings. Seven findings were prioritized: F-01, F-02, F-03, F-04, F-05, F-06, and F-23. The audit was reviewed and merged as a documentation-only record. Findings were classified as potential defects, missing test coverage, design inconsistencies, or historical scope issues rather than treating every finding as a confirmed bug.

checks: Read-only analysis using Read, Grep, and Glob. No application code was modified and no tests were executed during the audit. GitHub PR #7 was merged into `main`.

evidence: AGENT-03 audit report; S-6 AC-18 through AC-21; PR #7; commits `c639e82` and `21887e9`.

risk: The audit did not resolve the findings. F-01 concurrency and F-02 Paid-payment checking remain important correctness concerns. AC-22 remains unimplemented.

## Entry 46 — Initial F-23/F-06 Resolution Proposal

artifact: Initial documentation-only proposal to resolve AGENT-03 findings F-23 and F-06. No repository changes were made at this stage.

tool: Claude Code, with ChatGPT (GPT-6) reviewing the proposed decisions, 2026-11-20.

prompts: prompts/46-Initial-F-23F-06-design-review

review: Claude identified inconsistencies involving D18/D25, R4, ACH payment behavior, manual-payment errors, missing dues, and payment amount persistence. It proposed resolving these in `docs/design/S-6.md` and a new design-resolution record. F-06 was identified as requiring historical Git verification.

checks: Documentation and code inspection only. No tests were run or files changed as part of this proposal.

evidence: AGENT-03 F-23 and F-06; `docs/design/S-6.md`; initial resolution proposal.

risk: The initial proposal required further clarification of R4, Pending replay, and ACH limitations before approval.

## Entry 47 — Corrected S-6 Design Decisions

artifact: Revised F-23/F-06 documentation proposal, establishing DR-1, DR-2, DR-2a, DR-ACH, DR-3, DR-4, DR-5, and DR-6.

tool: Claude Code for design analysis; ChatGPT (GPT-6) for independent review, 2026-11-20.

prompts: Follow-up prompts requesting correction of R4, D18, D25, and the treatment of ACH schedules.

review: R4 was narrowed to initial attempt-1 creation for eligible debit and credit schedules. D18 was clarified as defining due timing, while D25 determines the processing action. The unresolved Pending-after-replay case was explicitly documented. ACH automatic charging was deferred until OQ2 is resolved.

checks: Proposed changes were compared against the existing design and reported implementation behavior. No application or acceptance-test changes were authorized.

evidence: S-6 R4, D18, D25, D26, D34; F-23; revised design proposal; final resolution in PR #8.

risk: ACH schedules can be created and displayed but are not automatically charged. Retry behavior remains dependent on AC-22.

## Entry 48 — Verification of F-06

artifact: Historical verification of the AC-18 test-fixture change in commit `6b1317f`. The result is recorded in `docs/reviews/S-6-AGENT-03-design-resolution.md`.

tool: Kundan reviewd using Git in WSL; ChatGPT (GPT-6) assisted with interpreting the evidence, 2026-11-20.

prompts: prompts/48-Incorporate human Git verification

review: Compared the original tests-first commit `e7f9eaa` against AC-18 commit `6b1317f`. The changes consisted of the new `s6_schedule` fixture, removal of the AC-18 skip marker, a test parameter change, and the `s6 = s6_schedule` alias. Existing assertions, expected values, and constants were unchanged. The change was retroactively approved as a one-time historical file-scope exception.

checks:
- `git diff e7f9eaa 6b1317f -- tests/test_s6_payments.py`
- `git log --oneline -- tests/test_s6_payments.py`
- Verification result: PASSED.

evidence: F-06; AC-18; `tests/test_s6_payments.py`; commits `e7f9eaa` and `6b1317f`; DR-6 in PR #8.

risk: The historical change exceeded the original approved file list. Retroactive approval does not authorize future unapproved test modifications.

## Entry 49 — F-23/F-06 Documentation Resolution

artifact: Updated `docs/design/S-6.md` and new `docs/reviews/S-6-AGENT-03-design-resolution.md`. Implementation commit `454df79`; GitHub PR #8, merge commit `45cfc4b`.

tool: Claude Code prepared the proposed documentation patch; Sandeep applied and committed the approved changes using Git/WSL. ChatGPT (GPT-6) reviewed the resulting documents.

prompts: prompts/49-Final R4Pending clarification

review: The final documentation incorporated DR-1, DR-2, DR-2a, DR-ACH, DR-3, DR-4, DR-5, and DR-6. It aligned R4, D18, D25, manual-payment errors, nullable dues, and payment amount persistence. The resolution record documents F-06 verification as PASSED and the historical fixture change as retroactively approved. No application code or tests were changed.

checks: The original generated patch failed `git apply --check` because its context did not match `docs/design/S-6.md`. A corrected patch was subsequently prepared and the documentation changes were committed. GitHub PR #8 confirms exactly two changed files and a successful merge into `main`. No application tests were run as part of this documentation-only change.

evidence: S-6 design; F-23; F-06; PR #8; commits `454df79` and `45cfc4b`.

risk: F-02, F-08, and F-25 remain outside the resolution. The documentation still contains outdated implementation/test-status wording. The resolution does not implement AC-22.

## Entry 50 — Restricted Claude Patch-Generation Workflow

artifact: `CLAUDE.md` and `.claude/settings.json`. Configuration commit `8f8ecf0`; incorporated into `main` through integration commit `f1de0ec`.

tool: Sandeep edited the project configuration using WSL; Claude Code tested the permission boundary and generated the documentation patch; ChatGPT (GPT-6) assisted with configuration and workflow review.

prompts: prompts/50-Documentation implementation authorization.md, Claude patch-output authorization and permission-verification prompts, followed by the F-23/F-06 patch-generation request. Retain the exact prompts and Claude permission-denial reports as historical evidence.

review: The initial configuration denied Write because the permission rule did not match the attempted operation. The configuration was corrected to allow `Edit(./agent-patches/**)` while retaining `dontAsk` and denying Bash and NotebookEdit. `CLAUDE.md` was updated to authorize creation of new patch files only in `agent-patches/`, The permission configuration was committed separately from the design documentation.

checks: The first Write attempt was denied in `dontAsk` mode. After permission changes, Claude generated a patch file, as evidenced by the subsequent `git apply --check` attempt. The original patch had a context mismatch; the documentation was later successfully committed. GitHub commit `8f8ecf0` contains only the two configuration files.

evidence: `CLAUDE.md`; `.claude/settings.json`; commit `8f8ecf0`; integration commit `f1de0ec`; generated F-23/F-06 patch workflow.

risk: The scoped Edit permission is not a strict create-only guarantee and may allow overwriting files within the patch directory. `agent-patches/` was added to .gitignore in 9822cc3.

## Entry 51 — AGENT-03 F-02 Paid-Payment Guard Remediation

artifact: `app/payments.py` and `tests/test_s6_payments.py`. Implementation commit: d575033

tool: Claude Code prepared the restricted unified patch; ChatGPT (GPT-6) reviewed the proposed change; human reviewer applied the patch and ran the tests locally, 2026-11-21.

prompts: prompts/51-s6-fix-AGENT-03 F-02.md, AGENT-03 F-02 investigation followed by human-approved minimal implementation and regression-test preparation. Claude created `agent-patches/AGENT-03-F02-paid-guard.patch` without directly editing application files.

review: Added `db.has_paid_payment()` before `db.latest_payment()` in the due-schedule loop. Any existing Paid payment for the same unit and billing month now increments `skipped` and prevents another processor call. Added six regression tests covering an earlier Paid row followed by Failed, Paid with Pending, manual payment after decline, repeated processing, different billing months, and different units. Existing acceptance-test assertions were preserved. F-01 concurrency and AC-22 retries remain outside scope.

checks:
- `python3 -m pytest tests/test_s6_payments.py -v` → 10 passed, 1 skipped, 1 warning in 39.12 seconds.
- `python3 -m pytest` → 100 passed, 1 skipped, 1 warning in 194.79 seconds.
- AC-18 through AC-21 passed.
- All six new F-02 regression tests passed.
- AC-22 remains skipped.

evidence: AGENT-03 F-02 investigation; `app/payments.py`; `tests/test_s6_payments.py`; implementation commit d575033.

risk: The Paid-payment guard is not atomic with processor charging. Concurrent manual and scheduled payment operations may still create an external double-charge risk (F-01). The new tests do not establish concurrency safety. AC-22 retry processing remains unimplemented.

## Entry 52 — AGENT-03 F-01 and F-03 Payment Safety Remediation

Artifact: `app/db.py`, `app/payments.py`, `tests/test_s6_payments.py`.

Tool: Claude Code (combined investigation and implementation preparation); ChatGPT GPT-6 (review); human reviewer (application and testing).

Prompt: `prompts/52-s6-fix-AGENT-03-F01-F03.md` — Combined F-01 concurrency and F-03 crash-recovery remediation. Claude was instructed to preserve existing acceptance tests, follow the approval-first workflow, and avoid unauthorized repository changes.

Review: F-01 introduced database-level protection for concurrent manual and scheduled payment operations. F-03 strengthened crash-recovery testing to verify Pending persistence, idempotency-key reuse, original payment amount, and prevention of duplicate attempts. Three regression tests were added without modifying existing acceptance-test assertions.

Checks:
- S-6 tests: 13 passed, 1 skipped, 1 warning (37.39 seconds).
- Full regression suite: 103 passed, 1 skipped, 1 warning (214.85 seconds).
- AC-18 through AC-21 passed.
- All three new F-01/F-03 regression tests passed.
- AC-22 remains skipped.

Evidence: Committed changes to `app/db.py`, `app/payments.py`, and `tests/test_s6_payments.py`; saved Prompt 52; implementation commit 8b04c21; pytest results recorded above.

Risk: The concurrency protection follows the single-runner assumption (D32). Multiple concurrent scheduled-payment runners are not covered. OQ5 remains unresolved.

Decision: F-01 and F-03 remediation accepted under the documented design assumptions, based on successful regression testing.

## Entry 53 — AGENT-03 F-04, F-05 and F-25 Remediation

artifact: `app/access.py`, `app/main.py`, `tests/test_s6_payments.py`, `docs/design/S-6.md`.

tool: Claude Code prepared the implementation proposal and coordinated security-reviewer, test-analyst and code-reviewer reviews. ChatGPT (GPT-6) assisted with review decisions. Human reviewer approved, applied and tested the changes.

prompts: `prompts/53-s6-AGENT-03 F-04 F-05 F-25.md` — Combined remediation, independent review and approved v2 revision.

review: F-04 added negative and authorization regression coverage. F-05 centralized payment-viewing authorization in `app/access.py`, preserving community isolation and documented role restrictions. F-25 corrected outdated S-6 implementation-status wording. Reviewer recommendations strengthened cross-community tests, clarified documentation and avoided encoding unresolved design decisions.

checks:
- `python3 -m pytest tests/test_s6_payments.py -v` — 79 passed, 1 skipped, 1 warning in 190.49 seconds.
- `python3 -m pytest` — 169 passed, 1 skipped, 1 warning in 348.57 seconds.
- AC-18 through AC-21 passed.
- AC-22 remains skipped.
- No test failures.

evidence: Committed application code, regression tests, S-6 design documentation, saved Prompt 53 and implementation commit cbf56d6.

risk: AC-22 retry behavior remains unimplemented. OQ2, OQ4 and OQ5 remain unresolved. The resident-without-unit case now fails closed with 404. Some stale wording outside the approved file scope remains for a separate cleanup.

decision: Accept F-04, F-05 and F-25 remediation based on the successful focused and full regression tests, subject to final commit review.

## Entry 54 — S-6 AC-22 Scheduled Payment Retry Implementation

Date: 2026-11-22

Branch: `fix/agent03-ac22-payment-retry`

Commit: `719aecc` — `fix(s6): implement AC-22 scheduled payment retries`

Task: Implement AC-22 scheduled payment retries while preserving the existing S-6 payment protections and acceptance criteria.

Tool: Claude Code prepared the implementation patches and coordinated independent security, test and code reviews. ChatGPT (GPT-6) assisted with reviewing findings and approving corrective decisions. The human reviewer applied the final patch, ran the tests and committed the implementation.

Prompts: Prompts 54–59 — AC-22 investigation, implementation, independent reviews, revisions and final patch correction.

Review: The implementation introduces configurable retry delay and maximum-attempt settings, records the actual failure date using `failed_on`, and rechecks retry eligibility under the unit-row lock. It preserves payment idempotency, Pending replay behavior, manual-payment protections and existing payment-state rules. The final review addressed SF-1 through SF-7 without expanding the approved scope.

Tests: `python3 -m pytest tests/test_s6_payments.py -v` — 107 passed, 1 warning. `python3 -m pytest` — 197 passed, 1 warning, 0 skipped. The existing AC-22 acceptance test is now enabled and passes.

evidence: `app/settings.py`, `app/db.py`, `app/payments.py`, `tests/test_s6_payments.py`, `docs/design/S-6.md` — committed AC-22 implementation, retry configuration, failure-date migration, payment-state safeguards, regression tests, and updated design documentation (commit `719aecc`).

Risk: D35 documents an accepted residual risk under D32. If the single-runner assumption is violated, a conflicting processor result can leave a payment recorded as Failed even when an external charge succeeded, potentially allowing a duplicate charge on a later retry. Conflict reconciliation remains outside this implementation.

Status: AC-22 implemented and tests passed. Implementation commit `719aecc` and documentation/evidence commit `1f820df` are merged into `main` (merge commit `5c87562`). The D32/D35 residual risk recorded above remains open.

### Entry 55 — Milestone 2 Completion Audit (Prompt 62)

Artifact: docs/audits/Milestone2-Completion-Audit.md

Tool: Claude Code, main agent (read-only audit).

Prompts: prompts/62-Milestone-2-Completion.md

Review: Reviewed the audit and identified missing Milestone 2 deliverables. Prioritized mandatory requirements over optional AGENT-03 improvements.

Checks: Repository and documentation inspection only. No tests or shell commands were run by Claude.

Evidence: docs/audits/Milestone2-Completion-Audit.md

Risk: Missing deliverables remain incomplete. The historical red-test sequence still needs to be addressed.

### Entry 56 — Policy and Agent Configuration Preparation (Prompt 64)

Artifact: Proposed S-6 policy decisions, AGENTS.md, CLAUDE.md, subagent instructions, and .claude/settings.json configuration.

Tool: Claude Code, main agent (read-only analysis).

Prompts: prompts/64-Milestone-2-Completion.md

Review: Reviewed and approved OQ1–OQ5. Subsequently approved the three named settings. Agent configuration changes have not yet been applied.

Checks: Design, requirements, and configuration inspection only. No tests or shell commands were executed.

Evidence: Claude's Prompt 64 response and the approved decisions recorded in docs/design/S-6.md.

Risk: Agent configurations and permission-denial evidence remain incomplete.

### Entry 57 — S-6 Open Questions and Policy Finalization (Prompts 65–68)

Artifact: docs/design/S-6.md; agent-patches/AGENT-04-S6-open-questions.patch; agent-patches/AGENT-05-S6-policy-finalization-v2.patch.

Tool: Claude Code, main agent (patch preparation); human applied patches.

Prompts: prompts/65-Finalize-S-6-Open-Questions.md and follow-up instructions for Prompts 66–68.

Review: Approved OQ1–OQ5 and confirmed consistency with existing behavior. Approved RETRY_DELAY_DAYS = 3 calendar days, MAX_PAYMENT_ATTEMPTS = 2 total attempts, and DUES_AMOUNT_CENTS = 18500 for Mountain Ridge demonstration data. Reviewed the corrected AGENT-05 v2 patch.

Checks: AGENT-04 passed git apply --check. Both patches were applied by the human. No application tests were run for these documentation changes. Final git diff --check remains pending.

Evidence: docs/design/S-6.md and the AGENT-04 and AGENT-05-v2 patch files.

Risk: Independent Gap Check 2, acceptance-test locking, and final test evidence are still pending.

### Entry 58 — Independent S-6 Gap Check 2 (Prompt 69)

Artifact: docs/design/S-6-gap-check-2.md

Tool: Claude Code, main agent in a fresh session (read-only review).

Prompts: prompts/69-Execute-S-6-Gap-Check.md

Review: Independent gap check completed against S-6 design and referenced requirements. Human triage is pending.

Checks: Read-only document inspection. No commands or tests were run.

Evidence: Full Gap Check 2 response in docs/design/S-6-gap-check-2.md (54 findings). This file was committed in 71e0faa7dfa37348e1e45ba37b08e5f1c52b2026.

Risk: Potential contradictions in retry rules, ACH scope, acceptance-test wording, and remaining implementation boundaries require triage before acceptance-test locking.

### Entry 59 — S-6 Gap Check 2 Triage (Prompt 70)

Artifact: S-6 Gap Check 2 triage of 54 findings and approved documentation decisions.

Tool: Claude Code, main agent (read-only analysis and patch preparation).

Prompts: prompts/70-Milestone-2-Gap-Check.md

Review: Reviewed the findings and approved the recommended decisions for AC-18, ACH scope, future-month payments, replay counting, documentation clarifications, and deferred limitations.

Checks: Claude inspected design, requirements, code, and tests; no application tests or shell commands were run by Claude. The resulting design and backlog changes are present in commit 71e0faa7dfa37348e1e45ba37b08e5f1c52b2026. Local patch-check output was not independently captured.

Evidence: docs/design/S-6-gap-check-2.md and human decisions in LEDGER.md. Design and backlog changes: commit 71e0faa7dfa37348e1e45ba37b08e5f1c52b2026. Prompt 70 and 71 files and ledger updates: commit c964c2f3aea320db48d2626533b4297dbec4410b. The Prompt 70 response was reviewed in Claude Code but was not separately saved.

Risk: The documentation changes are committed, but application tests and acceptance-test audit/locking remain outstanding.

### Entry 60 — Finalize S-6 Gap Check Decisions (Prompt 71)

Artifact: S-6 design and requirements documentation updates for approved Gap Check 2 decisions.

Tool: Claude Code, main agent (read-only inspection and patch preparation).

Prompts: prompts/71-Finalize-S-6-Gap-Check-Decisions.md

Review: Reviewed the proposed AC-18 amendment, ACH scope limitation, future-month payment behavior, replay counting limitation, and remaining design clarifications. All recommended policy decisions were approved by the human during the Prompt 70–71 review; the exact local calendar date should be confirmed before assigning a date, because related records use November 23, 2026.

Checks: Claude inspected relevant documentation and code; no application tests or shell commands were run by Claude. The resulting S-6 design and backlog changes are present in commit 71e0faa7dfa37348e1e45ba37b08e5f1c52b2026. Local patch-validation output was not independently captured.

Evidence: docs/audits/Prompt-71-Claude-reply.md and human decisions in LEDGER.md. Design/backlog updates: commit 71e0faa7dfa37348e1e45ba37b08e5f1c52b2026. Saved Prompt 71 reply and ledger updates: commit c964c2f3aea320db48d2626533b4297dbec4410b.

Risk: The historical patch-format concern was resolved by the committed documentation changes. Acceptance tests have not yet been moved to tests/acceptance/ or locked.; test execution and Milestone 2 evidence are outstanding.

### Entry 61 — S-6 Traceability Documentation Update (Prompt 72)

Artifact: docs/requirements/traceability.md.

Tool: Claude Code, main agent (patch preparation); human verification and application.

Prompts: prompts/72-Update-S-6-Traceability-Doc.md.

Review: Reviewed the proposed correction to outdated Milestone 1 statements. Confirmed that S-6 implementation status, settled OQ1–OQ5 decisions, the human-approved AC-18 JSON amendment, and deferred ACH settlement are documented without changing evidence IDs, AC IDs, or test paths.

Checks: GitHub confirms that the traceability correction was committed in 6bf470969b2c0e4cc2ccb0ac34f5c9cc1b8cdaba. The terminal output of git apply --check and git diff --check was not provided for independent verification. Claude did not run application tests.

Evidence: docs/requirements/traceability.md (committed with Entry 61 in 6bf470969b2c0e4cc2ccb0ac34f5c9cc1b8cdaba). The local proposed patch is agent-patches/AGENT-08-S6-traceability-v2.patch; its GitHub commit status was not verified.

Risk: Acceptance tests have not yet been moved to tests/acceptance/ or locked. Test execution and final Milestone 2 evidence remain pending.

### Entry 62 — Milestone 2 Agent Configuration (AGENT-09)

Artifact: `AGENTS.md`, `CLAUDE.md`, `.claude/settings.json`, `.claude/agents/test-writer.md`, `.claude/agents/reviewer.md`, and `requirements.txt`.

Tool: Claude Code main agent (patch preparation); human (patch application and verification).

Prompts: `prompts/73-Milestone-2-Agent-Config-Audit.md` and `prompts/74-Prepare-Milestone-2-Agent-Config-patch.md`.

Review: Human reviewed the configuration audit and approved the bounded AGENT-09 patch. The corrected v2 patch was verified as already applied using `git apply --reverse --check` (exit code 0). The configuration preserves the patch-only workflow and adds test and coverage commands, explicit permission restrictions, and two required subagents.

Checks: `git diff --check` passed. `python -m pytest` passed 197/197 tests in 678.02 seconds. Coverage run passed 197/197 tests in 470.64 seconds, with 93.55% total branch-aware coverage, exceeding the 80% requirement. One nonblocking Starlette deprecation warning occurred.

Evidence: Terminal test and coverage outputs; AGENT-09-v2 patch; configuration files. Commit SHA, 6b42c67d9ade772ec864bffb76b0d67023d5281c

Risk: Fresh-clone verification and runtime permission-denial evidence remain outstanding. Acceptance tests have not yet been audited and locked.

### Entry 63 — Milestone 2 S-6 Acceptance-Test Relocation and Verification (Prompts 75–77)

Artifact: `tests/acceptance/__init__.py`, `tests/acceptance/s6_support.py`, `tests/acceptance/test_s6_acceptance.py`, `tests/test_s6_payments.py`, `docs/design/S-6.md`, `docs/requirements/traceability.md`, `AGENTS.md`, and `CLAUDE.md`.

Tool: Claude Code main agent (read-only audit, patch preparation and static verification); `test-writer` subagent (read-only acceptance-test audit); ChatGPT GPT-6 (review and workflow guidance); human reviewer (patch application and test execution).

Prompts: `prompts/75-Milestone-2-Acceptance-Test-Audit.md`, `prompts/76-Prepare-S-6-Acceptance-Test.md`, and Prompt 76A verification follow-up. Prompt 77 prepared the documentation synchronization patch.

Review: The Prompt 75 audit confirmed that all 11 S-1 and S-6 acceptance criteria had corresponding tests without skip or xfail markers. The human approved moving only the five S-6 acceptance tests (AC-18 through AC-22) into `tests/acceptance/`. AGENT-10 preserved their assertions and expected values, corrected the outdated AC-18 comment, and introduced processor-state cleanup in the shared `s6` fixture. All S-6 regression tests remained in `tests/test_s6_payments.py`. AGENT-11 synchronized the documentation and traceability paths without changing requirements or business rules. The tests have not yet been locked.

Checks:
- `git apply --check agent-patches/AGENT-10-S6-acceptance-organization.patch` — passed.
- `python -m pytest --collect-only -q tests/acceptance` — 5 tests collected in 0.45 seconds.
- `python -m pytest tests/acceptance -v` — 5 passed, 1 warning, in 13.02 seconds.
- `python -m pytest` — 197 passed, 1 warning, in 415.98 seconds.
- `python -m pytest --cov=app --cov-branch --cov-report=term-missing --cov-fail-under=80` — 197 passed, 1 warning, in 458.07 seconds.
- Total branch-aware coverage: 93.55%, exceeding the required 80%.
- `git grep -n "test_s6_payments.py::test_ac" -- docs AGENTS.md CLAUDE.md` — no matches.
- Documentation lock-status search confirmed that acceptance tests are described as not yet locked.

Evidence: `agent-patches/AGENT-10-S6-acceptance-organization.patch`, `agent-patches/AGENT-11-S6-acceptance-docs.patch`, human-provided pytest outputs, and `evidence/m2-acceptance-relocation-tests.md`. The agent prepared the patches; all reported test results came from human-executed commands. Commit SHA, 7104eed.

Risk: The acceptance tests pass but are not yet locked at `m2-tests-locked`. The historical pre-implementation red-run evidence has not been captured. Runtime permission-denial verification and the reviewer-subagent conflict remain outstanding. The shared `tests/conftest.py` dependency must also be protected when the acceptance-test lock is established.

Decision: Accept the AGENT-10 acceptance-test relocation and AGENT-11 documentation synchronization based on the successful human test results. Proceed with evidence preservation and acceptance-test locking after completing the remaining checks.

### Entry 64 — Milestone 2 Historical RED Reconstruction (Prompt 78)

Artifact: `evidence/red.txt`; isolated Git worktree `../cc-red-bd558d4`.

Tool: Claude Code main agent (read-only historical audit); ChatGPT GPT-6 (review and procedure guidance); human reviewer (Git verification, isolated worktree preparation and test execution).

Prompt: `prompts/78-Milestone-2-Historical-Red-Test-Evidence-Audit`.

Review: The historical commit `bd558d45f96689eb6e774426e580a038c4fa113d` was verified as the pre-implementation S-6 baseline. Git ancestry confirmed that `6b1317f` was the first subsequent S-6 implementation commit. The baseline lacked the S-6 feature modules, including `app/clock.py`. The current acceptance-test files from commit `7104eed` were used for a retrospective reconstruction against this baseline.

Checks:
- `git rev-parse --verify 'bd558d4^{commit}'` — succeeded.
- `git log --oneline --ancestry-path bd558d4..6b1317f` — returned only `6b1317f`.
- `git ls-tree -r --name-only bd558d4 -- app tests pytest.ini requirements.txt` — confirmed the historical application file listing did not contain `app/clock.py`, `app/processor.py` or `app/payments.py`.
- `git diff --stat bd558d4 7104eed -- tests/conftest.py tests/helpers.py tests/__init__.py pytest.ini` — no differences reported.
- `python -m pytest -v tests/acceptance/test_s6_acceptance.py` — 5 setup errors, 1 warning, in 9.45 seconds.

Evidence: `evidence/red.txt` contains the captured pytest output. All five tests encountered `ImportError: cannot import name 'clock' from 'app'` during fixture setup. The test bodies and their assertions were not executed.Commit SHA, 740fce4.

Risk: This is retrospective reconstruction, not a historical test-first RED run. The five results are setup errors rather than failed acceptance assertions, so the reconstruction does not establish that the original development followed RED–GREEN–REFACTOR. The acceptance-test lock remains pending.

Decision: Retain the raw reconstruction output as accurately labeled historical evidence. Do not report the five errors as five failed assertions or claim that the required RED–GREEN development order was followed.

### Entry 65 — Milestone 2 Acceptance-Test Permission Lock (Prompt 79)

Artifact: `agent-patches/AGENT-13-M2-acceptance-lock-config.patch`; `.claude/settings.json`; `AGENTS.md`; `CLAUDE.md`; `evidence/permission-denied.md`.

Tool: Claude Code main agent (patch preparation and permission-enforcement attempt); ChatGPT GPT-6 (review and verification guidance); human reviewer (patch application, configuration validation and integrity checks).

Prompt: `prompts/79-Milestone-2-Acceptance-Test-Lock-Config.md`.

Review: AGENT-13 prepared a patch adding five explicit Edit deny rules covering the S-6 acceptance tests, shared fixtures, package initialization files, root conftest.py and pytest.ini. The human applied the patch. The existing patch-only workflow was preserved.

Checks:
- `git diff --check` — passed.
- JSON validation of `.claude/settings.json` — passed.
- All five required Edit deny rules — confirmed.
- Claude Code `/permissions` — displayed the required restrictions.
- Attempted Edit of `tests/acceptance/test_s6_acceptance.py` — denied by the tool.
- Post-denial SHA-256 verification — passed.
- Post-denial Git diff verification — passed.

Evidence: Claude Code returned `<tool_use_error>File is in a directory that is denied by your permission settings.</tool_use_error>`. The attempted edit was not permitted. The verification record is `evidence/permission-denied.md`.Commit SHA, b46269f.

Risk: Claude Code permission rules do not protect against human edits, externally applied patches or every possible indirect modification. The reviewer-agent naming conflict also requires final confirmation.

Decision: Accept the observed Edit-tool denial as evidence that the configured restriction is enforced for the tested path. Complete the remaining integrity and reviewer checks before creating `m2-tests-locked`.

### Entry 66 — Milestone 2 GREEN Evidence Audit and Verification (Prompt 80)

Artifact: `evidence/green.txt`; `prompts/80-Milestone-2-GREEN-REFACTOR-Evidence-Audit.md`; `LEDGER.md`.

Tool: Claude Code main agent (read-only historical audit); ChatGPT GPT-6 (review guidance); human reviewer (test execution and verification).

Prompt: `prompts/80-Milestone-2-GREEN-REFACTOR-Evidence-Audit.md`.

Review: AGENT-14 examined the S-6 implementation history, acceptance-test lock, and existing RED/GREEN/REFACTOR evidence. The audit found that the implementation was already complete before the acceptance-test lock and that no historical commit cleanly established a separately tested, behavior-preserving production refactor. The human approved capturing fresh GREEN evidence against the locked implementation.

Checks:
- `python -m pytest tests/acceptance -v` — 5 passed, 1 warning, 12.58 seconds.
- `python -m pytest --cov=app --cov-branch --cov-report=term-missing --cov-fail-under=80` — 197 passed, 1 warning, 446.59 seconds.
- Branch-aware coverage — 93.55%, exceeding the 80% threshold.
- Acceptance-test integrity comparison against `m2-tests-locked` — to be verified before tagging.

Evidence: `evidence/green.txt` contains the raw pytest output from both successful verification runs.Commit SHA, 74bb7fc.

Risk: GREEN verification confirms that the already implemented system passes the locked tests. It does not establish that the implementation was developed after the lock. Historical RED reconstruction produced setup errors rather than failing assertions. REFACTOR evidence remains incomplete.

Decision: Accept the successful tests and coverage as GREEN verification evidence. Preserve the locked acceptance tests without modification. Commit the evidence and ledger entry, verify protected-file integrity, and create `m2-green` after the checks pass. Perform any approved refactor separately afterward.

### Entry 67 — Milestone 2 Behavior-Preserving REFACTOR (Prompt 81)

Artifact: `app/payments.py`; `agent-patches/AGENT-15-M2-refactor.patch`; `evidence/refactor.txt`; `prompts/81-Milestone-2-Controlled-Refactor.md`.

Tool: Claude Code main agent (patch preparation); ChatGPT GPT-6 (patch review); human reviewer (patch application, test execution and verification).

Prompt: `prompts/81-Milestone-2-Controlled-Refactor.md`.

Review: AGENT-15 identified duplicated payment-outcome counting logic in the two processing loops of `run_due_payments()`. The agent prepared a minimal patch introducing the private `_count_outcome()` helper and consolidating the three result counters into a dictionary. The human reviewed and applied the patch. The change preserved the public `RunResult` interface, payment processing order, idempotency, retry timing, database operations and exception behavior.

Checks:
- `git apply --check` — passed.
- `git diff --check` — passed.
- S-6 payment tests — 102 passed, 1 warning, 229.10 seconds.
- S-6 acceptance tests — 5 passed, 1 warning, 12.39 seconds.
- Full suite with branch-aware coverage — 197 passed, 1 warning, 457.04 seconds.
- Branch-aware coverage — 94.34%, exceeding the required 80%.
- Protected-file comparison against `m2-tests-locked` — passed (`PROTECTED-UNCHANGED`).

Evidence: `evidence/refactor.txt` contains the raw pytest output for the focused payment tests, locked acceptance tests and full coverage run.Commit SHA, 35df1d9.

Risk: The refactor replaces separate integer counters with a dictionary, creating a small risk of counter-key errors. The successful regression and acceptance tests provide evidence that the expected behavior is preserved. The refactor does not establish that the earlier GREEN implementation was developed after the acceptance-test lock.

Decision: Accept the behavior-preserving refactor and its successful verification. Commit the implementation, patch, prompt, evidence and ledger entry without changing either existing milestone tag.

### Entry 68 — Milestone 2 Hypothesis Property-Based Testing (Prompt 82)

Artifact: `tests/test_s6_properties.py`; `requirements.txt`; `evidence/properties.txt`; `agent-patches/AGENT-16-M2-hypothesis-properties.patch`; `agent-patches/AGENT-16-M2-hypothesis-dependency.patch`; `prompts/82-Milestone-2-Hypothesis-Properties.md`.

Tool: Claude Code main agent (patch preparation); ChatGPT GPT-6 (patch review); human reviewer (patch application, test execution and verification).

Prompt: `prompts/82-Milestone-2-Hypothesis-Properties.md`.

Review: AGENT-16 prepared two Hypothesis property-based tests for existing S-6 payment behavior. The first verifies payment idempotency across generated due dates, residents and repeated payment-processing runs within a billing month. The second verifies retry timing across generated delay values, due dates and early-run offsets. Each generated example uses an isolated PostgreSQL schema, deterministic fake processor and restored application settings. The human reviewed and applied the patches. Hypothesis was added to requirements.txt for reproducibility.

Checks:
- Both patch applicability checks passed.
- Payment idempotency property — 10 passing examples, 0 failing, 0 invalid.
- Retry timing property — 10 passing examples, 0 failing, 0 invalid.
- Focused property tests — 2 passed, 1 warning, 32.72 seconds.
- Full test suite — 199 passed, 1 warning, 390.59 seconds.
- Branch-aware coverage — 94.34%, exceeding the required 80%.
- Protected-file comparison against m2-tests-locked — passed (PROTECTED-UNCHANGED).

Evidence: `evidence/properties.txt` contains the raw focused Hypothesis statistics and full-suite coverage output.Commit SHA, 1573ae3.

Risk: Each Hypothesis example creates a database schema, increasing test runtime and requiring an available PostgreSQL test database. The tests exercise bounded generated examples rather than exhaustively proving the properties.

Decision: Accept the two property-based tests and their successful verification. Preserve the locked acceptance tests and existing GREEN/REFACTOR tags. Commit the property tests, dependency, prompts, patches, evidence and ledger entry as a separate milestone activity.

### Entry 69 — Milestone 2 Mutation-Testing Plan (Prompt 83, AGENT-17)

Artifact: `prompts/83-Milestone-2-Mutation-Testing-Plan.md`. The AGENT-17 plan response is not saved as a separate file.

Tool: Claude Code main agent, read-only, no subagents (AGENT-17); human reviewer (review and approval of the plan). Additional AI review beyond the recorded Claude Code and human review was not verified.

Prompts: `prompts/83-Milestone-2-Mutation-Testing-Plan.md`.

Review: AGENT-17 found mutmut 3.8.1 installed in `.venv` but not listed in `requirements.txt`, and compatible with the Python 3.12.3 environment. It read the installed mutmut source to confirm the configuration keys and command-line syntax. It found that the retry-delay comparison is in `app/db.py::_retry_allowed`, not in `app/payments.py`, and proposed mutating `app/payments.py` together with `db._retry_allowed`. The plan compared Baseline A (regression and acceptance tests) with Baseline B (A plus the Hypothesis properties) on one fixed mutant set. It required a clean `mutants/` workspace before each baseline, one worker, and the isolated test database. It also flagged that the handout's `mutation-before.txt`/`mutation-after.txt` naming differs from the A/B comparison.

Checks: Read-only repository and tool-source inspection only. No mutation runs and no tests.

Evidence: Artifact commit SHA, 0f000db (`prompts/83-Milestone-2-Mutation-Testing-Plan.md`). The prompt was committed after the activity, so this commit does not show when the agent ran. This activity produced no configuration or code. The activity was first recorded in the combined Entry 69, committed in 0f000db. Activity date: 2026-11-23.

Risk: The plan's predictions of which mutants would be killed were not verified at this stage. The agent's response is not preserved in the repository.

Decision: The human approved creating `pyproject.toml`, adding `mutants/` to `.gitignore`, adding `mutmut>=3.8,<4` to `requirements.txt`, and keeping the A/B comparison evidence separate from the handout-oriented before/after evidence (approvals recorded in Prompt 84).

### Entry 70 — Milestone 2 Mutmut Configuration and Pilot (Prompt 84, AGENT-18)

Artifact: `pyproject.toml`; `.gitignore`; `requirements.txt`; `agent-patches/AGENT-18-M2-mutmut-config.patch`; `agent-patches/AGENT-18-M2-mutmut-gitignore.patch`; `agent-patches/AGENT-18-M2-mutmut-dependency.patch`; `evidence/mutation-pilot.txt`; `evidence/mutation-pilot-extended.txt`; `prompts/84-Milestone-2-Mutation-Configuration.md`.

Tool: Claude Code main agent, no subagents (AGENT-18, patch preparation); human reviewer (patch application and pilot execution). Additional AI review beyond the recorded Claude Code and human review was not verified.

Prompts: `prompts/84-Milestone-2-Mutation-Configuration.md`.

Review: AGENT-18 prepared three separate patches. The first creates `pyproject.toml` with `[tool.mutmut]`: `source_paths = ["app"]`, `only_mutate = ["app/payments.py", "app/db.py"]`, `also_copy = ["pytest.ini"]`, and a test selection of `tests/test_s6_payments.py` and `tests/acceptance`. The second adds `mutants/` to `.gitignore`. The third adds `mutmut>=3.8,<4` to `requirements.txt`. AGENT-18 confirmed the mutant-name format from mutmut's source and designed a nine-mutant pilot: mutants `_1` to `_3` of `_count_outcome`, `run_due_payments` and `db._retry_allowed`, with one worker and the test database. Only `_retry_allowed` mutants were taken from `app/db.py`, because it runs no SQL. The human reviewed and applied the patches.

Checks:
- Mutant generation — 2 files mutated, 8 ignored; 603 mutants generated.
- First pilot run — 3 of 3 mutants killed.
- Extended pilot run — 6 of 6 mutants killed, so 9 of 9 overall; mutmut warned that 4 non-Python files had changed and kept cached results.

Evidence: Artifact commit SHAs: 9474ad4 (`pyproject.toml`, `.gitignore`, `requirements.txt`); 0f000db (`evidence/mutation-pilot.txt`, `evidence/mutation-pilot-extended.txt`, the prompt); f1b56c0 (the three AGENT-18 patch files). The pilot evidence files are timestamped 02:18 and 02:22, before 9474ad4 (02:35), which suggests the pilot ran on the applied but not yet committed configuration. That is inferred from file times, not recorded in the evidence. The activity was first recorded in the combined Entry 69, committed in 0f000db. Activity date: 2026-11-23.

Risk: The pilot covered only the first three mutants of each function. The extended pilot reused the cached `mutants/` workspace.

Decision: Accept the configuration and the 9/9 pilot. Proceed to a controlled selection of 30 mutants.

### Entry 71 — Milestone 2 Controlled Mutation Comparison, Baselines A and B (Prompt 85, AGENT-19)

Artifact: `evidence/mutation-selected-diffs.txt`; `evidence/mutation-baseline.txt`; `evidence/mutation-properties.txt`; `prompts/85-Milestone-2-Controlled-Mutation-Comparison.md`.

Tool: Claude Code main agent, read-only, no subagents (AGENT-19, mutant selection and run plan); human reviewer (`mutmut show` capture, Baseline A and B execution, database checks). Additional AI review beyond the recorded Claude Code and human review was not verified.

Prompts: `prompts/85-Milestone-2-Controlled-Mutation-Comparison.md`.

Review: AGENT-19 selected 30 mutants from `_count_outcome`, `run_due_payments`, `_charge_pending` and `db._retry_allowed`, including the nine pilot mutants and mutants beyond the first few of each function. The selection covers outcome counting, the guard against paying a month twice (idempotency), due-date boundaries, attempt numbering and limits, retry timing, and the handling of processor results. `mutmut show` was not permitted in the agent session, so the agent identified each mutant from the generated source; the human captured the exact diffs with `mutmut show`. The plan required deleting `mutants/` before each baseline, naming all 30 mutants explicitly, and using one worker. Baseline B differed from A only by adding `tests/test_s6_properties.py` to the test selection.

Checks:
- Baseline A (regression and acceptance tests) — 25 killed, 5 survived (83.33%).
- Baseline B (A plus the Hypothesis properties) — 25 killed, 5 survived (83.33%).
- The same five mutants survived both runs: `_count_outcome__mutmut_5`, `_count_outcome__mutmut_20`, `run_due_payments__mutmut_89`, `run_due_payments__mutmut_109` and `_charge_pending__mutmut_38`.
- Both runs regenerated their mutants (`2 files mutated, 8 ignored, 0 unmodified`), which is consistent with a clean workspace.

Evidence: Artifact commit SHA, 0f000db (`evidence/mutation-selected-diffs.txt`, `evidence/mutation-baseline.txt`, `evidence/mutation-properties.txt`, the prompt). Both baseline files print their test-selection configuration (B: line 11). Both runs used the configuration committed in 9474ad4, with the test selection edited for B. The activity was first recorded in the combined Entry 69, committed in 0f000db. Activity date: 2026-11-23.

Risk: The scores apply to the 30 selected mutants, not to all 603. The Hypothesis properties added no kills with their bounded examples. The before and after database checks for each baseline are not saved as evidence.

Decision: Record the A/B result without claiming any improvement from Hypothesis. Analyze the five survivors before changing any test.

### Entry 72 — Milestone 2 Mutation Survivor Analysis (AGENT-20 and Prompt 86)

Artifact: `prompts/AGENT-20-Mutation-Survivor-Analys.md`; `prompts/86-AGENT-20-Follow-up-Resolve-Mutation-Analysis-Uncertainties.md`. The AGENT-20 responses are not saved as separate files.

Tool: Claude Code main agent, read-only, no subagents (AGENT-20); human reviewer (verbose Hypothesis run and `mutmut tests-for-mutant` check). Additional AI review beyond the recorded Claude Code and human review was not verified.

Prompts: `prompts/AGENT-20-Mutation-Survivor-Analys.md`; `prompts/86-AGENT-20-Follow-up-Resolve-Mutation-Analysis-Uncertainties.md`.

Review: AGENT-20 found that three survivors (`_count_outcome__mutmut_5`, `_count_outcome__mutmut_20`, `run_due_payments__mutmut_89`) were genuine test gaps that need two units in one run. The follow-up confirmed from mutmut's stats file that Property 1 was mapped to `_count_outcome` and ran under `_5`; the human-run `mutmut tests-for-mutant` confirmed this. The human-run verbose Hypothesis output showed that all 10 Property 1 examples used a single resident. AGENT-20 verified that `db.due_schedules()` orders by `unit_id` and that MR-12 is created before MR-20, which supports the manually-paid-first setup for `_89`. It classified `run_due_payments__mutmut_109` as an unresolved concurrency-policy question: it can be observed when a manual payment commits between the Paid pre-check and the claim for a schedule whose attempts are used up, and D35 conflicts with the D25/D16 ordering. It classified `_charge_pending__mutmut_38` as equivalent through the public API but not at the private-function level. It proposed three deterministic regression tests grounded in D16, R4 and D25.

Checks: Read-only inspection of the generated mutant source, `mutants/mutmut-stats.json`, the production code and the tests. No tests or mutation runs by the agent.

Evidence: Artifact commit SHA, 0f000db (both prompt files). The verbose Hypothesis run and the `mutmut tests-for-mutant` result were reported by the human and are not saved as evidence files. The activity was first recorded in the combined Entry 69, committed in 0f000db. Activity date: 2026-11-23.

Risk: The race behavior of `_109` was analyzed by reading code only. The AGENT-20 prompt filename is truncated ("Analys").

Decision: Approve three deterministic regression tests for `_5`, `_20` and `_89`. Do not target `_109` or `_38`.

### Entry 73 — Milestone 2 Mutation-Killing Regression Tests (Prompt 87, AGENT-21)

Artifact: `tests/test_s6_payments.py`; `agent-patches/AGENT-21-M2-mutation-killing-tests.patch`; `evidence/mutation-regression-tests.txt`; `prompts/87-AGENT-21-Prepare-Three-Mutation-Killing-Regression-Tests.md`.

Tool: Claude Code main agent, no subagents (AGENT-21, patch preparation); human reviewer (patch application and test execution). Additional AI review beyond the recorded Claude Code and human review was not verified.

Prompts: `prompts/87-AGENT-21-Prepare-Three-Mutation-Killing-Regression-Tests.md`.

Review: AGENT-21 prepared three tests that are added to `tests/test_s6_payments.py` only. `test_d16_two_units_charged_in_one_run_are_both_counted` expects `RunResult(charged=2, failed=0, skipped=0)`, both units Paid and two processor calls. `test_d16_two_unavailable_charges_are_both_counted_as_skipped` expects `RunResult(charged=0, failed=0, skipped=2)` and both units Pending. `test_r4_paid_unit_does_not_stop_the_run_for_a_later_unit` checks that `due_schedules()` reaches MR-12 first, then expects `RunResult(charged=1, failed=0, skipped=1)`, MR-12 manually Paid, MR-20 with an attempt-1 debit Paid payment, and only MR-20 charged. The tests reuse the `s6` fixture and the existing helpers. No production code, acceptance test, fixture, property or configuration file was changed. The human reviewed and applied the patch.

Checks:
- Focused regression tests — 3 passed, 102 deselected.
- Full suite with branch-aware coverage — 202 passed, 1 warning, 487.74 seconds; coverage 94.34%, above the required 80%.
- Protected-file comparison against `m2-tests-locked` — passed (`PROTECTED-UNCHANGED`).

Evidence: Artifact commit SHAs: 0f000db (`tests/test_s6_payments.py`, `evidence/mutation-regression-tests.txt`, the prompt); f1b56c0 (`agent-patches/AGENT-21-M2-mutation-killing-tests.patch`). The focused run and the protected-file check were reported by the human and are not saved as evidence files. The activity was first recorded in the combined Entry 69, committed in 0f000db. Activity date: 2026-11-23.

Risk: The comments in the new tests name internal mutmut mutants. The tests target known survivors and do not cover the `_109` race.

Decision: Accept the three regression tests. Re-run the same 30 mutants.

### Entry 74 — Milestone 2 Mutation Results, Summary and Submission Audit (Prompt 88, AGENT-22)

Artifact: `evidence/mutation-after.txt`; `docs/audits/mutation-summary.md`; `agent-patches/AGENT-22-M2-final-documentation-v2.patch`; `prompts/88-AGENT-22-M2-Mutation-Evidence-Ledger-Final-Audit.md`.

Tool: Claude Code main agent, no subagents (AGENT-22, summary, ledger draft and submission audit); ChatGPT GPT-6 (review of the AGENT-22 response); human reviewer (mutation re-run, database and integrity checks, patch application).

Prompts: `prompts/88-AGENT-22-M2-Mutation-Evidence-Ledger-Final-Audit.md`. The AGENT-22 follow-up instruction that produced the v2 patch is not saved as a separate prompt file.

Review: The human re-ran the same 30 mutants after the regression tests. `_count_outcome__mutmut_5`, `_count_outcome__mutmut_20` and `run_due_payments__mutmut_89` were killed. `run_due_payments__mutmut_109` (an unresolved concurrency-policy question, D16/D25 versus D35) and `_charge_pending__mutmut_38` (equivalent through the public API only) survived. AGENT-22 prepared `docs/audits/mutation-summary.md`, an agent-prepared summary that is not tool output, which labels each claim as verified, reported, inferred or open. It also drafted a combined ledger entry and audited the submission requirements. It did not draft the team reflection, because the Prompt 62 summary of the handout requires the team's own writing. The first patch was revised as `-v2` instead of being overwritten, and the summary moved to `docs/audits/`. ChatGPT GPT-6 reviewed the AGENT-22 response; the human reviewed and applied the AGENT-22 v2 documentation patch.

Checks:
- After the regression tests — 28 killed, 2 survived, no timeouts (93.33%); `MUTMUT_RUN_EXIT_STATUS=0`.
- Comparison on the 30 selected mutants — A 83.33%, B 83.33%, after 93.33%, a rise of 10 percentage points that came from the deterministic tests.
- Test database — `communityconnect_test|0`; no `test_` schemas left.

Evidence: Artifact commit SHAs: 0f000db (`evidence/mutation-after.txt`, `docs/audits/mutation-summary.md`, the prompt, and the original combined Entry 69); f1b56c0 (`agent-patches/AGENT-22-M2-final-documentation-v2.patch`). The raw evidence files are preserved unchanged. The database check was reported by the human and is not saved as an evidence file. Activity date: 2026-11-23.

Risk: The scores apply to the 30 selected mutants, not to all 603. The after-run reused the existing `mutants/` workspace (`0 files mutated, 8 ignored, 2 unmodified`): mutmut warned that 7 non-Python files had changed and that cached results were kept, and its output does not print the test-selection configuration. The `_109` counting question is unresolved. The submission audit found `MILESTONE2.md`, the team reflection and the contribution statements missing.

Decision: Human approved the mutation-testing results and documentation. Accept the three regression tests and the 28/30 result on the selected mutants. Record `_109` as an unresolved concurrency-policy question for a human decision and `_38` as equivalent through the public API. The regression tests, evidence, prompts and original combined ledger entry
were committed in 0f000db; the agent patches were preserved in f1b56c0. This expanded ledger documentation will be committed separately.


### Entry 75 — Milestone 2 Mutation Ledger Traceability (Prompt 89, AGENT-23)

Artifact: `LEDGER.md`; `prompts/89-AGENT-23-Expand-Mutation-Testing-Ledger.md`; `agent-patches/AGENT-23-M2-ledger-traceability-v2.patch`.

Tool: Claude Code (AGENT-23, patch preparation); ChatGPT GPT-6 (review of the ledger expansion); human reviewer (final corrections and approval).

Prompts: prompts/89-AGENT-23-Expand-Mutation-Testing-Ledger

Review: Expanded the original combined Entry 69 into six separate Entries 69–74. Verified the configuration, mutation-testing, and patch-preservation commit SHAs. Corrected unverified AI review statements and updated the historical commit language.

Checks: Reviewed the ledger entries, verified the Git changes, and confirmed that local `main` and `origin/main` reference the same commit.

Evidence: Documentation commit SHA: `f4402b1`. Earlier artifact commits: `9474ad4`, `0f000db`, and `f1b56c0`.

Risk: The AGENT-23 v2 patch represents the original agent-generated proposal; the committed ledger also includes subsequent human corrections.

Decision: Accept the expanded ledger and its verified commit references as the final mutation-testing traceability record.

## Entry 76 — AGENT-24: Milestone 2 Headless Reviewer

artifact: `scripts/review_story.sh`, `agent/review-schema.json`, `evidence/headless-review.json`, `prompts/90-AGENT-24-M2-Headless-Reviewer.md`, and two comment corrections in `app/payments.py`.

- Headless-review artifact commit: 4f1e47c195288f2f9c91f63fc9df349488933f59
- Finding-resolution commit: 7063e9ee80dc70579c70762459b69159db5a51b1

tool: Claude Code 2.1.331, claude-opus-5-5, 2026-11-23, subagent reviewer. ChatGPT assisted with script and schema preparation, troubleshooting, and review of the returned findings.

prompts: Prompt 90 — execute the reviewer subagent headlessly against the S-6 application files changed since `m2-tests-locked`, using a structured JSON schema. See `prompts/90-AGENT-24-M2-Headless-Reviewer.md`.

review: The headless reviewer returned a pass verdict with zero blocking findings and two minor findings at `app/payments.py:81` and `app/payments.py:92`. Both identified outdated comments suggesting that ACH settlement remained an open question. The findings were accepted because OQ2 had already been settled in the design document. The human corrected both comments to reference D34 and the settled OQ2 decision. No payment-processing logic or acceptance tests were changed.

checks:

- Initial execution failed because Claude Code did not resolve the JSON Schema Draft 2020-12 declaration.
- Removed the `$schema` declaration while retaining the required validation fields.
- `time bash scripts/review_story.sh` completed in 50.146 seconds.
- `python -m json.tool evidence/headless-review.json` successfully parsed the output.
- `is_error`: false.
- `subtype`: success.
- Structured verdict: pass.
- Reviewer subagents spawned: 1.
- Reviewer subagents completed: 1.
- Permission denials: 0.
- Blocking findings: 0.
- Minor findings: 2.
- Reported cost: $0.4735198.

evidence: Milestone 2 Deliverable 6a–6c; S-6; AC-18 through AC-22; D26; D34; settled OQ2. Original structured output preserved in `evidence/headless-review.json`.

risk: The headless review is an AI-assisted static review, not proof of complete correctness. The reviewer examined the application files changed since `m2-tests-locked`. The original report predates the two comment corrections. The final regression and coverage checks remain to be completed against the submission commit.

### Entry 77 — Historical Test-Writer Audit Recovery and Safety Verification

artifact: `evidence/test-audit.md`, `evidence/delegation/`, `.claude/settings.json`, and `MILESTONE2.md`. Historical evidence recovery commit: `6f79ce31e58b2a78a485571c503f105fa42dc1c3`. Shared-helper protection commit: `0ee2a1ee6bd4ee1f2c77d4edb59884d7274428c1`.

tool: Claude Code, claude-opus-5-5, historical test-writer and code-reviewer subagents. ChatGPT assisted with evidence-recovery commands, audit disposition analysis, and documentation preparation on November 23, 2026.

prompts: `prompts/75-Milestone-2-Acceptance-Test-Audit.md`; historical AC-22 implementation and review prompts 54–59.

review: The human recovered the original acceptance-test audit and historical delegation records from the Claude Code session. The audit identified corresponding tests for all 11 acceptance criteria, one blocking fixture-protection finding, and several minor assertion and organization findings. The current acceptance tests, shared fixtures, and permission configuration were reviewed against those findings. A missing explicit deny rule for `tests/helpers.py` was identified for correction.

checks: Verified the acceptance-test relocation commit `7104eed` and test-lock commit `b46269f`. Confirmed that the five S-6 acceptance tests and shared support file remain unchanged since the lock. Verified processor fixture restoration, the amended AC-18 comment, and acceptance package organization. No locked acceptance tests were modified during evidence recovery.

evidence: `evidence/test-audit.md`, `evidence/delegation/test-writer-call.json`, `evidence/delegation/test-writer-metadata.json`, `evidence/delegation/ac22-code-review-v2.txt`, `evidence/delegation/ac22-code-review-v2-metadata.json`, `tests/acceptance/test_s6_acceptance.py`, `tests/acceptance/s6_support.py`, `.claude/settings.json`, and audit finding dispositions in `MILESTONE2.md`.

risk: The historical audit occurred after the original S-6 implementation but before the formal acceptance-test lock. Recovered session records are not native `/export` transcripts. Several optional assertion-strengthening recommendations remain deferred, subject to team approval. Explicit protection of `tests/helpers.py` is a post-lock safety improvement and must not be represented as an original permission control.

### Entry 78 — Final Test Suite and Coverage Verification

artifact: `evidence/coverage.txt` and the coverage section of `MILESTONE2.md`. Coverage evidence commit: `7f613c4a2e83e66d98a538767b1823086a035306`.

tool: Python 3.12.3, pytest 9.2.0, pytest-cov 7.1.0, and Hypothesis 6.170.15. Human-executed test run on November 23, 2026. ChatGPT assisted with coverage analysis and documentation.

prompts: ChatGPT guidance for final Milestone 2 coverage verification and interpretation of uncovered statements. No agent-generated implementation changes.

review: The human executed the complete test suite with statement and branch coverage enabled and an enforced minimum coverage threshold of 80%. The coverage report was reviewed to identify uncovered statements and evaluate whether they represented material gaps in the approved S-6 scope.

checks: Executed `python -m pytest --cov=app --cov-branch --cov-report=term-missing --cov-fail-under=80`. All 202 tests passed, including five S-6 acceptance tests and two property-based tests. Combined coverage was 94.34%, exceeding the required threshold by 14.34 percentage points. Execution completed in 539.40 seconds with one deprecation warning.

evidence: `evidence/coverage.txt` contains the original test execution output, module-level coverage, missing statements, partial branches, and successful coverage threshold verification.

risk: Coverage does not prove complete business-rule correctness or assertion strength. The production clock wrapper remains uncovered because tests use a deterministic clock. The placeholder Stripe processor remains uncovered because live payment-provider integration is outside the approved scope. The Starlette dependency warning remains a future maintenance consideration.

### Entry 79 — S-6 Acceptance Demonstration and Screenshot Evidence

artifact: `scripts/demo_s6.py`, `README.md`, `evidence/demo-s6.txt`, and `evidence/screens/`. Demonstration commit: `3864f0d443c11ed56b657d962c855ef9f93e2035`. README commit: `f0c91a8af3cc813b5ae50185b58c949c1f1d6849`.

tool: ChatGPT, Python 3.12.3, pytest 9.2.0, Windows Snipping Tool, and Git. Human-executed demonstration on November 23, 2026.

prompts: ChatGPT-assisted creation of a reproducible acceptance-test demonstration runner, screenshot capture instructions, and README documentation.

review: The human executed each locked S-6 acceptance test individually and captured screenshots of the successful execution results. The README was updated with the required Try the story section, application startup instructions, demonstration command, and acceptance-criterion screenshot references. Duplicate screenshot filename extensions were corrected before committing.

checks: Executed `python -m scripts.demo_s6`. All five acceptance scenarios, AC-18 through AC-22, passed. Verified that the demonstration output, script, README instructions, and five screenshot files were present in the remote GitHub repository.

evidence: `evidence/demo-s6.txt`, `evidence/screens/AC-18-schedule.png`, `evidence/screens/AC-19-exactly-once.png`, `evidence/screens/AC-20-restart.png`, `evidence/screens/AC-21-manual-payment.png`, and `evidence/screens/AC-22-retry.png`.

risk: The demonstration screenshots establish successful acceptance-test execution rather than displaying individual API response bodies. Payment processing uses FakeProcessor and synthetic test data. AC-20 simulates an interruption and replay rather than an actual operating-system process restart. No real payments are processed. No locked acceptance-test modifications were required.

### Entry 80 — Fresh-Clone Reproduction and Final Verification

artifact: `evidence/final-verification.txt`, `AGENTS.md`, `README.md`, and `MILESTONE2.md`. Verified repository commit: `a999f8104c7552ff245ca7e522c35c06d4b8d5f9`. Verification evidence commit: 3dad87623baf385133a85e604aedfb5028e56533.

tool: Git, Python 3.12.3, pytest 9.2.0, pytest-cov 7.1.0, Hypothesis 6.170.17, PostgreSQL, Uvicorn, and ChatGPT-assisted verification guidance. Human-executed verification on November 23, 2026.

prompts: ChatGPT guidance for fresh-clone installation, dependency verification, application startup, complete regression execution, and branch-aware coverage verification.

review: The human cloned the remote repository into a separate directory and created a new Python virtual environment. All required dependencies installed successfully. PostgreSQL connectivity and both required databases were verified. The application started successfully, and Swagger documentation and OpenAPI requests returned HTTP 200. The application was subsequently shut down cleanly.

checks: Executed `python -m pytest --cov=app --cov-branch --cov-report=term-missing --cov-fail-under=80` from the fresh clone. All 202 tests passed with one deprecation warning. Combined statement and branch coverage was 94.34%, exceeding the required threshold of 80%. Execution completed in 516.30 seconds with exit status 0. The results independently reproduced the earlier regression and coverage results.

evidence: `evidence/final-verification.txt` contains the fresh-clone commit SHA, execution timestamp, Python version, PostgreSQL connectivity status, regression results, uncovered statements, partial branches, and successful coverage threshold verification.

risk: The fresh clone used an existing local PostgreSQL installation rather than a newly provisioned database server. Dependency versions are not fully pinned, although the newly installed versions reproduced the recorded results. The Starlette TestClient deprecation warning remains a future maintenance consideration. The verification does not establish live payment-provider integration or resolve previously disclosed historical evidence limitations.

### Entry 81 — Final Milestone Expectations (AISE Stage 1)

artifact: `.agentic-sdlc/artifacts/01-requirements.md` (new), applied from `agent-patches/AGENT-24-FINAL-milestone-expectations-v2.patch`; `prompts/91-FINAL-01-Milestone-Expectations-AISE.md`; this entry. Branch `docs/final-milestone-expectations`, based on `ecd4b823b1950bfecb0332a44522d776a14706c3`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026, main agent using the skill `agentic-sdlc:requirements` 0.3.4; independent read-only review by the subagent `agentic-sdlc:review-agent`. The prompt file and this entry were drafted by the main agent at the human's request and applied from `agent-patches/AGENT-25-FINAL-ledger-and-prompt.patch`.

prompts: Derive measurable, ranked expectations from the Final Project Milestone handout for S-1 and S-6 (`prompts/91-FINAL-01-Milestone-Expectations-AISE.md`, sections 1 to 3); read-only review of the draft against the handout and the repository (same file, section 4).

review: Gustavo Abreu decided that a minimal page will be built (the project was API-only), that the output is a patch at the AISE path, and that the expectations are ranked for the December 8 deadline; read the draft while the review ran; required that the work be tracked on a feature branch; and kept the uncommitted `.claude/settings.json` change out of this commit. The review-agent returned 23 findings (11 blocking). The main agent verified the major ones against the repository and the handout and incorporated all 23. Corrections included the ledger count (80 entries, not 55), the backlog cut line (only S-8 and S-9 are below it), the conflict between the page decision and S-6 D10 ("no user interface is built"), AC-19 to AC-22 having no HTTP endpoint, and the missing requirement that a coding agent do the API tests, build, review and contract check. One finding was partly disputed: the December 7 local test run happened but was not saved as evidence, so it is not counted as evidence. The first patch file was malformed (`git apply --check` failed); it was not overwritten, and the `-v2` patch replaced it.

checks: `git apply --check` on the `-v2` patch: passed; `git apply` on the branch: applied cleanly. `git apply --check` on the ledger and prompt patch: passed. Counted in the artifact: 71 expectation rows, 38 of them P0 (2 HAVE, 5 PARTIAL, 30 MISSING, 1 human action). No tests were run: this change adds documentation only and touches no code or tests.

evidence: CS 690 Final Project Milestone handout, Deliverables 1 to 12 and the AI policy; stories S-1 (AC-1 to AC-6) and S-6 (AC-18 to AC-22); `docs/design/S-6.md` D10 and section 8; `docs/requirements/backlog.md` section 4e.

risk: The Canvas rubric was not read, so the priorities are inferred (ASM-3). The handout's "suggested schedule" and "Optional Work" sections are missing from the .docx (AMB-16). The hour estimates (about 65 hours) have not been checked. The December 7 local test run (202 passed, 94.34 % combined line and branch coverage) was not saved under `evidence/`. Decision gates G-1 to G-6 are unanswered, so the contract, API tests and page work cannot start yet. The artifact has not yet been read in full by Kundan Singh or Sandeep Garg.

### Entry 82 — Final Milestone Implementation Plan and Design Amendments FA-1 to FA-4

artifact: `docs/design/S-1.md` and `docs/design/S-6.md`, amended by FA-1 to FA-4 from `agent-patches/AGENT-26-FINAL-design-amendments-FA1-FA4.patch`; `prompts/92-FINAL-02-Implementation-Plan-and-Design-Amendments.md`; this entry. Branch `docs/final-design-amendments`. Commit: the commit on that branch that adds this entry. The approved implementation plan is kept outside the repository (`~/.claude/plans/let-s-go-ahead-and-foamy-hamster-of-e4ae94c2-a3ba-4580-a3bf-51ca5be9796b.md`); it is not `docs/plans/backend-plan.md` (handout 4c).

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026, main agent (plan mode for the plan); the built-in Claude Code `Plan` subagent (read-only) designed the phased plan. The prompt file and this entry were drafted by the main agent at the human's request and applied from `agent-patches/AGENT-27-FINAL-ledger-and-prompt-FINAL-02.patch`.

prompts: Create the implementation plan for the final milestone (`prompts/92-FINAL-02-Implementation-Plan-and-Design-Amendments.md`, section 1); gate decisions G-1, G-2, G-4 and G-6 (section 2); the `Plan` subagent prompt (section 3); draft the ledger entry and prompt for AGENT-26 (section 2).

review: Gustavo Abreu made four decisions: a React and Vite page (G-1), new API endpoints for the payment run and manual payments (G-2), Pydantic models with unchanged messages (G-4), and no timeline constraint for the plan (G-6). He approved the plan and opened AGENT-26 in the IDE. Gustavo Abreu, the reviewing team member, accepted AGENT-26 as applied, with no changes to the amendment text, and approved the commit on December 7, 2026. He did not separately confirm the four open D36 and D37 choices, which stay open for the team. The agent rejected the `Plan` subagent's option of validating with a plain Pydantic body parameter, after confirming in FastAPI 0.165.2 (`fastapi/routing.py:472` vs `:529`) that the body is parsed before dependencies run, which would break S-1 D6 and D15 and `tests/test_s1_requests.py:215`. FA-3 therefore requires validation inside a dependency that runs after the 401 and 404 checks. The agent also confirmed the subagent's finding that the uncommitted `.claude/settings.json` change removes the `git push` deny rules, and reported it to the human rather than acting on it. Four choices in D36 and D37 are left for the team to confirm: run authorization, `today` only in demo mode, `409` for dues not set, and the error-message wording.

checks: `git apply --check` on AGENT-26: passed (`docs/design/S-1.md`, `docs/design/S-6.md`). `git apply --check` on AGENT-27: passed, on top of the staged Entry 81. No tests were run: this change edits design documents only, and no code or test depends on FA-1 to FA-4 yet.

evidence: CS 690 Final Project Milestone handout 4e (change the design doc first), 2a to 2c and 5; S-1 D6, D7, D13, D15, D17 and D21; S-6 D10, D13, D19, D27, D28, D32 and settled OQ2, OQ4 and OQ5; stories S-1 (AC-1 to AC-6) and S-6 (AC-18 to AC-22); FINAL-01 gates G-1 to G-6 (`.agentic-sdlc/artifacts/01-requirements.md`).

risk: D36 lets any community's manager start a run that charges every community, accepted only in demo mode and not reviewed by the team. The advisory lock in D32 covers only runs started through D36, not direct calls to `run_due_payments`. A fake processor configured by D38 loses its stored results on a server restart, so a restarted demo server cannot replay earlier fake charges by key. The plan's step counts and the Node and Vite version requirements (Node 22.12 or later assumed) were not checked against current releases. G-3 and G-5 are still undecided, so the build phases cannot start. This entry and patch assume Entry 81 (FINAL-01) is committed first.

### Entry 83 — Backend Design Document (Deliverable 2)

artifact: `docs/backend-design.md` (new: data model, INV-1 to INV-17, error shape, API contract, check order, runtime settings, spec layer), applied from `agent-patches/AGENT-29-FINAL-backend-design.patch`; `prompts/93-FINAL-03-Backend-Design.md`; this entry. Branch `feat/final-milestone`, based on `4faeefc`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026, main agent; no subagent. The document, the prompt file and this entry were drafted by the main agent and applied from `agent-patches/AGENT-29-FINAL-backend-design.patch`.

prompts: Continue with the approved plan after the branches were created, and work on one branch with a single final pull request (`prompts/93-FINAL-03-Backend-Design.md`, section 1); the agent's Phase 1 instructions to itself (section 2).

review: Not yet reviewed by a team member. Gustavo Abreu chose to commit finished work to the single branch `feat/final-milestone` and to review everything in one final pull request, so this entry's review must be completed there. Agent-side checks while drafting: each enforcement point was located with `grep -n` in `app/main.py`, `app/access.py`, `app/db.py` and `app/payments.py` at `4faeefc`. Two invariants (INV-15 run lock, INV-17 manual-payment authorization) are marked planned because no code enforces them yet, rather than citing code that does not exist. The contract's new routes copy S-6 D36 and D37 word for word, so the four open team choices from FINAL-02 carry over unchanged.

checks: `git apply --check` on AGENT-29: passed. No tests were run: the change adds one design document and touches no code or test.

evidence: CS 690 Final Project Milestone handout 2a, 2b and 2c; S-1 §4–§6, D1–D21 and FA-1 to FA-4; S-6 §4–§6, D7–D38; stories S-1 (AC-1 to AC-6) and S-6 (AC-18 to AC-22).

risk: The file:line references are valid only at `4faeefc` and will drift as Phase 5 tasks change `app/main.py`; FINAL.md's invariant table must re-check them at v1.0. INV-15 and INV-17 have no enforcement yet. Each INV still needs a test that tries to break it (handout 2c), which Phase 3 must add. The team has not reviewed the invariant list, so a rule could be missing or worded differently from what the team intends.

### Entry 84 — Architecture Overview, Diagram and ADRs (Deliverable 3)

artifact: `docs/architecture.md`, `docs/architecture.svg`, and `docs/adr/0001-postgresql-without-orm.md`, `0002-hidden-records-return-404.md`, `0003-claim-before-charge-idempotent-payments.md`, `0004-typed-request-models-in-ordered-dependency.md`, `0005-react-vite-page-served-by-fastapi.md`, `0006-payment-run-and-manual-payment-over-api.md` (all new), applied from `agent-patches/AGENT-30-FINAL-architecture-and-adrs.patch`; `prompts/94-FINAL-04-Architecture-and-ADRs.md`; this entry. Branch `feat/final-milestone`, based on `2883916`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026, main agent; no subagent. The documents, the SVG diagram, the prompt file and this entry were drafted by the main agent and applied from `agent-patches/AGENT-30-FINAL-architecture-and-adrs.patch`.

prompts: Use the suggested quality attributes, and record that Sandeep decided the ADRs (`prompts/94-FINAL-04-Architecture-and-ADRs.md`, section 2).

review: Gustavo Abreu chose the quality attributes (data integrity, privacy and isolation, reproducibility) from the agent's suggestion and stated that Sandeep Garg decided the ADRs. Sandeep Garg has not reviewed these drafts. The ADRs record his decision "as stated by Gustavo Abreu", so his review is still needed in the final pull request, as is the rest of the team's review. The agent rejected installing `@mermaid-js/mermaid-cli` to export the diagram, because it is an unapproved new tool. It wrote the SVG by hand instead and checked that it is valid XML with Python's `xml.etree`. The ADRs for past decisions (0001 to 0003) describe decisions already in the design docs and code. The agent did not change those decisions, only recorded options and consequences.

checks: SVG checked as valid XML; all six ADRs checked to contain a "Decided by" line; `git apply --check` on AGENT-30 passed. No tests were run: the change adds documentation only.

evidence: CS 690 Final Project Milestone handout 3a and 3b; S-1 D1, D3, D6, D7, D12, D15, D18, D21 and FA-1; S-6 D4, D10, D26, D31, D32, D35 to D38 and FA-2; `docs/backend-design.md` INV-1 to INV-17; evidence IDs E-5, E-9 and E-20.

risk: Sandeep Garg has not confirmed that he made these decisions or that the option tables match his reasoning. The attribution comes from Gustavo Abreu's statement only. The SVG was written by hand, not rendered from the Mermaid source, so the two can drift apart. The diagram shows planned parts (the page, the typed models, the new endpoints, the demo loader) that do not exist yet. The Node version requirement for Vite stated in ADR 0005 (20.19+ or 22.12+) was not checked against the current Vite release.

### Entry 85 — Agent Setup: AGENTS.md, contract-checker Subagent and Headless Scripts (Deliverable 4a)

artifact: `AGENTS.md` (final-milestone commands, layout, "API contract rule", `tests/api/` lock, Stories) and `.claude/agents/contract-checker.md` (new), from `agent-patches/AGENT-31-FINAL-agents-md-and-contract-checker.patch`, applied by a human; `scripts/review_task.sh` and `scripts/contract_check.sh` (new), `prompts/95-FINAL-05-Agent-Setup-Contract-Checker.md` and this entry, from `agent-patches/AGENT-32-FINAL-headless-scripts-ledger.patch`. Branch `feat/final-milestone`, based on `9a7dabc`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026, main agent; no subagent ran (the `contract-checker` subagent was written, not used).

prompts: Continue with Phase 2, agent setup (`prompts/95-FINAL-05-Agent-Setup-Contract-Checker.md`, section 1).

review: Gustavo Abreu applied AGENT-31 himself on December 7, 2026, because CLAUDE.md forbids the agent from changing AGENTS.md and AGENTS.md makes `.claude/` human-only. He applied it unchanged: the agent compared the applied `AGENTS.md` diff and `.claude/agents/contract-checker.md` with the patch and found them identical. He recorded no further review comments. Agent-side: the subagent's `tools` line was limited to Read, Grep and Glob, matching `reviewer.md`. The `make` commands in AGENTS.md are marked provisional, because they do not exist until Phase 5 task 11 and the handout requires each command to be tried on a fresh clone. The scripts were checked with `bash -n` only; they were not run, since there is no finished build task or page yet.

checks: `git apply --check` on AGENT-31 and AGENT-32: passed. `bash -n scripts/review_task.sh` and `bash -n scripts/contract_check.sh`: passed (shellcheck not installed). No tests were run: no application code or test changed.

evidence: CS 690 Final Project Milestone handout 4a (AGENTS.md commands, backend-design path, contract rule, third subagent), 4d (reviewer report), 5c (contract-check report); `docs/backend-design.md`; ADR 0004 and 0005.

risk: The `make` commands listed in AGENTS.md do not exist yet, so an agent following AGENTS.md before Phase 5 task 11 would fail on them. Neither headless script has been run, so their `claude -p` prompts and output files are untested. The contract-checker's finding fields are not enforced by a JSON schema, unlike the reviewer's, so its Markdown report may omit fields. The settings change that adds the `tests/api/**` deny rule is still to come (Phase 3), so AGENTS.md describes a lock that `.claude/settings.json` does not enforce yet.

### Entry 86 — Critical-Decision Proposal CD-001 for the Architecture Lead

artifact: `docs/decisions/CD-001-architecture-decisions-for-acceptance.md` (new, status PROPOSED), `prompts/96-FINAL-06-Critical-Decision-Proposal-CD-001.md` and this entry, from `agent-patches/AGENT-33-FINAL-critical-decision-proposal.patch`. Branch `feat/final-milestone`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026, main agent; no subagent.

prompts: Apply AGENT-31 and commit, and write a proposal for Sandeep to accept as a critical decision (`prompts/96-FINAL-06-Critical-Decision-Proposal-CD-001.md`, section 1).

review: Gustavo Abreu asked for the proposal. The agent declined to apply AGENT-31 itself (CLAUDE.md: "Never modify AGENTS.md, CLAUDE.md, or .claude/settings.json"; AGENTS.md makes `.claude/` human-only) and left that step to the human. The agent made no decision in CD-001. It lists options, recommends one for each item and leaves the acceptance table and signature blank for Sandeep Garg. Sandeep Garg has not yet read or accepted CD-001.

checks: `git apply --check` on AGENT-33: passed. No tests were run: documentation only.

evidence: CS 690 Final Project Milestone handout 3b (who decided; the choice is the team's) and 4e (change order); S-6 D32, D36 and D37; ADRs 0001–0006; `docs/backend-design.md` §4, INV-15 and INV-17; Entries 82 and 84.

risk: Until Sandeep Garg accepts CD-001, the ADRs' "Decided by" lines rest only on Gustavo Abreu's statement, and the payment-run design (CD-1) is unconfirmed. Phase 3 should not lock `tests/api/` before then. If Sandeep chooses option B or C for CD-1, S-6 D36, `docs/backend-design.md`, ADR 0006 and the plan's tasks 4 to 7 must change, in that order.

### Entry 87 — API Acceptance Tests Drafted Before the Build (Deliverable 4b, not yet locked)

artifact: `tests/api/__init__.py`, `tests/api/conftest.py`, `tests/api/test_s1_api.py`, `tests/api/test_s6_api.py`, `tests/api/test_contract_errors_api.py` and `tests/api/test_spec_layer_api.py` (new; 97 test functions, about 292 cases after parametrize), from `agent-patches/AGENT-35-FINAL-api-tests.patch`; `prompts/97-FINAL-07-API-Acceptance-Tests-Draft.md` and this entry, from `agent-patches/AGENT-36-FINAL-ledger-and-prompt-FINAL-07-v3.patch (v1 and v2 had malformed `diff --git` headers and were not used)`. Branch `feat/final-milestone`, based on `7402dff`. Commit: the commit on that branch that adds this entry. Not locked: no `final-tests-locked` tag, no `evidence/final/api-red.txt`, no `tests/api/**` deny rule yet.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026. The `test-writer` subagent wrote the tests; the main agent briefed it, reviewed the patch and applied both patches on the human's instruction.

prompts: Draft the `tests/api` suite; apply it, commit, and draft the ledger entry (`prompts/97-FINAL-07-API-Acceptance-Tests-Draft.md`, sections 1 and 2).

review: Gustavo Abreu asked for the draft and told the agent to apply and commit it. He has not recorded a line-by-line review. The test lead (Kundan Singh) has not reviewed it yet; handout 4b needs at least two review changes, each in its own commit, before the lock. Agent-side review (prompt 97, section 3): confirmed that the idempotency-key assertions use `FakeProcessor.calls` as specified in S-6 D29, and that the `skipped` counts follow D16 and are never asserted after a replay. Tests that depend on CD-001 items not yet accepted by Sandeep Garg are marked `# CD-001 pending: CD-1/CD-3/CD-4`.

checks: `git apply --check` on AGENT-35 and AGENT-36: passed. `python3 -m py_compile` on all six files: passed. pytest was **not** run: `python -m pytest tests/api` is not in the `.claude/settings.json` allow list. The red/green split is a prediction from the docs by test-writer: AC-1 to AC-6, AC-18's schedule test, the existing error codes and INV-1 to INV-7 should pass now; the tests that use `POST /payment-runs`, the manual-payment endpoint or the OpenAPI models (including INV-8 to INV-17) should fail until Phase 5. About seven 404 cases on the new routes are expected to pass only because the path does not exist yet.

evidence: CS 690 Final Project Milestone handout 4b (tests before code, red run, lock); `docs/backend-design.md` §2–§7; `docs/design/S-1.md`; `docs/design/S-6.md` D16, D29, D31, D32, D36–D38; `docs/requirements/backlog.md` AC-1–AC-6 and AC-18–AC-22; `docs/decisions/CD-001-architecture-decisions-for-acceptance.md`.

risk: The suite is not locked, so it can still change without a hand-edit ledger entry; the lock waits for CD-001, the test lead's review and G-3. If Sandeep chooses CD-1 option B or C, every test marked CD-1 must be rewritten after S-6 D36 and `docs/backend-design.md` change. The 409 "Payment run already in progress" test runs two requests on threads around a gated fake processor and may be timing-sensitive; it waits up to 10 s when the route is missing. Contract gaps found by test-writer are still open: the advisory-lock key is not published (D32); §3 does not say the app itself builds the 500 body; OpenAPI component names are assumed to equal the §7 class names; `today` edge cases (`"20261205"`, `null`, an empty body) are not settled by D36. No one has run these tests, so a predicted pass may fail for a test mistake rather than a missing endpoint.

### Entry 88 — Backend Plan, Made in Plan Mode (Deliverable 4c)

artifact: `docs/plans/backend-plan.md` (new), `prompts/98-FINAL-08-Backend-Plan.md` and this entry, from `agent-patches/AGENT-37-FINAL-backend-plan.patch`. Branch `feat/final-milestone`, based on `b434039`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026, main agent in plan mode; no subagent.

prompts: Continue with Phase 4, the backend plan (`prompts/98-FINAL-08-Backend-Plan.md`, section 1).

review: Gustavo Abreu approved the plan in plan mode (ExitPlanMode) on December 7, 2026, without changes. After approval, the agent ran the plan's own coverage check and added one "Already met" line for AC-3 to AC-5, INV-1 and INV-6, which already pass and had no task row. The team's correction pass (handout 4c: at least one change and its reason, recorded in FINAL.md) has not happened yet; the plan lists four candidate changes for it. Sandeep Garg has not reviewed it.

checks: `git apply --check` on AGENT-37: passed. Every AC-1 to AC-6, AC-18 to AC-22 and INV-1 to INV-17 appears in `docs/plans/backend-plan.md` (checked with `grep -w`). No tests were run: documentation only, and no application code changed.

evidence: CS 690 Final Project Milestone handout 4c and 4d; `docs/backend-design.md` §1–§7; S-1 D6, D7, D15, D17, D21; S-6 D16, D27, D28, D31, D32, D36–D38; `tests/api/` (Entry 87); `docs/decisions/CD-001-architecture-decisions-for-acceptance.md`.

risk: Tasks 4 to 6 build CD-1 option A, which Sandeep Garg has not accepted; option B or C would need the design doc, the contract and this plan changed first. The plan assumes the threaded 409 test works once the run route is a sync route; that is unverified. Every task's check needs `pytest tests/api`, which only a person can run under the current allow list (G-5). The FINAL.md record of a team change does not exist yet.

### Entry 89 — Task 1: Pin Exact Dependency Versions (FM-7-2)

artifact: `requirements.txt` (every dependency pinned with `==`; mutmut removed) and `requirements-mutation.txt` (new: `-r requirements.txt`, `mutmut==3.10.0`, `libcst==1.9.0`), from `agent-patches/AGENT-38-FINAL-task-1-pin-requirements.patch`; `prompts/99-FINAL-task-1-Pin-Requirements.md` and this entry, from `agent-patches/AGENT-39-FINAL-ledger-and-prompt-task-1.patch`. Plan task 1 of `docs/plans/backend-plan.md`. Branch `feat/final-milestone`, based on `261f09b`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026, main agent; no subagent.

prompts: Continue with Phase 5, task 1; commit (`prompts/99-FINAL-task-1-Pin-Requirements.md`, section 1).

review: Gustavo Abreu chose to do task 1 before the `tests/api/` lock (an exception to the plan's order, because pinning changes no application code or test), chose the two-file split, and explicitly told the agent to apply AGENT-38 although AGENTS.md lists `requirements.txt` as human-only. He did not change the patch. He accepted the separate `starlette` and `pydantic` pins as proposed.

checks: `git apply --check` on AGENT-38 and AGENT-39: passed. Each pinned version equals the version installed in the project venv (`pip list --format=freeze`), and `pip check` reported no broken requirements. No clean install from the new files was tried (installing needs separate authorization), and the test suite was not run in this task: the installed packages did not change.

evidence: CS 690 Final Project Milestone handout 7 (lockfiles; a fresh clone must run); `docs/plans/backend-plan.md` task 1; Entry 81 FM-7-2; the Rust/libcst finding recorded at the start of the final milestone (no x86_64 macOS wheel for libcst).

risk: The pins have not been installed from scratch; the fresh-clone check (Phase 8) is the first real test of them. They are exact versions from an Intel Mac with Python 3.12, so another platform could lack a wheel for one of them. README still says nothing about `requirements-mutation.txt` or Rust; that belongs in the Phase 8 README change, done by a human. The lock-order exception means `final-tests-locked` will be tagged after a commit that touches the build; `git diff final-tests-locked HEAD -- tests/api tests/acceptance` is unaffected, because this commit changes no test.

### Entry 90 — FINAL-07 Review Change 1: No Accidental 404 Passes in `tests/api/` (Deliverable 4b)

artifact: `tests/api/test_contract_errors_api.py` and `tests/api/test_spec_layer_api.py`: a positive check added, after the 404 assertions, to `test_payment_runs_404_not_a_manager_api`, `test_manual_payment_404_bad_ids_api`, `test_manual_payment_404_not_a_manager_of_community_api`, `test_manual_payment_404_unit_not_in_community_api`, `test_malformed_json_from_non_member_is_404_api` and `test_malformed_json_from_wrong_role_is_404_api`; a comment on `test_payment_runs_404_demo_mode_off_api`. From `agent-patches/AGENT-40-FINAL-review-no-accidental-404-passes.patch`. `prompts/100-FINAL-07-review-1-No-Accidental-404-Passes.md` and this entry are from `agent-patches/AGENT-42-FINAL-ledger-and-prompt-review-1.patch`. Branch `feat/final-milestone`, based on `fe5c783`. Commit: the commit on that branch that adds this entry. This is review change 1 of handout 4b; its SHA goes in FINAL.md.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026. The `test-writer` subagent wrote the patch; the main agent reviewed it and applied it.

prompts: Prepare Kundan's review changes as patches; apply AGENT-40 and commit (`prompts/100-FINAL-07-review-1-No-Accidental-404-Passes.md`, section 1).

review: The problem was found in the FINAL-07 review: seven 404 cases on the two new routes would pass before the build only because the routes did not exist, which handout 4b does not allow. Gustavo Abreu told the agent to apply AGENT-40 unchanged. Kundan Singh's (test lead) decision on this change has not been reported to the agent; if he changes or rejects it, that is a later hand edit with its own entry. Agent-side: no existing assertion or expected value changed; each new expected value cites §4–§5 or S-6 D16, D18, D25, D27, D36 or D37.

checks: `git apply --check` on AGENT-40 and AGENT-42: passed. `python3 -m py_compile` on every `tests/api/*.py`: passed. pytest was not run (`pytest tests/api` is not in the allow list). Predicted from the docs: the six changed tests now fail before the build on the positive check (404 "Not found" instead of 200, 201 or 422), and pass after tasks 6 and 7 only if the 404 came from the role, id or unit check.

evidence: CS 690 Final Project Milestone handout 4b ("make sure each test fails because the endpoint is missing, not because of a mistake in the test"; at least two review changes with SHAs); `docs/backend-design.md` §4, §5; `docs/design/S-6.md` D16, D18, D25, D27, D36, D37; Entry 87.

risk: The positive checks in the payment-run test depend on CD-1 option A (any manager may run); they are marked `CD-001 pending`. The manual-payment checks always use Mountain Ridge, so no 404 test exercises a same-community control in Pine Hollow or Elm Court. Six open questions from the review (`today: null`, an empty body, the `today` format, GET with demo mode on, 422 while the lock is held, the "Dues are not set" case) still need Kundan's answers before the lock.

### Entry 91 — FINAL-07 Review Change 2: Run-Lock Test Fails Fast, for the Right Reason (Deliverable 4b)

artifact: `tests/api/conftest.py` (`run_in_progress` polls for the gate or for the first run to end, fails at once with the first response's status and body, always releases and joins the thread; new `_first_run_outcome` and `GATE_POLL_S`) and `tests/api/test_spec_layer_api.py` (`test_inv15_one_api_run_at_a_time_and_lock_released_api` asserts `"error" not in first` before reading the response). From `agent-patches/AGENT-41-FINAL-review-run-lock-test-fails-fast.patch`. `prompts/101-FINAL-07-review-2-Run-Lock-Test-Fails-Fast.md` and this entry are from `agent-patches/AGENT-43-FINAL-ledger-and-prompt-review-2.patch`. Branch `feat/final-milestone`, based on `11372b9`. Commit: the commit on that branch that adds this entry. This is review change 2 of handout 4b; its SHA goes in FINAL.md.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026. The `test-writer` subagent wrote the patch; the main agent reviewed it and applied it.

prompts: Prepare Kundan's review changes as patches; apply AGENT-41 and commit (`prompts/101-FINAL-07-review-2-Run-Lock-Test-Fails-Fast.md`, section 1).

review: The problem was found in the FINAL-07 review: with `POST /payment-runs` missing, the run-lock tests waited 10 s and failed with a vague message, so the reason for the failure was not visible. Gustavo Abreu told the agent to apply AGENT-41 unchanged. Kundan Singh's (test lead) decision on this change has not been reported to the agent; if he changes or rejects it, that is a later hand edit with its own entry. Agent-side: the success path is unchanged and no expected value was added or changed.

checks: `git apply --check` on AGENT-41 (on top of `11372b9`) and AGENT-43: passed. `python3 -m py_compile` on every `tests/api/*.py`: passed. pytest was not run (`pytest tests/api` is not in the allow list). Predicted from the docs: before the build, both run-lock tests fail within about 50 ms with "the first run ended before it reached the processor: status 404".

evidence: CS 690 Final Project Milestone handout 4b (each test fails because the endpoint is missing; at least two review changes with SHAs); `docs/design/S-6.md` D32, D36 step 4; Entries 87 and 90.

risk: The fast-failure path and the join check have never run, so their timing on a slow machine is unverified; a slow first request could still reach the 10 s deadline. Python cannot kill a thread: a run that hangs outside the gate fails the test, but its daemon thread may outlive the test and the schema teardown. The 409 test still depends on CD-1 option A and is marked `CD-001 pending`.

### Entry 92 — API Tests Red Run, Before the Lock (Deliverable 4b)

artifact: `evidence/final/api-red.txt` (new; raw output of `python -m pytest tests/api -v` at `3ce3ae3`, 3,063 lines, sha256 `6c048e6ede8e676523dd904d3acd7d4be4f39cfbc5fcaed8bf7a6fb950df94e3`). `prompts/102-FINAL-07-Red-Run.md` and this entry are from `agent-patches/AGENT-45-FINAL-ledger-and-prompt-red-run.patch` (AGENT-44, a combined red-run-and-lock draft, was not used). Branch `feat/final-milestone`, based on `3ce3ae3`. Commit: the commit on that branch that adds this entry. **This commit does not lock `tests/api/`:** the deny rule, the lock commit and the `final-tests-locked` tag come later, in their own commit and entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026, main agent; no subagent. The agent ran the red run on Gustavo Abreu's instruction ("run the red run and save api-red.txt"); the permission settings allowed the command.

prompts: Run the red run and save api-red.txt; commit the red run now, lock later (`prompts/102-FINAL-07-Red-Run.md`, section 1).

review: The agent checked every failure in `api-red.txt`. All 113 failures are tests of the two new routes, the typed models and OpenAPI, or INV-8 to INV-17, and each fails because the route or schema is missing: a `404 {"detail":"Not found"}` from an unknown path, or a missing OpenAPI part (`KeyError` on `requestBody`, `properties` or the new paths; model names absent from `components.schemas`). None fails on a fixture error, a timeout or a wrong expected value. The two passing new-route cases are `test_payment_runs_404_demo_mode_off_api[POST]` and `[GET]`, which are correct before and after the build (S-6 D36). Gustavo Abreu chose to commit the red run before the lock (option b) because Kundan Singh's G-3 decision and his answers to the six open review questions are not in yet. G-3 (may tests of existing behaviour pass in the red run) is not yet decided.

checks: `python -m pytest tests/api -v` at `3ce3ae3`: **113 failed, 179 passed, 1 warning in 644.49 s** (292 cases). Passing: AC-1 to AC-6, AC-18's schedule test, every existing error code, Content-Type on the existing routes, INV-1 to INV-7. The warning is Starlette's deprecation of `httpx` in its `TestClient` (it suggests `httpx2`); no dependency was changed. Entry 87 predicted most of the cases would be red; the measured split is 113 red and 179 green.

evidence: CS 690 Final Project Milestone handout 4b (run the tests and save `evidence/final/api-red.txt`, then the deny rule, commit, tag and push); Entries 87, 90 and 91; `docs/backend-design.md` §2–§7.

risk: Until the lock commit and the pushed `final-tests-locked` tag exist, `tests/api/` can still change without a hand-edit entry, and no build task (task 2 onward) should start. If Kundan Singh's answers change any test before the lock, this red run is out of date and must be run again and saved again. If G-3 is decided "no", the 179 passing cases need a recorded justification or a change of approach. The run took almost 11 minutes because each test creates and drops its own schema.

### Entry 93 — CD-001 Accepted by the Architecture Lead (Offline)

artifact: `docs/decisions/CD-001-architecture-decisions-for-acceptance.md`: Status set to ACCEPTED, the acceptance table filled in (CD-1 option A, CD-2 ADRs 0001–0006 confirmed, CD-3 409, CD-4 the seven messages as written), and the signature line replaced by a statement that the acceptance was given offline and reported by Gustavo Abreu. `prompts/103-FINAL-06-CD-001-Accepted.md` and this entry. All from `agent-patches/AGENT-46-FINAL-cd-001-accepted.patch`. Branch `feat/final-milestone`, based on `d1575cf`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026, main agent; no subagent. The agent recorded a human decision; it decided nothing.

prompts: "they have gotten back to me and agree with the approach offline", with the answers to the agent's follow-up questions (`prompts/103-FINAL-06-CD-001-Accepted.md`, section 1).

review: Sandeep Garg (architecture lead) accepted every item of CD-001 as proposed, offline. Gustavo Abreu reported this to the agent on December 7, 2026, and chose to have the agent record it rather than have Sandeep commit it himself. The agent did not copy or imitate a signature: the file says the acceptance was given offline and reported by Gustavo Abreu. Sandeep Garg has not written in the repository; he may add his own note later. With this acceptance, the "Decided by: Sandeep Garg" lines in ADRs 0001–0006 are confirmed (CD-2), and S-6 D36 and D37, `docs/backend-design.md` §4 and the `tests/api/` tests marked `CD-001 pending` stand as written.

checks: `git apply --check` on AGENT-46: passed. No tests were run: documentation only. No design doc, contract, ADR or test changed, because every item was accepted as proposed.

evidence: CS 690 Final Project Milestone handout 3b (each ADR says who decided); CD-001; Entries 84 and 86.

risk: The acceptance rests on Gustavo Abreu's report of an offline conversation; there is no record from Sandeep Garg himself in the repository. The `CD-001 pending` comments in `tests/api/` are now out of date but are left as they are, because the tests are about to be locked and comments do not change behaviour. CD-1 option A keeps the accepted residual risk that, in demo mode, a manager of one community can start charges in every community (ADR 0006).

### Entry 94 — Lock of `tests/api/` (Deliverable 4b)

artifact: `.claude/settings.json`: the deny rule `"Edit(./tests/api/**)"`, added by Gustavo Abreu by hand next to `"Edit(./tests/acceptance/**)"`; only that line is in this commit (his other local settings edits are not). `prompts/104-FINAL-07-Lock-tests-api.md` and this entry, from `agent-patches/AGENT-47-FINAL-ledger-and-prompt-lock.patch`. Branch `feat/final-milestone`, based on `9713c0d`. Commit: the commit on that branch that adds this entry; Gustavo Abreu tags it `final-tests-locked` and pushes the tag (`git tag final-tests-locked && git push origin final-tests-locked`).

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026, main agent; no subagent. The agent drafted this entry and committed it with the staged deny rule. The agent did not edit `.claude/settings.json`, create the tag or push.

prompts: "they have gotten back to me and agree with the approach offline", with the answers to the agent's follow-up questions (`prompts/104-FINAL-07-Lock-tests-api.md`, section 1).

review: Kundan Singh (test lead) reviewed the API tests offline and, as reported by Gustavo Abreu on December 7, 2026: accepted review change 1 (`11372b9`) and review change 2 (`3ce3ae3`) unchanged; decided G-3 yes, so tests of behaviour built in Milestones 1 and 2 may pass in the red run, and only the new endpoints, the typed models and the new error codes had to be red; and deferred the six open review questions (`today: null`, an empty body on `/payment-runs`, the `today` format, GET `/payment-runs` with demo mode on, 422 while the run lock is held, the "Dues are not set" case), so the tests are locked as written. Sandeep Garg's acceptance of CD-001 (Entry 93) means the tests marked `CD-001 pending` are locked as written.

checks: The tests in `tests/api/` are unchanged since the red run (`d1575cf`, at `3ce3ae3`: 113 failed, 179 passed), so `evidence/final/api-red.txt` is the red run of the locked tests. From now on `git diff --stat final-tests-locked HEAD -- tests/api tests/acceptance` must print nothing, or every changed file must have a hand-edit entry naming who and why (handout 4b, 4f). The deny rule was checked by `grep` in the committed `.claude/settings.json`.

evidence: CS 690 Final Project Milestone handout 4b (deny rule like the one for `tests/acceptance/`, commit, tag `final-tests-locked`, push); Entries 87, 90, 91, 92 and 93; AGENTS.md ("tests/api/, once the tag final-tests-locked exists").

risk: The approvals of Kundan Singh and Sandeep Garg were given offline and rest on Gustavo Abreu's report. The six deferred questions are now fixed by the tests as written; changing any of them needs the design doc and contract first, then a hand edit of a locked test. The deny rule blocks the agent's Edit tool but not shell commands, so the lock also depends on the human-only rule in AGENTS.md and on the tag check before `v1.0`. The `CD-001 pending` comments in `tests/api/` are out of date and stay, because only a person may edit the locked files.

### Entry 95 — Task 2: Typed Request and Response Models (INV-4, INV-7, INV-8, INV-14)

artifact: `tests/test_models.py` (new; 44 test functions, 215 cases), from `agent-patches/AGENT-48-FINAL-task-2-model-tests.patch`, written first; `app/models.py` (new: `RequestIn`, `ScheduleIn`, `ManualPaymentIn`, `PaymentRunIn`, `RequestOut`, `ScheduleOut`, `PaymentOut`, `RunResultOut`, `to_invalid`), from `agent-patches/AGENT-49-FINAL-task-2-models.patch`. `prompts/105-FINAL-task-2-Typed-Models.md` and this entry, from `agent-patches/AGENT-50-FINAL-ledger-and-prompt-task-2.patch`. Plan task 2 of `docs/plans/backend-plan.md`. Branch `feat/final-milestone`, based on `929b9ec` (the lock commit). Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026. The `test-writer` subagent wrote `tests/test_models.py` from the docs before any model code existed; the main agent wrote `app/models.py`, applied both patches and ran the tests.

prompts: Continue with Phase 5, task 2; approved, go ahead; approved, apply AGENT-48 and write app/models.py (`prompts/105-FINAL-task-2-Typed-Models.md`, section 1).

review: Gustavo Abreu approved the bounded-task plan (files: `app/models.py` and `tests/test_models.py` only), then approved the test patch as written, including three points the subagent flagged: `PaymentOut` drops `idempotency_key`, `processor_id` and `failed_on`; the request models' field order is asserted; and the readings of "exactly YYYY-MM-DD" and S-1 D9 (a trailing newline or ISO week date is invalid, `{"today": ""}` is "Invalid date", a padded category is unknown, a non-breaking space is trimmed). One change from the plan, approved with the task plan: `to_invalid` returns the message string, not an `Invalid` exception, because `app/models.py` must not import `app/main.py` (circular import) and task 2 does not change `main.py`; task 3 wraps it. Following S-6 D36 step 3 ("if present it must be a string"), `{"today": null}` is "Invalid request body"; the locked `tests/api/` do not test this (Kundan Singh's deferred question 1).

checks: `python -m pytest tests/test_models.py`: **215 passed, 1 warning in 0.55 s** (first run). Full `python -m pytest`: **113 failed, 596 passed, 1 warning in 669.57 s**; the 113 failures are the same `tests/api/` tests as in `evidence/final/api-red.txt` (compared by test name), as expected, because no route uses the models until task 3; 596 = 202 existing + 179 passing `tests/api/` + 215 new. No test file outside `tests/test_models.py` changed. The warning is Starlette's `httpx` deprecation.

evidence: CS 690 Final Project Milestone handout 4d (bounded task, one commit naming its IDs); `docs/backend-design.md` §4, §5, §7; `docs/design/S-1.md` D4, D6, D7, D8, D9; `docs/design/S-6.md` D1, D9, D12, D21, D36, D37, §5; `docs/plans/backend-plan.md` task 2.

risk: The models are not used by any route yet, so they protect nothing until task 3 wires them in; the check order (401, then 404, then 422) depends on task 3 validating the body inside a dependency. `ConfigDict(strict=True)` relies on Pydantic 2.14.4's strict JSON rules (bool and float are not ints), which `requirements.txt` now pins. The OpenAPI schema of `PaymentRunIn` shows `today` as nullable although an explicit null is refused; task 3 publishes the request schemas and may need to adjust that.

### Entry 96 — Task 3: Spec Layer for the Existing Routes (AC-1, AC-2, AC-18; INV-3, INV-5)

artifact: `app/main.py`: the ordered dependencies `community_resident` (caller 401, path id 404, resident membership 404) and `json_body(Model, access_dependency)` (body validated with the `app/models.py` models after the access check, 422 via `models.to_invalid`); the hand-written JSON parsing and inline checks removed; `response_model` on all six routes; each POST publishes its request schema through `openapi_extra`; all eight models registered under `components.schemas`; new handlers for `Exception` (500 "Internal server error", no traceback) and `RequestValidationError` (422 "Invalid request body"). From `agent-patches/AGENT-51-FINAL-task-3-spec-layer.patch`. `prompts/106-FINAL-task-3-Spec-Layer.md` and this entry, from `agent-patches/AGENT-52-FINAL-ledger-and-prompt-task-3.patch`. Plan task 3 of `docs/plans/backend-plan.md`. Branch `feat/final-milestone`, based on `b4dae5c`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026, main agent; no subagent (no test was added: the locked `tests/api/` and the existing S-1 and S-6 tests are the checks).

prompts: Continue with Phase 5, task 3; approved, go ahead; commit task 3 when the suite finishes (`prompts/106-FINAL-task-3-Spec-Layer.md`, section 1).

review: Gustavo Abreu approved the bounded-task plan (file: `app/main.py` only) and asked for the commit once the full suite finished. He did not ask for a reviewer run on this task; the plan schedules `reviewer` after tasks 6 and 7. Agent-side: the body is validated inside a dependency that depends on the access dependency, as ADR 0004 records, so the S-1 D6 order (401, then 404, then 422) holds and Content-Type is not read (D15). `membership["user_id"]` and `membership["community_id"]` replace the separate path and caller values; they come from the same membership row that `require_resident` returns.

checks: `python -m pytest tests/test_s1_requests.py`: **90 passed**. OpenAPI, Content-Type and check-order tests in `tests/api/test_spec_layer_api.py`: 11 passed, 8 failed (all 8 on `/payment-runs` or `.../manual-payments`). Full `python -m pytest`: **104 failed, 605 passed, 1 warning in 611.36 s**. Compared with `evidence/final/api-red.txt` by test name: no new failure, no failure outside `tests/api/`, and 9 cases turned green (113 → 104): the request-body schemas for requests and schedules, the named models, the response models of the four existing routes, the list response models, and `ScheduleOut` without `token`. No test changed.

evidence: CS 690 Final Project Milestone handout 4d; `docs/backend-design.md` §3, §5, §7; ADR 0004; `docs/design/S-1.md` D6, D7, D15; `docs/design/S-6.md` D12, D22; `docs/plans/backend-plan.md` task 3.

risk: The `Exception` handler returns 500 for any unexpected error; Starlette still re-raises it to the server log and to a default `TestClient`, which existing tests rely on. The OpenAPI document is built once per app and cached; a route added later in `create_app()` (tasks 6, 7, 10) must be registered before the first `/openapi.json` request. `PaymentRunIn` is published with `today` nullable although an explicit null is refused (Entry 95); no test checks nullability. Pydantic's JSON parser now reads request bodies instead of `json.loads`, so edge cases such as `NaN` are refused as "Invalid request body"; no existing test changed result.

### Entry 97 — Task 4: Runtime Settings and Processor Wiring (S-6 D28, D38)

artifact: `tests/test_runtime_settings.py` (new; 14 test functions, 36 cases), from `agent-patches/AGENT-53-FINAL-task-4-runtime-settings-tests.patch`, written first; `app/settings.py` (`PROCESSOR`, `FAKE_DECLINED_TOKENS`, `DEMO_MODE` read from the environment), `app/processor.py` (`configure_from_settings()`) and `app/main.py` (`__getattr__("app")` calls it once before `create_app()`), from `agent-patches/AGENT-54-FINAL-task-4-runtime-settings.patch`. `prompts/107-FINAL-task-4-Runtime-Settings.md` and this entry, from `agent-patches/AGENT-55-FINAL-ledger-and-prompt-task-4.patch`. Plan task 4 of `docs/plans/backend-plan.md`. Branch `feat/final-milestone`, based on `4e9d845`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026. The `test-writer` subagent wrote `tests/test_runtime_settings.py` from S-6 D20, D28, D29, D38 and backend-design §6 before the code changed; the main agent wrote the code, applied the patches and ran the checks.

prompts: Continue with Phase 5, task 4; approved, go ahead with task 4 (`prompts/107-FINAL-task-4-Runtime-Settings.md`, section 1).

review: Gustavo Abreu approved the bounded-task plan (files: `app/settings.py`, `app/processor.py`, `app/main.py`, `tests/test_runtime_settings.py`). He did not review the test patch separately before the code was written; the agent proceeded under the approved plan. Details the docs do not settle, taken from the approved plan and flagged by test-writer: the processor value is kept as given (case-sensitive, so `FAKE` and `" fake"` are refused); `DEMO_MODE` is on only for `true` or `1`, case-insensitive, so `on` and `yes` are off; declined tokens are trimmed and empty entries dropped. `create_app()` still never changes the processor (D28), so the processor a test installs is kept.

checks: `python -m pytest tests/test_runtime_settings.py`: **36 passed in 0.76 s**. Manual start check: `COMMUNITYCONNECT_PROCESSOR=bogus uvicorn app.main:app` exited with code 1 and `ValueError: Unknown COMMUNITYCONNECT_PROCESSOR: 'bogus'` (D38: any other value stops the app from starting). Full `python -m pytest`: **104 failed, 641 passed, 1 warning in 613.87 s**; the 104 failures are the same test ids as after task 3 (compared), all in the locked `tests/api/`; 641 = 605 + 36 new. No other test changed.

evidence: CS 690 Final Project Milestone handout 4d; `docs/design/S-6.md` D20, D28, D29, D38; `docs/backend-design.md` §6; `docs/plans/backend-plan.md` task 4.

risk: With the defaults (`stripe_test`) every scheduled charge stays `Pending`, because `StripeTestProcessor` is still a placeholder that raises `ProcessorUnavailable` (D20, D38); the demo must set `COMMUNITYCONNECT_PROCESSOR=fake`. A `FakeProcessor` installed from the settings lives in the server process, so its stored results are lost on restart (D29). `DEMO_MODE` has no effect until task 6. The runtime-settings tests reload `app.settings`; they restore it afterwards, but a future test that keeps a reference to an old settings value could see a stale value.

### Entry 98 — Task 5: Manager and Unit Access Helpers (INV-2, INV-16, INV-17)

artifact: `tests/test_access.py` (new; 14 test functions, 35 cases), from `agent-patches/AGENT-56-FINAL-task-5-access-tests.patch`, written first; `app/access.py` (`require_manager`, `require_any_manager`, `require_unit_in_community`; `require_payment_viewer` unchanged), from `agent-patches/AGENT-57-FINAL-task-5-access-helpers.patch`. `prompts/108-FINAL-task-5-Access-Helpers.md` and this entry, from `agent-patches/AGENT-58-FINAL-ledger-and-prompt-task-5.patch`. Plan task 5 of `docs/plans/backend-plan.md`. Branch `feat/final-milestone`, based on `588d1e5`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026. The `test-writer` subagent wrote `tests/test_access.py` from backend-design §2, S-6 D8, D23, D36 step 2, D37 steps 3–4, OQ4 and CD-001 before the code changed; the main agent wrote the helpers, applied the patches and ran the checks.

prompts: Continue with Phase 5, task 5; approved, go ahead with task 5; commit task 5 when the suite finishes (`prompts/108-FINAL-task-5-Access-Helpers.md`, section 1).

review: Gustavo Abreu approved the bounded-task plan (files: `app/access.py`, `tests/test_access.py`) and asked for the commit once the full suite finished. He did not review the test patch separately. Details the docs do not settle, taken from the approved plan and flagged by test-writer: `require_manager` returns the membership row, the other two helpers return None; an unknown user id gets `NotFound` from the helpers (the routes give 401 earlier, S-6 D36 and D37 step 1). Agent-side: all SQL stays in `app/access.py` with `%s` placeholders; `require_manager` reuses `require_member`.

checks: `python -m pytest tests/test_access.py`: **35 passed in 38.85 s**. Full `python -m pytest`: **104 failed, 676 passed, 1 warning in 655.12 s**; the 104 failures are the same test ids as after task 4 (compared), all in the locked `tests/api/`; 676 = 641 + 35 new. No other test changed.

evidence: CS 690 Final Project Milestone handout 4d; `docs/backend-design.md` §2 INV-2, INV-16, INV-17; `docs/design/S-6.md` D8, D23, D36, D37, OQ4; `docs/decisions/CD-001-architecture-decisions-for-acceptance.md` CD-1; `docs/plans/backend-plan.md` task 5.

risk: No route uses the helpers until tasks 6 and 7, so INV-17 is not yet enforced over HTTP. `require_any_manager` gives any manager of any community the run (CD-1 option A, accepted residual risk in ADR 0006). `require_unit_in_community` checks only that the unit belongs to the community; whether the community has dues is checked later, in `record_manual_payment` (task 7).

### Entry 99 — Task 6: Payment-Run Endpoint with Run Lock (AC-19, AC-20, AC-22; INV-10, INV-11, INV-13, INV-15)

artifact: `tests/test_run_lock.py` (new; 8 tests), from `agent-patches/AGENT-59-FINAL-task-6-run-lock-tests.patch`, written first; `app/db.py` (`RUN_LOCK_KEY`, `payment_run_lock()`) and `app/main.py` (`any_manager` dependency; `POST /payment-runs`, registered only when `settings.DEMO_MODE` is on), from `agent-patches/AGENT-60-FINAL-task-6-payment-runs.patch`. `prompts/109-FINAL-task-6-Payment-Runs.md` and this entry, from `agent-patches/AGENT-61-FINAL-ledger-and-prompt-task-6.patch`. Plan task 6 of `docs/plans/backend-plan.md`. Branch `feat/final-milestone`, based on `ac8315d`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026. The `test-writer` subagent wrote `tests/test_run_lock.py` from S-6 D31, D32 and INV-15 before the code changed; the main agent wrote the code, applied the patches and ran the checks.

prompts: Continue with Phase 5, task 6; approved, go ahead with task 6; commit task 6 when the suite finishes; let's complete the rest of the tasks (`prompts/109-FINAL-task-6-Payment-Runs.md`, section 1).

review: Gustavo Abreu approved the bounded-task plan (files: `app/main.py`, `app/db.py`, `tests/test_run_lock.py`) and asked for the commit once the full suite finished. He did not review the test patch separately. Check order follows S-6 D36: caller (401), manager in any community (404, CD-1 option A), `PaymentRunIn` body (422), run lock (409 "Payment run already in progress", nothing runs), then `run_due_payments(today)` with `today` from the body or the UTC date of `clock.now()`; a run that stops reaches the task 3 handler (500). The route is a plain `def`, so a blocking run does not stall the event loop. The lock uses its own autocommit connection and always unlocks and closes in `finally` (D31, D32). The test-writer flagged that the docs do not fix the key value or require a separate connection; both come from the approved plan. The `reviewer` run required after tasks 6 and 7 (handout 4d) follows this commit.

checks: `python -m pytest tests/test_run_lock.py`: **8 passed**. Run-route tests in `tests/api` (AC-18 to AC-20, AC-22, `test_payment_runs_*`, INV-10, 11, 13, 15): 39 passed, 1 failed (`test_inv13`, at its last line, which calls the manual-payment route of task 7). Full `python -m pytest`: **64 failed, 724 passed, 1 warning in 664.11 s**; no failure is new compared with task 5 (compared by test id), and every remaining failure needs the manual-payment route; 40 `tests/api` cases turned green (104 → 64); 724 = 676 + 40 + 8.

evidence: CS 690 Final Project Milestone handout 4d; `docs/design/S-6.md` D16, D31, D32, D36; `docs/backend-design.md` §2 INV-15, §4, §5; `docs/decisions/CD-001-architecture-decisions-for-acceptance.md` CD-1; `docs/plans/backend-plan.md` task 6.

risk: With CD-1 option A, in demo mode any manager can start a run that charges every community (accepted residual risk, ADR 0006). The advisory lock is database-wide, so two schemas in the same database (for example tests running in parallel) share it; tests run sequentially today. Runs started outside the endpoint (tests, a future D19 command) do not take the lock (D32). The threaded 409 test passed once; its stability across many runs is not measured.

### Entry 100 — Task 7: Manual-Payment Endpoint (AC-21; INV-9, INV-12, INV-14, INV-17)

artifact: `tests/test_manual_payment_errors.py` (new; 11 test functions, 15 cases), from `agent-patches/AGENT-62-FINAL-task-7-manual-payment-tests.patch`, written first; `app/db.py` (`create_manual_payment` returns `(None, "NoDues")`), `app/payments.py` (`DuesNotConfigured(ValueError)`) and `app/main.py` (`community_manager_unit` dependency and `POST /communities/{community_id}/units/{unit_id}/manual-payments`), from `agent-patches/AGENT-63-FINAL-task-7-manual-payments-v2.patch` (the first AGENT-63 picked up compiled cache files, failed `git apply --check` and was not used). `evidence/final/reviewer-task-6.json` (raw headless `reviewer` output for task 6). `prompts/110-FINAL-task-7-Manual-Payments.md` and this entry, from `agent-patches/AGENT-64-FINAL-ledger-and-prompt-task-7.patch`. Plan task 7 of `docs/plans/backend-plan.md`. Branch `feat/final-milestone`, based on `2990697`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026. The `test-writer` subagent wrote `tests/test_manual_payment_errors.py` from S-6 D13, D27, D28, D30, OQ5 and INV-9, INV-12 before the code changed; the main agent wrote the code, applied the patches and ran the checks. The `reviewer` subagent ran headless on task 6 through `scripts/review_task.sh ac8315d 2990697 task-6` (cost reported by the tool: $0.75).

prompts: Continue with Phase 5, task 7; approved, go ahead with task 7; commit task 7 when the suite finishes; commit task 7 and 8 when the suite finishes (`prompts/110-FINAL-task-7-Manual-Payments.md`, section 1).

review: Gustavo Abreu approved the bounded-task plan and asked for the commit once the suite finished. He did not review the test patch separately. Check order follows S-6 D37: caller (401), path ids, manager of the community and unit in the community (404), `ManualPaymentIn` body (422), then `record_manual_payment`, with `AlreadyPaid` → 409 "Payment already recorded", `PaymentPending` → 409 "Scheduled payment is pending" (OQ5) and `DuesNotConfigured` → 409 "Dues are not set" (CD-3). The route is not demo-gated (D37). Task 6 reviewer result: verdict `pass`, one minor finding (`app/db.py:116`, INV-15): if the run raises and `pg_advisory_unlock` then also raises, the unlock error hides the run error; the response is still 500 and closing the connection still releases the lock. Not fixed: reported to Gustavo Abreu, who has not decided yet. Test-writer open point: the order of the no-dues and invalid-month checks is not settled by D27 or D9; the month is still checked first.

checks: `python -m pytest tests/test_manual_payment_errors.py`: **15 passed**. Full `python -m pytest`, run with tasks 7 and 8 both applied (they change different files): **820 passed, 0 failed, 1 warning in 720.34 s**. Every one of the 64 `tests/api` cases still red after task 6 now passes, so all of `tests/api` and every acceptance test pass; 820 = 724 + 64 + 15 (task 7) + 17 (task 8). No test changed.

evidence: CS 690 Final Project Milestone handout 4d (bounded task; reviewer report saved in `evidence/final/`); `docs/design/S-6.md` D13, D27, D28, D30, D37, OQ5; `docs/backend-design.md` §2, §4, §5; `docs/decisions/CD-001-architecture-decisions-for-acceptance.md` CD-3, CD-4; `docs/plans/backend-plan.md` task 7.

risk: The manual-payment endpoint records no audit trail of who entered a payment and accepts a future billing month (S-6 D9, D37, unchanged). The suite result covers tasks 7 and 8 together, not each alone. The `reviewer` run on task 7 (handout 4d, plan) has not run yet. The task 6 reviewer finding remains open.

### Entry 101 — Task 8: `seed.set_request_status` for the AC-6 Demo (S-1 D13, D17 FA-4)

artifact: `tests/test_seed.py` (new; 6 test functions, 17 cases), from `agent-patches/AGENT-65-FINAL-task-8-seed-status-tests.patch`, written first; `app/seed.py` (`REQUEST_STATUSES` and `set_request_status(request_id, status)`), from `agent-patches/AGENT-66-FINAL-task-8-set-request-status.patch`. `prompts/111-FINAL-task-8-Set-Request-Status.md` and this entry, from `agent-patches/AGENT-67b-FINAL-ledger-and-prompt-task-8.patch`. Plan task 8 of `docs/plans/backend-plan.md`. Branch `feat/final-milestone`, based on `fbb88ae`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026. The `test-writer` subagent wrote `tests/test_seed.py` from S-1 D13, D17 (FA-4), D21 and AC-6 before the code changed; the main agent wrote the function, applied the patches and ran the checks.

prompts: Commit task 6 when the suite finishes, let's complete the rest of the tasks; continue with Phase 5, task 8; commit task 7 and 8 when the suite finishes (`prompts/111-FINAL-task-8-Set-Request-Status.md`, section 1).

review: Gustavo Abreu asked to complete the remaining tasks of the approved backend plan and to commit tasks 7 and 8 when the suite finished; he did not approve a separate task 8 plan or review the test patch. The function follows S-1 D17 FA-4 exactly: `ValueError` for an unknown request id or a status other than `Open`, `In progress` or `Resolved` (exact, case-sensitive); the API still exposes no status change (D13, S-2), checked by 405 for PATCH and PUT. Test-writer open point: D17 does not say whether setting the status a request already has is allowed; it is allowed and not tested.

checks: `python -m pytest tests/test_seed.py`: **17 passed** (the subagent's report estimated 18 cases; pytest collected 17). Full `python -m pytest`, run with tasks 7 and 8 both applied: **820 passed, 0 failed, 1 warning in 720.34 s** (Entry 100). No other test changed.

evidence: CS 690 Final Project Milestone handout 4d; `docs/design/S-1.md` D13, D17, D21 (FA-4); `docs/requirements/backlog.md` AC-6; `docs/plans/backend-plan.md` task 8.

risk: `set_request_status` changes data without any authorization; it is for the demo loader and tests only and has no endpoint. The suite result covers tasks 7 and 8 together.

### Entry 102 — Task 9: Demo-Data Loader (FM-7-1; AC-6, AC-18, AC-19, AC-22 demo)

artifact: `tests/test_load_demo_data.py` (new; 13 tests), from `agent-patches/AGENT-67-FINAL-task-9-demo-loader-tests.patch`, written first; `scripts/load_demo_data.py` (new) and `app/seed.py` (`schema_is_empty()`), from `agent-patches/AGENT-71-FINAL-task-9-demo-loader.patch`. `evidence/final/demo-data.txt` (raw output: the loader run on a fresh empty schema, then again on the same schema). `evidence/final/reviewer-task-7.json` and `evidence/final/reviewer-task-7-rerun.json` (raw headless `reviewer` output for task 7). `prompts/112-FINAL-task-9-Demo-Data-Loader.md` and this entry, from `agent-patches/AGENT-72-FINAL-ledger-and-prompt-task-9.patch`. Plan task 9 of `docs/plans/backend-plan.md`. Branch `feat/final-milestone`, based on `2c3f798`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026. The `test-writer` subagent wrote `tests/test_load_demo_data.py` before the loader existed; the main agent wrote the loader and `seed.schema_is_empty()`, applied the patches and ran the checks. The `reviewer` subagent ran headless on task 7 twice through `scripts/review_task.sh 2990697 fbb88ae`: the first run was interrupted before it reviewed anything and reports `fail` only for that reason (cost $0.30); the re-run reports `pass` with two minor findings (cost $0.54).

prompts: Continue with Phase 5, task 9; commit task 9 when the suite finishes (`prompts/112-FINAL-task-9-Demo-Data-Loader.md`, section 1), and the human's answer to the agent's question about where the empty-schema query may live.

review: Gustavo Abreu asked to complete the remaining plan tasks and to commit task 9 when the suite finished. AGENTS.md allows SQL only in five `app/` files and no API route lists communities, so the agent asked how the loader should check for an empty schema; Gustavo chose "Add seed.schema_is_empty()", which widens task 9's file list to `app/seed.py`. Demo-data choices by the agent, not business rules: the backlog sample people and communities, plus R5 (a resident of Mountain Ridge unit 14) so AC-18 has an ACH schedule; Mountain Ridge dues 18500 cents; R1 has two requests (one set to "In progress" for AC-6); schedules R1 debit `pm_card_visa` (AC-19), R3 debit `pm_card_chargeDeclined` (AC-22), R5 ACH (AC-18); no payments. Task 7 re-run findings, both minor and not fixed, reported to Gustavo Abreu, undecided: `app/db.py:158` `create_pending_payment` is unused and lacks the unit-row lock (INV-9); `app/db.py:299` checks missing dues before Paid/Pending while D37 step 6 lists them in the other order (not settled by the design; cannot matter today).

checks: `python -m pytest tests/test_load_demo_data.py tests/test_seed.py`: **30 passed** (13 + 17). Full `python -m pytest`: **833 passed, 0 failed, 1 warning in 770.89 s** (820 + 13). Manual check (`evidence/final/demo-data.txt`): on a fresh schema in the test database the loader printed the eight users and exited 0; run again on the same schema it printed "is not empty; nothing was loaded" and exited 1; the schema was then dropped.

evidence: CS 690 Final Project Milestone handout 7 (demo data loaded by one command, never the tests' data); `docs/plans/backend-plan.md` task 9; `docs/requirements/backlog.md` sample data and AC-6, AC-18, AC-19, AC-22; `docs/design/S-1.md` D13, D17; `docs/design/S-6.md` D12, D14, D30, D36; AGENTS.md (where SQL may live).

risk: Demo user ids depend on loading into an empty schema (they start at 1 in a fresh schema; the tests find community ids by probing ids 1 to 50). The loader uses `TestClient(create_app())`, so it runs `init_db()` and needs the database the settings name; with `.env` it loads into `COMMUNITYCONNECT_DB_SCHEMA` (default `public`). It prints Starlette's `httpx` deprecation warning. The schedules use test tokens only; no real card or bank account is involved.

### Entry 103 — Task 10: Built Page Served at `/app/` (ADR 0005; S-1 FA-1, D21)

artifact: `tests/test_static.py` (new; 9 tests), from `agent-patches/AGENT-68-FINAL-task-10-static-page-tests.patch`, written first; `app/main.py` (`WEB_DIST`, default `web/dist`; `create_app()` mounts it at `/app` with Starlette `StaticFiles(html=True)` only when `index.html` exists; no catch-all route), from `agent-patches/AGENT-73-FINAL-task-10-static-page.patch`. `prompts/113-FINAL-task-10-Static-Page.md` and this entry, from `agent-patches/AGENT-74-FINAL-ledger-and-prompt-task-10.patch`. Plan task 10 of `docs/plans/backend-plan.md`. Branch `feat/final-milestone`, based on `a92db7e`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026. The `test-writer` subagent wrote `tests/test_static.py` from ADR 0005, S-1 FA-1, D21 and backend-design §3, §4 before the code changed; the main agent wrote the mount, applied the patches and ran the checks.

prompts: Continue with Phase 5, task 10; commit task 10 when the suite finishes (`prompts/113-FINAL-task-10-Static-Page.md`, section 1).

review: Gustavo Abreu asked to complete the remaining plan tasks and to commit task 10 when the suite finished; he did not approve a separate task 10 plan or review the test patch. A missing file under `/app/` returns the same JSON `{"detail": "Not found"}` as every other 404, through the existing HTTP-error handler (backend-design §3). Not settled by the docs and not tested (test-writer open points): `GET /app` without the trailing slash, methods other than GET under `/app/`, and client-side route fallback to `index.html`.

checks: `python -m pytest tests/test_static.py`: **9 passed**. Full `python -m pytest`: **841 passed, 1 error, 1 warning in 854.68 s**. The error was in the setup of `tests/test_s1_requests.py::test_d10_d19_list_for_non_residents_is_404[R2]`, a file task 10 does not touch: `psycopg.OperationalError: consuming input failed: server closed the connection unexpectedly` while the `tests/conftest.py` fixture was creating its schema. The PostgreSQL log shows `could not receive data from client: Connection reset by peer` at 04:30:08 UTC and no server crash. Re-run: that test **5 passed**; `tests/test_s1_requests.py` and `tests/test_static.py` together **99 passed**. 841 + the 1 errored case = 842 = 833 + 9. No test changed.

evidence: CS 690 Final Project Milestone handout 5 and 7 (the page is served by the app); ADR 0005; `docs/design/S-1.md` FA-1, D21; `docs/backend-design.md` §3, §4; `docs/plans/backend-plan.md` task 10.

risk: The full-suite run for this commit was not clean (one transient connection error, verified by re-running, not by a second full run). The PostgreSQL log also shows a failed password login for user `postgres` about every 5 seconds since 2026-12-07 05:23 UTC from some other client on this machine; it is not from the tests (they connect successfully) but is unexplained and may relate to the dropped connection. `web/dist` does not exist until Phase 6, so `/app/` is 404 today.

### Entry 104 — Task 11: Makefile, `.env.example` and the Database Port Setting (FM-7-1, FM-7-3)

artifact: `Makefile` (new: `install`, `db`, `run`, `dev`, `test`, `test-backend`, `test-page`, `demo-data`, `mutation`, `openapi`), `.env.example` (new: every setting of backend-design §6 with local placeholders; demo values `PROCESSOR=fake`, `DEMO_MODE=true` marked as never for production; `STRIPE_TEST_KEY` marked unused) and `docker-compose.yml` (host port `${COMMUNITYCONNECT_DB_PORT:-5432}`), from `agent-patches/AGENT-69-FINAL-task-11-makefile-env.patch`. `evidence/final/make-test.txt` (raw output of `make test`). `prompts/114-FINAL-task-11-Makefile-Env.md` and this entry, from `agent-patches/AGENT-78-FINAL-ledger-and-prompt-task-11.patch`. Plan task 11 of `docs/plans/backend-plan.md`. Branch `feat/final-milestone`, based on `7600c56`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 7, 2026, main agent; no subagent wrote this task.

prompts: Continue with Phase 5, task 11; commit task 11 when the suite finishes (`prompts/114-FINAL-task-11-Makefile-Env.md`, section 1).

review: Gustavo Abreu asked to complete the remaining plan tasks and to commit task 11 when the suite finished; he did not approve a separate task 11 plan. Design choices by the agent: `run`, `dev`, `demo-data` and `openapi` load `.env`; `test` does not, so a demo setting never changes a test run; `db` waits for `pg_isready`; `test-page` and the `npm` steps are skipped with a message until the page exists; `mutation` installs `requirements-mutation.txt` first. The page scaffold (Phase 6, AGENT-76-v2) was briefly applied while `make test` ran and was un-applied (`git apply -R`) before `make test` reached its page step, so this run did not see it.

checks: Every target checked with `make -n` (commands as intended); `docker compose config` resolves the port to 5432 by default. `make test`: **842 passed, 0 failed, 1 warning in 799.73 s; coverage 96.32% (branch coverage on, gate 80%: reached); "No page yet (web/): page tests skipped."; make exit 0** (`evidence/final/make-test.txt`). The plan's check, `make test` passing on a team member's machine, and the fresh-clone check (handout 7) are still to be done by a human.

evidence: CS 690 Final Project Milestone handout 4a and 7 (one command per job; `.env.example`); `docs/backend-design.md` §6; `docs/plans/backend-plan.md` task 11; Entries 89, 102.

risk: The Makefile targets have been run here only on one Intel Mac with Docker and Python 3.12; `make install`, `make run` and `make demo-data` have not been run end to end yet. `.env.example` enables demo mode and the fake processor for the local demonstration; copying it to a real deployment would turn on the payment-run endpoint (ADR 0006). AGENTS.md still lists these commands as provisional until the fresh-clone check.

### Entry 105 — Task 12: OpenAPI Export Script (handout 2b; backend-design §7)

artifact: `tests/test_export_openapi.py` (new; 11 test functions, 12 cases), from `agent-patches/AGENT-70-FINAL-task-12-openapi-export-tests.patch`, written first; `scripts/export_openapi.py` (new: `build()` with DEMO_MODE on and restored, `render()` stable JSON, `main()` with `--output` and `--check`), from `agent-patches/AGENT-79-FINAL-task-12-openapi-export.patch`. `prompts/115-FINAL-task-12-OpenAPI-Export.md` and this entry, from `agent-patches/AGENT-81-FINAL-ledger-and-prompt-task-12.patch`. Plan task 12 of `docs/plans/backend-plan.md`. Branch `feat/final-milestone`, based on `a9b83d3`. Commit: the commit on that branch that adds this entry. `docs/openapi.json` itself is exported and committed separately, on the human's instruction.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026. The `test-writer` subagent wrote `tests/test_export_openapi.py` from backend-design §4, §7 and S-6 D36 before the script existed; the main agent wrote the script, applied the patches and ran the checks.

prompts: Continue with Phase 5, task 12; commit task 12 when the suite finishes; commit docs/openapi.json when the export is done; run the green run when task 12 is done (`prompts/115-FINAL-task-12-OpenAPI-Export.md`, section 1).

review: Gustavo Abreu asked to complete the remaining plan tasks and to commit task 12 when the suite finished; he did not approve a separate task 12 plan or review the test patch. The test-writer added one test beyond the brief: `build()` must equal the served `/openapi.json` in demo mode (the plan's check for task 12).

checks: `python -m pytest tests/test_export_openapi.py`: **12 passed**. Full `python -m pytest -v` on the code of this commit: **854 passed, 0 failed, 1 warning in 958.92 s** (842 + 12); that run is the handout 4f green run, saved as `evidence/final/green.txt` and committed with its own entry. The Phase 6 scaffold files were present, untracked, in the working tree during the run; they contain no Python and pytest does not collect them.

evidence: CS 690 Final Project Milestone handout 2b; `docs/backend-design.md` §4, §7; `docs/design/S-6.md` D36; `docs/plans/backend-plan.md` task 12.

risk: `docs/openapi.json` goes stale after any later contract change unless `make openapi` is run again; `python scripts/export_openapi.py --check` exits 1 in that case and should be run before `v1.0`. The export needs a reachable database because `create_app()` runs `init_db()`.

### Entry 106 — `docs/openapi.json` Exported (handout 2b)

artifact: `docs/openapi.json` (new, 17,082 bytes), the raw output of `python scripts/export_openapi.py` at `65ca391`. `prompts/116-FINAL-OpenAPI-JSON.md` and this entry, from `agent-patches/AGENT-82-FINAL-ledger-and-prompt-openapi-json.patch`. Branch `feat/final-milestone`, based on `65ca391`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent; no subagent. The file is tool output from `scripts/export_openapi.py` (task 12).

prompts: Commit docs/openapi.json when the export is done (`prompts/116-FINAL-OpenAPI-JSON.md`, section 1).

review: `docs/` is human-owned and the plan said a human commits this file; Gustavo Abreu told the agent to commit it. The agent checked the content against `docs/backend-design.md` §4 and §7: 7 paths with 8 methods (`/communities/{community_id}/requests` GET and POST; `/requests/{request_id}` GET; `.../payment-schedules` POST; `.../payment-schedules/mine` GET; `.../payments` GET; `/payment-runs` POST; `.../units/{unit_id}/manual-payments` POST) and the 8 models `RequestIn`, `ScheduleIn`, `ManualPaymentIn`, `PaymentRunIn`, `RequestOut`, `ScheduleOut`, `PaymentOut`, `RunResultOut`.

checks: `python scripts/export_openapi.py --check`: exit 0 (the file matches the live app with demo mode on). No tests run: no code changed.

evidence: CS 690 Final Project Milestone handout 2b ("docs/openapi.json if generated"); `docs/backend-design.md` §4, §7; Entry 105.

risk: FastAPI also publishes its default `HTTPValidationError` and `ValidationError` schemas for 422 responses, but every 422 body this API returns is `{"detail": "<message>"}` (backend-design §3), so the document describes the 422 body shape inaccurately; fixing it would mean overriding the default 422 response in the OpenAPI document (a later, separate change). The file goes stale after any contract change; run `--check` before `v1.0`.

### Entry 107 — Green Run and Lock Check (Deliverable 4f), with the Task 6 and 7 Reviewer Runs (4d)

artifact: `evidence/final/green.txt` (raw output of `python -m pytest -v` on the code of `65ca391`) and `evidence/final/lock-check.txt` (raw output of the lock check). `prompts/117-FINAL-Green-Run.md` and this entry, from `agent-patches/AGENT-83-FINAL-ledger-and-prompt-green-run.patch`. Branch `feat/final-milestone`, based on `25cead2`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent. The headless `reviewer` subagent runs recorded below ran through `scripts/review_task.sh` (`claude -p`, the model of the local Claude Code CLI; its version is not printed in the JSON).

prompts: Run the green run when task 12 is done (`prompts/117-FINAL-Green-Run.md`, section 1).

review: **Green run (4f).** Every test passes: all of the locked `tests/api/`, the Milestone 1 and 2 acceptance and regression tests, and the new unit tests of tasks 2 to 12. **Lock check (4f).** The tag `final-tests-locked` does not exist in this clone (Gustavo Abreu was asked to create and push it on the lock commit `929b9ec`), so the check ran against `929b9ec` directly: `git diff --stat 929b9ec HEAD -- tests/api tests/acceptance` printed nothing. **Reviewer runs (4d; FM-8-2 asks for an entry per run).** (1) Task 6, `scripts/review_task.sh ac8315d 2990697 task-6`, `evidence/final/reviewer-task-6.json`: verdict `pass`, one minor finding, `app/db.py:116` (INV-15): an error from `pg_advisory_unlock` after a failed run would hide the run's own error; cost $0.75. (2) Task 7, first run, `evidence/final/reviewer-task-7.json`: interrupted before it reviewed anything; verdict `fail` only for that reason; cost $0.30. (3) Task 7 re-run, `evidence/final/reviewer-task-7-rerun.json`: verdict `pass`, two minor findings, `app/db.py:158` (INV-9: `create_pending_payment` is unused and lacks the unit-row lock) and `app/db.py:299` (AC-21: the no-dues check comes before the Paid/Pending checks, while S-6 D37 step 6 lists them in the other order; not settled by the design); cost $0.54. All three findings are open: reported to Gustavo Abreu, who has not decided.

checks: `python -m pytest -v`: **854 passed, 0 failed, 1 warning in 958.92 s** (the warning is Starlette's `httpx` deprecation). Lock check: no output. `make test` at `a9b83d3` (Entry 104): 842 passed, coverage 96.32% (gate 80%).

evidence: CS 690 Final Project Milestone handout 4d (reviewer report in `evidence/final/`), 4f (green run and lock check; run the lock check again before `v1.0`); Entries 94, 99, 100, 102, 104, 105.

risk: The lock check must be run again against the real `final-tests-locked` tag once it exists, and again before `v1.0`. Three minor reviewer findings are open. The green run covers the backend only; the page (Phase 6) and its tests are not part of it.

### Entry 108 — Phase 6 Step 1: Page Scaffold (ADR 0005; handout 5)

artifact: `package.json` and `package-lock.json` (new; `react`/`react-dom` 19.3.1, dev `vite` 8.4.1, `@vitejs/plugin-react` 6.3.1, `vitest` 5.1.2, `@vitest/coverage-v8` 5.1.2, `jsdom` 31.0.1, `@testing-library/react` 16.3.3, all pinned), `.nvmrc` (22), `vite.config.js` (root `web`, base `/app/`, output `web/dist`, dev proxy for `/communities`, `/requests`, `/payment-runs`, Vitest on jsdom with an 80% line threshold), `web/index.html`, `web/src/main.jsx`, `web/src/App.jsx`, `web/src/App.test.jsx`, and three `.gitignore` lines (`node_modules/`, `web/dist/`, `coverage/`). From `agent-patches/AGENT-76-FINAL-phase6-page-scaffold-v2.patch` (AGENT-76 without `-v2` included `.gitignore` and did not apply over the human's local `.gitignore` edit), `AGENT-80` (the `.gitignore` lines, staged alone on top of the committed file), `AGENT-84` and `AGENT-85` (Node engine range). `prompts/118-FINAL-Phase6-Page-Scaffold.md` and this entry, from `agent-patches/AGENT-86-FINAL-ledger-and-prompt-scaffold.patch`. Branch `feat/final-milestone`, based on `822d64a`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent; no subagent. `npm install` and `npm ci` were run by Gustavo Abreu; the agent ran one `npm install --no-save @rolldown/binding-darwin-x64@1.3.4` on his explicit authorization, and ran `npm test`, `npm run coverage` and `npm run build` with Homebrew Node 25.6.0 / npm 11.8.0 (no Node 22 in the agent's shell).

prompts: Continue with Phase 6; approved, Node 22 is now active; npm install done, commit the scaffold; npm ci done, commit the scaffold; please make sure there is git ignore; binding installed, commit the scaffold; authorized, install the binding (`prompts/118-FINAL-Phase6-Page-Scaffold.md`, section 1).

review: Gustavo Abreu approved the eight packages and versions and the scaffold plan. Gustavo's `npm install` created `package-lock.json` (it lists every platform's optional Rolldown binding), but `node_modules` repeatedly lacked `@rolldown/binding-darwin-x64`, so Vite and Vitest could not start ("Cannot find native binding", npm/cli#4828); the agent checked the lockfile and npm configuration and, with explicit authorization, installed the one binding with `--no-save` (no change to `package.json` or the lockfile). That install warned `EBADENGINE`: `jsdom` 31.0.1 and `w3c-xmlserializer` 6.0.0 require Node `^22.22.2 || ^24.15.0 || >=26.0.0`, and `vitest` 5.1.2 requires `^22.12.0 || ^24.0.0 || >=26.0.0`; so the agent narrowed `engines.node` (package.json and the lockfile's root entry) from the planned `>=22.12` to `^22.22.2 || ^24.15.0 || >=26.0.0`. Gustavo's Node 22.12.0 and the agent's 25.6.0 are both outside that range.

checks: `npm test`: **1 passed** (after the engine change too). `npm run coverage`: 100% lines (1/1; gate 80%). `npm run build`: `web/dist/index.html` and one JS asset (219.06 kB). `git diff --cached` for `.gitignore` showed only the three new lines (the human's local `.claude/settings.json` line stays out).

evidence: CS 690 Final Project Milestone handout 5 and 6a (page coverage gate); ADR 0005; `docs/plans/backend-plan.md` Phase 6; AGENTS.md (no dependency without asking; `package.json` with its committed `package-lock.json`).

risk: The page checks ran on Node 25.6.0, an odd-numbered release outside the supported range; they should be re-run on Node 22.22.2 or later (`nvm install 22`). A plain `npm ci` on this machine has twice skipped the native Rolldown binding; the cause is not found, so a fresh clone may need the same `--no-save` install, which the README should mention if it recurs. AGENTS.md still says "Node 22 LTS" without the minor version.

### Entry 109 — API Property Test (Deliverable 6b; INV-9, INV-13, INV-14)

artifact: `tests/test_api_properties.py` (new), from `agent-patches/AGENT-75-FINAL-phase7-api-property-test.patch`; `evidence/final/property-test.txt` (raw output of its run). `prompts/119-FINAL-API-Property-Test.md` and this entry, from `agent-patches/AGENT-87-FINAL-ledger-and-prompt-property-test.patch`. Branch `feat/final-milestone`, based on `a76e060`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026. The `test-writer` subagent wrote the test (expected values from `docs/backend-design.md` §2–§5 and S-6 D16, D18, D25, D27, D30, D35, D36, D37, OQ4, OQ5); the main agent applied and ran it.

prompts: Is there a way to parallelize the work; yes, start B to E in parallel; please help me get to the final outcome if we can parallelize (`prompts/119-FINAL-API-Property-Test.md`, section 1).

review: Gustavo Abreu approved stream C (Phase 7 drafts) and asked to parallelize toward the final outcome; he has not reviewed the test itself. The test: Hypothesis draws 1 to 15 API requests per example (schedules as R1 or R3 with valid and invalid method, day and token; `POST /payment-runs` as M1 with a valid, absent, invalid or non-string `today`; manual payments as M1, R1 or B1 with a valid, invalid or non-string month; payment lists as R1, M1 or B1) on a fresh schema, and after every request checks: never 500; every 4xx body exactly `{"detail": <str>}`; exact status and message where the contract fixes them; through the API, at most one Paid payment per unit and month (INV-9), every amount > 0 and month 2026-12 (INV-14), and no completed payment changes once seen (INV-13). Settings: `max_examples=25`, `derandomize=True`, `deadline=None`. Test-writer open points: strict-type cases rely on §7's "strict types" wording; `"20261205"` style dates were avoided as not clearly settled.

checks: `python -m pytest -v tests/test_api_properties.py`: **1 passed, 1 warning in 24.37 s** (`evidence/final/property-test.txt`). Not yet part of a full-suite run; the next full run will include it.

evidence: CS 690 Final Project Milestone handout 6b; `docs/backend-design.md` §2 (INV-9, INV-13, INV-14), §3–§5; Entries 87, 107.

risk: With `derandomize=True` the same 25 examples run every time, so the test finds nothing new on re-runs; more examples (or `derandomize=False` in a separate run) would explore more. It checks INV-9, INV-13 and INV-14 only through the API's list, so a bug that hides a row from the list would also hide it from the check.

### Entry 110 — Phase 6 Step 2: v0 Page on a localStorage Data Module (handout 5; S-1 FA-1, S-6 FA-1/FA-2)

artifact: `web/src/api/data.js` (new: the page's only data module, v0 on localStorage; async `setCurrentUser`, `getCurrentUser`, `resetStore`, `submitRequest`, `listRequests`, `getRequest`, `createSchedule`, `getMySchedule`, `listPayments`, `runPayments`, `recordManualPayment`, each resolving to `{ok, status, data | detail}`), `web/src/demo.js` (new: the demo users, communities, units, categories and methods as the demo loader creates them), `web/src/panels/` (new: `RequestsPanel`, `SchedulePanel`, `PaymentsPanel`, `ManagerPanel`, `Message`), `web/src/App.jsx` (user selector and the panels for each membership), from `agent-patches/AGENT-88-FINAL-phase6-v0-page.patch`; `web/src/panels/panels.test.jsx` and `web/src/demo.test.js` (new; 30 tests with the scaffold's), from `agent-patches/AGENT-90-FINAL-phase6-page-component-tests.patch`. `prompts/120-FINAL-Phase6-v0-Page.md` and this entry, from `agent-patches/AGENT-92-FINAL-ledger-and-prompt-v0-page.patch`. Branch `feat/final-milestone`, based on `2ed58d7`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026. The main agent wrote the page; the `test-writer` subagent wrote the component tests (run in a scratch copy with `node_modules` linked; Vitest wrote its own cache files into the git-ignored `node_modules/.vitest-cache`).

prompts: Please help me get to the final outcome if we can parallelize; continue with Phase 6 (`prompts/120-FINAL-Phase6-v0-Page.md`, section 1).

review: Gustavo Abreu asked to continue with Phase 6 and to parallelize toward the final outcome; he has not reviewed the page or the tests. The main agent first copied the page files straight into `web/` to check the build, which bypassed the patch workflow; it put the tree back (restored `App.jsx`, removed the copied files) and applied the same files as AGENT-88. v0 is deliberately simpler than the backend: no Pending state, no retries (D17, D35), no run lock (D32), no check that a schedule is due only after its creation date (D25); the characterization tests (5a) pin this behaviour before the swap to the API (5b). The test-writer used a run date of 2099-01-05 rather than 2026-12-05 so the test does not pin the D25 gap. The user selector uses the demo list because the API has no route listing users; it is not authentication (S-1 §3).

checks: `npm run coverage`: **30 passed** (3 files); lines 97.11%, statements 89.01%, branches 79.78%, functions 95.18% (gate: lines 80%). `npm run build`: OK. Run with Homebrew Node 25.6.0 (Entry 108).

evidence: CS 690 Final Project Milestone handout 5 (page with its data module), 5a (pin before change), 6a (page coverage gate); `docs/design/S-1.md` FA-1; `docs/design/S-6.md` FA-1, FA-2, D36, D37; `docs/plans/backend-plan.md` "How the page calls the API".

risk: The v0 module keeps a hard-coded copy of the dues, categories and demo ids; it disagrees with the backend in the ways listed in the review, which is expected until 5b. The demo user ids are correct only when the demo loader ran on an empty schema. Branch coverage is 79.78%; only the line gate (80%) is enforced.

### Entry 111 — Characterization Tests for `data.js`, Before It Changes (Deliverable 5a)

artifact: `tests/characterization/data.characterization.test.js` (new; 107 tests, one `describe` per exported function of `web/src/api/data.js`: normal input, empty data, bad input), from `agent-patches/AGENT-89-FINAL-5a-characterization-tests.patch`; `evidence/final/characterization-before.txt` (raw output of `npm run test:characterization` on the v0 module). `prompts/121-FINAL-5a-Characterization.md` and this entry, from `agent-patches/AGENT-93-FINAL-ledger-and-prompt-5a.patch`. Branch `feat/final-milestone`, based on `e61e3f8`. Commit: the commit on that branch that adds this entry. It is committed before any change to `web/src/api/data.js` (handout 5a, SEQ-4).

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026. The `test-writer` subagent wrote the tests by reading and running the current v0 module (characterization: expected values pin existing behaviour); the main agent applied and ran them in place.

prompts: Please help me get to the final outcome if we can parallelize; continue with Phase 6 (`prompts/121-FINAL-5a-Characterization.md`, section 1).

review: Gustavo Abreu has not reviewed the tests. Behaviour that may be a bug or differs from the contract was pinned, not fixed, and marked `// NOTE (5a)`. The 22 distinct notes, for FINAL.md 5a: user ids `' '`, `true`, `' 1 '`, `'1e0'` are accepted (0 or 1); `resetStore`/`setCurrentUser` are synchronous; a corrupt store throws instead of answering; non-canonical ids such as `'01'` are accepted; a `null` body throws instead of 422; description length counts UTF-16 units; schedules have no `created_at`; one id counter for every table; no Pending state, so no 409 "Scheduled payment is pending"; ACH schedules are not counted; no idempotency key (INV-10); no retry (AC-22); dues hard-coded, and communities without dues silently skipped; a run covers every community; `'2026-02-30'` and `'2026-03-00'` accepted as dates; `'2026-13-15'` stores billing month `2026-13` (breaks INV-14); a run without `today` uses the UTC date; a manual payment after a Failed attempt is also attempt 1. Test-writer open point: tests that pin v0 internals (the localStorage key, stored fields, the shared id counter, the sync/async split, corrupt-store behaviour) will not hold after the switch to the API; 5b records each as an intended change or a bug.

checks: In place: `npm run test:characterization`: **107 passed** (`evidence/final/characterization-before.txt`); `npm test`: **137 passed** (4 files). Run with Homebrew Node 25.6.0.

evidence: CS 690 Final Project Milestone handout 5a ("characterization tests for the data module, before you change it; normal input, empty data and bad input; note bugs, do not fix them"); Entry 110.

risk: Because characterization pins what v0 does, these tests encode the v0 gaps above; they are a record for 5b, not a specification. Their expected values come from running the module, the one place in this project where that is the point.

### Entry 112 — Phase 6 Step 4: `data.js` Switched to the API (Deliverable 5b)

artifact: `web/src/api/data.js` (fetch to the API with `X-User-Id`; same names and signatures as v0), `vite.config.js` (default tests run `web/src/**`; the characterization tests run only with `CHARACTERIZATION=1`; the test-only fake API is left out of coverage) and `package.json` (`test:characterization` sets `CHARACTERIZATION=1`), from `agent-patches/AGENT-94-FINAL-5b-data-js-fetch.patch` and `AGENT-96-FINAL-5b-coverage-exclude.patch`; `web/src/panels/panels.test.jsx` (now against a fake API stubbed into `fetch`), `web/src/test/fakeApi.js` (new, test-only), `web/src/api/data.test.js` (new, 24 tests), from `agent-patches/AGENT-95-FINAL-5b-page-tests-fetch.patch`. `evidence/final/characterization-after.txt` and `evidence/final/coverage-frontend.txt` (raw tool output). `prompts/122-FINAL-5b-Data-Module-Swap.md` (with the 46-row difference table) and this entry, from `agent-patches/AGENT-97-FINAL-ledger-and-prompt-5b.patch`. Branch `feat/final-milestone`, based on `7216f99`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026. The main agent wrote `data.js`, started a demo backend (uvicorn on port 8010, `PROCESSOR=fake`, `DEMO_MODE=true`) and ran the characterization tests against it; the `test-writer` subagent wrote the reworked component tests, the fake API and the `data.js` unit tests (run first in a scratch copy).

prompts: Please help me get to the final outcome if we can parallelize; commit step 4 when the component tests are done (`prompts/122-FINAL-5b-Data-Module-Swap.md`, section 1).

review: Gustavo Abreu has not reviewed the swap or the classification. Characterization (5a) rerun against the live API: **61 passed, 46 different** of 107 (the run used a schema with only the demo users, communities, units and Mountain Ridge dues; an earlier run against the full demo data was not kept). The agent's classification, from test names and the design docs, in `prompts/122-...` section 3: 25 intended (data now lives on the server: no reset, per-table ids, data persisting between tests, the server's clock, v0's stored fields gone); 8 intended because a v0 bug is fixed (`'01'` ids are 404; a null body is 422; `2026-02-30`, day `00` and month `13` are "Invalid date"; 1001 emoji are no longer "too long"); 4 intended because a v0 gap is fixed (D25 due-after-creation, D16 counting, D17/D35 retry); 9 marked "Check" for a human (probably data left by earlier tests). No difference was found where the API breaks the contract. The component tests' fake API simplifies the backend (every charge Paid at once, no Pending, decline, retry or run lock); it is listed in its header.

checks: `npm run coverage`: **56 passed** (4 files); lines 100% (118/118), statements 100%, branches 93.5%, functions 100% (gate 80%) (`evidence/final/coverage-frontend.txt`). `npm run build`: OK. `CHARACTERIZATION=1 VITE_API_BASE=http://127.0.0.1:8010 npx vitest run`: 61 passed, 46 failed (`evidence/final/characterization-after.txt`). Node 25.6.0 (Entry 108).

evidence: CS 690 Final Project Milestone handout 5b ("run the characterization tests again ... list each difference as an intended change or a bug"); `docs/backend-design.md` §4; S-1 D7, D9, D12; S-6 D11, D16, D17, D25, D35, D36; Entry 111.

risk: The 9 "Check" rows are unresolved and the classification is the agent's, from test names; the team must confirm it in FINAL.md. The characterization tests are not independent against a live API (no reset between tests), which inflates the number of differences. The page's component tests run against a simplified fake, not the real backend; the end-to-end check (5d) is still to come.

### Entry 113 — Mutation Run on the Backend (Deliverable 6c)

artifact: `pyproject.toml` (`[tool.mutmut]`: mutate `app/payments.py`, `app/access.py`, `app/models.py`; run `tests/test_models.py`, `tests/test_access.py`, `tests/test_manual_payment_errors.py`, `tests/test_s6_payments.py`, `tests/acceptance`; the reasons for every module left out are in the file), from `agent-patches/AGENT-91-FINAL-6c-mutation-config.patch`; `evidence/final/mutation-backend.txt` (raw output: the end of `mutmut run` and the full `mutmut results`, with start and end times). `prompts/123-FINAL-6c-Mutation-Run.md` (score and survivor triage) and this entry, from `agent-patches/AGENT-100-FINAL-ledger-and-prompt-mutation.patch`. Branch `feat/final-milestone`, based on `c92c135`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent; mutmut 3.10.0. A separate test database `communityconnect_test_mut` was created in the Docker PostgreSQL for the run.

prompts: Yes, set up the mutation run (`prompts/123-FINAL-6c-Mutation-Run.md`, section 1).

review: Gustavo Abreu approved the scope (mutated files, fast test selection, separate database). He has not reviewed the triage. Survivor triage (prompt 123 §3, 10 rows covering all 23 survivors): 13 test gaps (two-unit runs for `continue`/`break`; counts of 2 or more; a Pending ACH replay; the stored `processor_id`; payment `created_at` in the mutation selection), 1 probably equivalent (attempt `<` vs `<=`, re-checked under the unit lock), 1 to check (retry condition), 8 equivalent or behaviour-equivalent ("Unchanged" string, the `ValueError` message, SQL keyword case). No test was added in this commit.

checks: 384 mutants: **334 killed, 27 timeout, 23 survived, 0 no tests**. Score killed ÷ tested = **87.0%**; detected (killed + timeout) ÷ tested = **94.0%**. 0.31 mutations/second; 27 minutes. The mutated code was the code at `c92c135`.

evidence: CS 690 Final Project Milestone handout 6c (score killed ÷ tested; up to 10 survivors triaged); `docs/plans/backend-plan.md` Phase 7; Entries 21, 23 (Milestone 2 mutation work).

risk: `app/main.py` and `app/db.py` were not mutated in this milestone (too slow; `db.py` was mutated in Milestone 2), so the score says nothing about the routes. The triage is the agent's reading of each diff; the team should confirm it, and the test gaps are not closed yet. Timeouts were counted as detected; a stricter reading would count them separately.

### Entry 114 — Contract Check and Answers (Deliverable 5c)

artifact: `evidence/final/contract-check.md` (raw output of `scripts/contract_check.sh`, the headless `contract-checker` subagent, at `c92c135`: verdict pass, five minor findings). Fixes for findings 2 and 3: `web/src/panels/SchedulePanel.jsx`, `app/models.py` (`ErrorOut`), `app/main.py` (OpenAPI error responses and the required `month` parameter), from `agent-patches/AGENT-98-FINAL-5c-contract-fixes.patch`; tests `tests/test_openapi_errors.py` (new, 21) and `web/src/panels/schedule-errors.test.jsx` (new, 3), from `AGENT-99-FINAL-5c-contract-fix-tests.patch`; one expected value in `web/src/panels/panels.test.jsx` (two alerts instead of one), from `AGENT-101-FINAL-5c-panel-test-two-alerts.patch`; `docs/openapi.json` re-exported; `evidence/final/coverage-frontend.txt` updated. `prompts/124-FINAL-5c-Contract-Check.md` (every finding and its answer) and this entry, from `agent-patches/AGENT-102-FINAL-ledger-and-prompt-5c.patch`. Branch `feat/final-milestone`, based on `3c7a7ae`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026. The `contract-checker` subagent ran headless (`claude -p`); the main agent wrote fixes 2 and 3; the `test-writer` subagent wrote the new tests (run in scratch copies) and, on the human's approval, changed one expected value.

prompts: Answer the contract check findings when it finishes; commit the contract fixes when the tests pass / when the suite finishes (`prompts/124-FINAL-5c-Contract-Check.md`, section 1).

review: Answers (prompt 124 §2): finding 1 rejected (no §4 route lists categories; INV-4 still enforced by the server); 2 fixed (non-404 schedule errors shown); 3 fixed (`ErrorOut`, §4 error codes per operation, `month` required); 4 rejected for the code, contract clarification left to the team; 5 rejected as a false positive, wording clarification left to the team. Fix 2 broke the committed page test "5b: when the server cannot be reached ..." (one alert expected, two shown); the agent stopped and asked, and **Gustavo Abreu approved updating that one expected value** (two alerts, both "The server could not be reached") because hiding the schedule error was the defect; test-writer changed only that value, with a comment citing finding 2.

checks: `tests/test_openapi_errors.py`: **21 passed** (19 fail against the code before the fix). Page: `npm run coverage` **59 passed**, lines 100% (119/119). Full `python -m pytest`: **876 passed, 0 failed, 1 warning in 867.93 s**. `scripts/export_openapi.py --check`: exit 1 before the re-export (stale), exit 0 after.

evidence: CS 690 Final Project Milestone handout 5c ("answer every finding: fixed with a SHA, or rejected with a reason"); `docs/backend-design.md` §3, §4, §6, §7; S-6 D9, D22; Entries 85, 106, 112.

risk: Findings 4 and 5 need the team to change `docs/backend-design.md` (contract wording); until then the contract and the backend differ on the documentation routes. Finding 1 remains as an accepted limitation. `evidence/final/green.txt` (Entry 107) predates these changes; this entry's full run (876 passed) supersedes it as the latest backend result.

### Entry 115 — Design System and Mobile Layout for the Page

artifact: `web/src/styles/tokens.css`, `base.css`, `components.css` (new), `web/src/panels/Badge.jsx` (new), and class names and structure in `web/src/App.jsx`, `web/src/main.jsx` (imports the styles), `web/index.html` (description, theme colours) and `web/src/panels/{Message,RequestsPanel,SchedulePanel,PaymentsPanel,ManagerPanel}.jsx`, from `agent-patches/AGENT-103-FINAL-design-system-mobile.patch`. `prompts/125-FINAL-Design-System-Mobile.md` and this entry, from `agent-patches/AGENT-105-FINAL-ledger-and-prompt-design-system.patch`. `docs/design-system.md` is prepared as `agent-patches/AGENT-104-FINAL-docs-design-system.patch` for a human to apply (`docs/` is human-owned) and is not in this commit. Branch `feat/final-milestone`, based on `b3f2196`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent; no subagent.

prompts: Let's use a design language and system to make this mobile friendly and available for users; approved, go ahead with the design system (`prompts/125-FINAL-Design-System-Mobile.md`, section 1).

review: Gustavo Abreu chose the approach (own tokens and plain CSS, no new dependency) and the look (calm, civic, trustworthy), and approved the bounded plan. He has not yet seen the page on a phone. Not changed: behaviour, API calls, `data.js`, and every visible text, role and ARIA name the page and characterization tests use.

checks: `npm run coverage`: **59 passed** with no test changed; lines 100% (121/121), branches 93.82%. `npm run build`: OK (CSS 8.34 kB). Contrast: all 24 text colour pairs (light and dark, including every badge and alert) meet WCAG AA, from 6.37:1 to 17.85:1, computed with the WCAG relative-luminance formula. The page was not yet checked visually at phone, tablet and desktop widths (planned; needs the human's go-ahead to use the browser).

evidence: Human request; AGENTS.md (no new dependency without asking); `docs/design/S-1.md` FA-1, `docs/design/S-6.md` FA-1/FA-2; WCAG 2.2 AA (contrast, target size, focus visible).

risk: The layout has not been looked at on a real phone or screen reader yet; automated checks cover only contrast, the tests and the build. No accessibility audit tool (such as axe) was run. Dark mode follows the operating system and was checked only by contrast numbers.

### Entry 116 — Native Form Controls on the Page

artifact: `web/src/panels/RequestsPanel.jsx` (request id `type="number"`), `SchedulePanel.jsx` (day as a 1–28 `<select>`), `PaymentsPanel.jsx` and `ManagerPanel.jsx` (`type="month"` and `type="date"`), from `agent-patches/AGENT-106-FINAL-native-form-controls.patch`; `web/src/panels/panels.test.jsx` updated, from `agent-patches/AGENT-107-FINAL-page-tests-native-controls.patch`; `evidence/final/coverage-frontend.txt` updated. `prompts/126-FINAL-Native-Form-Controls.md` and this entry, from `agent-patches/AGENT-108-FINAL-ledger-and-prompt-native-controls.patch`. Branch `feat/final-milestone`, based on `0f384a5`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026. The main agent changed the controls; the `test-writer` subagent updated the page tests (run first in a scratch copy).

prompts: Let's use some of the common form controls like calendar lookups; let's finish the product (`prompts/126-FINAL-Native-Form-Controls.md`, section 1).

review: Gustavo Abreu asked for common form controls; when asked to choose between options he declined the question and said "let's finish the product", so the agent used its recommended option (native controls, no quick picks) and records that here as the agent's choice. Page tests: 17 changed only how they find fields (by label instead of the `textbox` role), with no expected value or visible text changed. Three cases the native controls make impossible to enter were replaced, not deleted, each with a comment naming where the server rule is still tested: "day 29 refused" became "the Day select offers exactly 1 to 28" (still tested in `tests/test_models.py`, `tests/test_s6_payments.py`, `tests/api/test_contract_errors_api.py`); "invalid run date refused" became "the run date is a date control; left empty, the run is sent without `today`" ("Invalid date" still tested in `tests/test_models.py`, `tests/api/test_contract_errors_api.py`); the two "month 2026-13" tests now submit an empty month and still expect "Invalid month" / "Invalid billing month" (month `2026-13` still tested in the backend tests). Gustavo Abreu has not reviewed the replaced tests.

checks: `npm run coverage`: **59 passed**; lines 100% (123/123), branches 95.06%. `npm run build`: OK. No backend file changed. Not yet looked at in a real browser.

evidence: Human request; HTML input types `date`, `month`, `number`; S-6 D1, D21, D36 step 3, D37 step 5; S-6 §4 (month).

risk: Native date and month pickers look different in each browser, and older desktop Safari shows `type="month"` as a plain text box, where an invalid month still gets the server's message. Three page tests now test the control instead of the server's message; the server rules are covered only by the backend and API tests.

### Entry 117 — FINAL.md, Factual Draft (Deliverable 9)

artifact: `FINAL.md` (new: deliverable map, roles, scope, invariant table, 4b–4f, 5a–5d, 6a–6d, review-catch candidates, and a closing table of what the team still writes or confirms), `prompts/127-FINAL-FINAL-md-Draft.md` and this entry, from `agent-patches/AGENT-109-FINAL-final-md-draft.patch`. Branch `feat/final-milestone`, based on `b7b2a8c`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026. A `general-purpose` subagent drafted FINAL.md twice (at `2ed58d7`, then updated at `0f384a5`), reading the repository, LEDGER.md and `git log` only; the main agent updated it for `b7b2a8c` and committed it.

prompts: Yes, start B to E in parallel; let's continue; yes (`prompts/127-FINAL-FINAL-md-Draft.md`, section 1).

review: Gustavo Abreu asked for FINAL.md to be added; the team has not reviewed it. It is a draft of the factual parts only: 41 places are marked `> TEAM TO WRITE`, **TEAM TO CONFIRM** or **NOT DONE YET** (roles, M2 feedback, the narrative of review changes and plan changes, decisions on the open reviewer findings, which 5a notes are bugs, the 9 "Check" rows of 5b, findings 4 and 5 of 5c, 5d, the meaning of the mutation score, three review catches, the video link). It flags two discrepancies: Entry 111 lists 22 distinct 5a notes while the test file has 26 comments (24 rows; the missing one says v0 checks the description before the category, which the same test also showed for the API); and the 876-passed run of Entry 114 has no raw output file.

checks: Every cited SHA was taken from `git log` by the subagent; `app/main.py` line numbers in the invariant table were re-checked at `0f384a5`. No tests were run for this entry (documentation only).

evidence: CS 690 Final Project Milestone handout 9 (FINAL.md contents and order); LEDGER.md Entries 81–116; `evidence/final/`.

risk: FINAL.md is a turn-in document in the team's name; until the team writes and confirms the marked parts it is incomplete, and agent-written classifications must not be presented as the team's judgement. Facts can go stale if more commits follow; re-check the SHAs before `v1.0`.

### Entry 118 — Final Green Run and Lock Check Before the PR (Deliverable 4f)

artifact: `evidence/final/green-final.txt` (raw output of `python -m pytest -v` on the code of `b7b2a8c`) and `evidence/final/lock-check-final.txt` (raw output of the lock check at `7ea96e9`). `evidence/final/green.txt` (Entry 107, 854 passed at `65ca391`) is kept as the original 4f green run. `prompts/128-FINAL-Green-Run-Final.md` and this entry, from `agent-patches/AGENT-110-FINAL-ledger-and-prompt-green-final.patch`. Branch `feat/final-milestone`, based on `7ea96e9`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent; no subagent.

prompts: Let's continue; yes (`prompts/128-FINAL-Green-Run-Final.md`, section 1).

review: Gustavo Abreu asked for a fresh green run before the PR. A first run (875 passed, 1 setup error: a dropped database connection; 53 min) was not kept; the errored test passed on re-run, and a local PostgreSQL 18 `pgagent` was found logging in to port 5432 unsuccessfully about every 5 seconds and reported to Gustavo as the likely cause. The second run is the evidence.

checks: `python -m pytest -v`: **876 passed, 0 failed, 1 warning in 753.34 s** (`evidence/final/green-final.txt`; the warning is Starlette's `httpx` deprecation). `git diff --stat 929b9ec HEAD -- tests/api tests/acceptance`: no output (`evidence/final/lock-check-final.txt`). Page tests at `b7b2a8c`: 59 passed, lines 100% (Entry 116).

evidence: CS 690 Final Project Milestone handout 4f (green run; run the lock check again before `v1.0`); Entries 107, 114, 116.

risk: The lock check ran against the lock commit, not the tag, because `final-tests-locked` is not in this clone; it should be repeated against the tag once pushed. Intermittent dropped database connections may recur until `pgagent` is stopped.

### Entry 119 — Lock Check Against the Pushed `final-tests-locked` Tag (Deliverables 4b, 4f)

artifact: `evidence/final/lock-check-tag.txt` (raw output: the remote tag and the lock check against it). `prompts/129-FINAL-Lock-Check-Against-Tag.md` and this entry, from `agent-patches/AGENT-111-FINAL-ledger-and-prompt-lock-check-tag.patch`. Branch `feat/final-milestone`, based on `99b7783`. Commit: the commit on that branch that adds this entry (it updates PR #15).

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent; no subagent. Gustavo Abreu pushed the branch and the tag (the agent does not push).

prompts: I pushed the tag again, check it; yes, add the ledger entry (`prompts/129-FINAL-Lock-Check-Against-Tag.md`, section 1).

review: Gustavo Abreu pushed `feat/final-milestone` and opened PR #15 (https://github.com/KKS071/communityconnect/pull/15) after he was given write access to KKS071/communityconnect (the first push was refused with 403), and then pushed `final-tests-locked`. This completes handout 4b's "tag and push that commit" step. Entries 107 and 118 ran the lock check against `929b9ec` because the tag did not exist yet; this entry runs it against the tag.

checks: `git ls-remote --tags origin final-tests-locked`: `929b9ecc1c1f851fe153cdf0e08a34c678805f4c refs/tags/final-tests-locked` (confirmed also through the GitHub API). `git diff --stat final-tests-locked origin/feat/final-milestone -- tests/api tests/acceptance`: no output (`evidence/final/lock-check-tag.txt`). PR #15 at `99b7783`: 38 commits, mergeable (`CLEAN`); no CI checks are configured on the repository.

evidence: CS 690 Final Project Milestone handout 4b (tag `final-tests-locked` and push it), 4f (lock check; run it again before `v1.0`); Entries 94, 107, 118.

risk: The tag was pushed after the build commits it guards were already on the branch, so it is the commit history, not the time of the push, that shows the lock came first (`929b9ec` precedes `b4dae5c`, task 2). The lock check must be run once more before `v1.0`.

### Entry 120 — Production Review Quick Fixes: Request Date (AC-1) and Community Names (S-3, E-3)

artifact: `web/src/panels/RequestsPanel.jsx` (each request row ends with its date as `<time dateTime={created_at}>`), `web/src/App.jsx` (a visible title on each membership section: community, role, and unit for residents), `web/src/styles/components.css` (`.membership__title`, `.membership__role`), from `agent-patches/AGENT-112-PROD-quick-fixes-date-and-community.patch`; the AC-1 test in `web/src/panels/panels.test.jsx`, from `agent-patches/AGENT-113-PROD-ac1-date-test.patch`. `prompts/130-PROD-Review-Quick-Fixes.md` and this entry, from `agent-patches/AGENT-114-PROD-ledger-and-prompt-quick-fixes.patch`. Branch `feat/production-v1`, from `main` at `263f8d4`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026. The main agent made the fixes; the `test-writer` subagent updated the AC-1 page test (run first in a scratch copy).

prompts: Let's implement these changes following our review (https://claude.ai/artifact/91vBa9x8LSrKGxZ4HbqD5A); the human's choices "Quick fixes, then P0 design" and "New branch feat/production-v1" (`prompts/130-PROD-Review-Quick-Fixes.md`, section 1).

review: The fixes come from Gustavo Abreu's production-readiness review (Claude Doc, 2026-12-08), which found that request rows lack the date AC-1 requires and that M1's two manager areas look identical (E-3). He approved the quick fixes. Changing the AC-1 page test's expected value follows AC-1's own wording (status Open and today's date); no other test changed. The rest of the review (P0 stories S-2, S-3, S-9, S-12, S-16, S-6 finish; NFR-1, 2, 4, 5) needs the team's design-doc and contract changes before tests or code (AGENTS.md), and comes next as patches.

checks: `npm run coverage`: **59 passed**; lines 100% (124/124). `npm run build`: OK. No backend file changed, so the backend suite was not run.

evidence: Production-readiness review (Claude Doc, "Built today vs the original plan": S-1 and S-3 rows); `docs/requirements/backlog.md` AC-1; evidence log E-3.

risk: The date shown is the UTC date of `created_at`, so a request made late in the evening in the US shows the next day's date; a local-time display would need a design decision. The community titles are visual only: the API still has no community switch (S-3 is not built).

### Entry 121 — Production v1: P0 Design Proposals (for team approval)

artifact: `docs/proposals/production-v1/` (new, 20 files: `README.md` (index and decision list); story designs `S-2.md`, `S-3.md`, `S-9.md`, `S-12.md`, `S-16.md`, `S-6-finish-NFR-3-stripe.md`; `NFR-1-sign-in.md`, `NFR-2-authorization.md`, `NFR-4-scheduled-runs.md`, `NFR-5-audit-log.md`; draft ADRs `adr-0007-scheduled-payment-runs.md`, `adr-0008-magic-link-sign-in.md`, `adr-0009-stripe-test-mode-processor.md`; four `backend-design-amendment-*.md` and two `backlog-amendment-*.md`). `prompts/131-PROD-P0-Design-Proposals.md` and this entry. All from `agent-patches/AGENT-115-PROD-p0-design-proposals.patch`. Branch `feat/production-v1`, based on `6967577`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026. Four `general-purpose` subagents drafted the proposals in parallel; the main agent consolidated them (one invariant numbering, an index and a single decision list).

prompts: Let's implement these changes following our review (https://claude.ai/artifact/91vBa9x8LSrKGxZ4HbqD5A); the human's choices on start order, branch, sign-in (email magic link) and payments (Stripe, test mode only) (`prompts/131-PROD-P0-Design-Proposals.md`, section 1).

review: Not reviewed by any team member. Status PROPOSED: no contract, design doc, backlog or ADR changes until the team accepts each proposal and moves the accepted text into place (AGENTS.md "API contract rule"). Decisions made by Gustavo Abreu on 2026-12-08 are marked as his; every other decision is marked Proposed with the owner the review names. Blocking team decisions listed in the README: the default sign-in mode for the locked tests; the owner/tenant model; AC-38 versus DD-9 (card fee on debit) and DD-9's legal check; ACH charging (S-6 D34/OQ2); the email provider. Conflicts between drafts are listed, not resolved: status history in two places; two `notifications` table designs; unique `users.email` versus shared tenant/owner addresses; owner of the S-12 hook; the audit export showing board members payment amounts against S-6 OQ4.

checks: INV numbers checked for duplicates across all four backend-design amendments after renumbering (none); AC numbers checked (each defined by one story). Documentation only: no tests run, no application code changed.

evidence: Production-readiness review (Claude Doc, Gustavo Abreu, 2026-12-08); `docs/requirements/backlog.md`; `docs/requirements/evidence-log.md`; `docs/design/S-1.md`, `docs/design/S-6.md`; `docs/backend-design.md`; ADR 0006.

risk: The proposals are long and agent-written; accepting them without a careful read would put unreviewed decisions into the contract. New dependencies (`stripe`, `pyotp`, `cryptography`, `@stripe/*`, an email SDK) are listed but not approved. Several proposals change mutation-tested payment code (NFR-4, NFR-5), so the mutation run must be repeated. Nothing here moves real money; Stripe stays in test mode.

### Entry 122 — S-2 Design Accepted: Design Doc, Contract Rows and Criteria

artifact: `docs/design/S-2.md` (new, ACCEPTED), `docs/backend-design.md` (S-2 rows: §1 `requests.related_request_id` and the `request_status_changes` table; §2 INV-18 to INV-23; §4 five routes and the `ManagerRequestOut`, `StatusChangeOut` and `StatusIn` models; §5 S-2 check-order notes; REOPEN_WINDOW_DAYS among the named settings), `docs/requirements/backlog.md` (AC-39 to AC-43) and `docs/requirements/traceability.md` (five rows). `prompts/132-PROD-S2-Design-Accepted.md` and this entry. All from `agent-patches/AGENT-116-PROD-s2-design-accepted.patch`. Branch `feat/production-v1`, based on `36f6dca`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent; no subagent. The text comes from the proposal of Entry 121.

prompts: Let's continue; the human's answers accepting S-2 as proposed, S-2's own history table, and no backward moves by a manager (`prompts/132-PROD-S2-Design-Accepted.md`, section 1).

review: Gustavo Abreu, project lead, accepted the S-2 design as proposed on 2026-12-08, for the team. He answered S-2 OQ1 (a manager never moves a request back) and OQ5 (S-2 keeps its own history now; NFR-5 may also log later). Still open for others: D9 REOPEN_WINDOW_DAYS = 7 to be confirmed by Kundan Singh (review DD-5); S-2 OQ2 (per-community window) and OQ3 (ordering and paging of Resolved requests). Kundan Singh and Sandeep Garg have not reviewed. S-3's parts were left out until S-3 is accepted.

checks: Documentation only; no tests run, no code changed. `git apply --check` on AGENT-116: passed. The existing contract rows, messages and models are unchanged (S-2 D12).

evidence: Production-readiness review (Claude Doc, 2026-12-08); `docs/proposals/production-v1/S-2.md` and `backend-design-amendment-S2-S3.md` (Entry 121); backlog S-2; evidence E-1, E-2, E-12; Q-6.

risk: The contract now names five routes that do not exist yet; the next commits are the S-2 tests (written first, from the criteria) and then the code. `tests/test_export_openapi.py` pins the exact route list and must be updated as a contract change when the routes are built. REOPEN_WINDOW_DAYS may change if Kundan Singh does not confirm 7.

### Entry 123 — Personas and User Journeys (production v1)

artifact: `docs/proposals/production-v1/user-journeys.md` (new: six fictional composite personas mapped to demo users and evidence, eight moment-by-moment journeys mapped to stories, ACs and build status, a build order derived from them, and open questions), `prompts/133-PROD-Personas-User-Journeys.md` and this entry, from `agent-patches/AGENT-117-PROD-personas-user-journeys.patch`. Branch `feat/production-v1`, based on `0284227`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent; no subagent.

prompts: Let's humanize the User Journeys that we want to use with a persona (`prompts/133-PROD-Personas-User-Journeys.md`, section 1).

review: Gustavo Abreu asked for the journeys; no team member has reviewed them. Status PROPOSED. The personas are fictional composites, stated as such: names, ages and details are invented; every pain point cites the team's evidence (E-1 to E-21, INT-01 to INT-04); only the two quotations recorded in the interview table are presented as real, and other lines are labelled fictional. The resident and tenant personas rest on what managers said about them, not on resident or tenant interviews (none were held).

checks: Documentation only; no tests run, no code changed. Every evidence ID cited exists in `docs/requirements/evidence-log.md`; every story status matches the repository (S-1, S-6 built; S-2 accepted; others proposed or planned).

evidence: `docs/interviews/interviews.md` (participation table, quotations INT-02:P12, INT-03:P11); `docs/requirements/evidence-log.md`; production-readiness review (Claude Doc, 2026-12-08); `docs/proposals/production-v1/README.md`.

risk: Personas can be mistaken for research; the doc says they are composites and that resident and tenant interviews must test them (A-1, A-3, no tenant interviewed). Story statuses will go out of date as stories are built.

### Entry 124 — Fix: S-2 Design Doc Status Line, and D11 for an Unchanged Status

artifact: `docs/design/S-2.md` (status line now says ACCEPTED, as Entry 122 intended; D11 inserts a history row only when the status changes), `prompts/134-PROD-S2-Design-Status-Fix.md` and this entry, from `agent-patches/AGENT-119-PROD-s2-design-status-fix.patch`. Branch `feat/production-v1`, based on `03a6ea3`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent. The `test-writer` subagent found both problems while writing the S-2 tests.

prompts: Yes, please start the next stage and continue until you are complete with all stages (`prompts/134-PROD-S2-Design-Status-Fix.md`, section 1).

review: Correction of the agent's own mistake in Entry 122: its status-line replacement used a regex anchored at the start of the file and silently matched nothing, so `docs/design/S-2.md` kept saying "DRAFT" although Gustavo Abreu had accepted it. The D11 wording is a clarification forced by the table's `from_status <> to_status` CHECK, not a new decision.

checks: Documentation only. `git apply --check` on AGENT-119: passed. `grep -c DRAFT docs/design/S-2.md` is 0 after the fix.

evidence: Entry 122; `docs/backend-design.md` §1 (`request_status_changes` CHECK); the test-writer's report for AGENT-118.

risk: None beyond the correction; the agent now asserts that each text replacement changed what it meant to.

### Entry 125 — S-2 Tests, Written Before the Code

artifact: `tests/test_s2_status.py` (new; 71 test functions, 152 cases) and `tests/test_export_openapi.py` (route list and model names gain the five S-2 routes and `StatusIn`, `ManagerRequestOut`, `StatusChangeOut`), from `agent-patches/AGENT-118-PROD-s2-tests.patch`. `prompts/135-PROD-S2-Tests-First.md` and this entry, from `agent-patches/AGENT-120-PROD-ledger-and-prompt-s2-tests.patch`. Branch `feat/production-v1`, based on `832312a`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026. The `test-writer` subagent wrote the tests from the accepted design, contract and criteria only (never from code; the routes did not exist); the main agent applied and ran them.

prompts: Yes, please start the next stage and continue until you are complete with all stages (`prompts/135-PROD-S2-Tests-First.md`, section 1).

review: Gustavo Abreu asked the agent to carry S-2 through every stage; he has not reviewed the tests. They cover AC-7 to AC-10 and AC-39 to AC-43 (the nine planned names in S-2 §9), INV-18 to INV-23, R1 to R5, the §7 edge cases and a two-connection concurrency test for D4. The test-writer's open points are recorded in prompt 135; point 4 was settled in Entry 124.

checks: Before any S-2 code: `python -m pytest tests/test_s2_status.py tests/test_export_openapi.py`: **138 failed, 26 passed** (the passes are 404s on routes that do not exist yet, unchanged export expectations and seed checks). Not part of a full run yet.

evidence: `docs/design/S-2.md`; `docs/backend-design.md` §2 INV-18 to INV-23, §4, §5; backlog AC-7 to AC-10, AC-39 to AC-43.

risk: Expected values that the design implies but does not state (prompt 135, points 3, 5, 6) are now pinned by tests; a different reading by the team would mean changing them by hand. The concurrency test relies on threads and a held row lock and may be timing-sensitive.

### Entry 126 — S-2 Backend Code

artifact: `app/events.py` (new), `app/settings.py`, `app/models.py`, `app/db.py`, `app/access.py`, `app/seed.py`, `app/main.py`, from `agent-patches/AGENT-121-PROD-s2-code.patch`. `prompts/136-PROD-S2-Backend-Code.md` and this entry, from `agent-patches/AGENT-124-PROD-ledger-and-prompt-s2-code.patch`. Branch `feat/production-v1`, based on `1faf4c8`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent.

prompts: Yes, please start the next stage and continue until you are complete with all stages (`prompts/136-PROD-S2-Backend-Code.md`, section 1).

review: Gustavo Abreu asked the agent to carry S-2 through every stage; he has not reviewed the code. No test was changed: the S-2 tests and the export test are exactly those of Entry 125. The S-12 hook `events.request_status_changed` is a no-op until S-12 is built.

checks: `python -m pytest tests/test_s2_status.py tests/test_export_openapi.py`: 181 passed. Full suite `python -m pytest -q`: **1028 passed, 0 failed** (1 warning, 16 min 43 s). `git diff --stat final-tests-locked HEAD -- tests/api tests/acceptance`: empty.

evidence: `docs/design/S-2.md`; `docs/backend-design.md` §1, §2 INV-18 to INV-23, §4, §5, §6; backlog AC-7 to AC-10, AC-39 to AC-43; run output `agent-patches/.work/runs/s2-full.txt` (git-ignored).

risk: No mutation run on the new code yet. `request_status_changes` is append-only by code only; the database trigger proposed for NFR-5 is not built. `REOPEN_WINDOW_DAYS = 7` is still Proposed (DD-5, Kundan Singh).

### Entry 127 — S-2 Page: Manager Request List, Reopen and Status History

artifact: `web/src/api/data.js`, `web/src/panels/ManagerRequestsPanel.jsx` (new), `web/src/App.jsx`, `web/src/panels/RequestsPanel.jsx`, from `agent-patches/AGENT-122-PROD-s2-page.patch`; `web/src/test/fakeApi.js`, `web/src/panels/s2.test.jsx` (new), `web/src/api/data.test.js`, from `agent-patches/AGENT-123-PROD-s2-page-tests.patch`. `prompts/137-PROD-S2-Page.md` and this entry, from `agent-patches/AGENT-125-PROD-ledger-and-prompt-s2-page.patch`. Branch `feat/production-v1`, based on `965d1a0`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026. The main agent wrote the page code; the `test-writer` subagent wrote the page tests and the fake API's S-2 routes from the criteria and the contract.

prompts: Yes, please start the next stage and continue until you are complete with all stages (`prompts/137-PROD-S2-Page.md`, section 1).

review: Gustavo Abreu asked the agent to carry S-2 through every stage; he has not reviewed the page. All network calls stay in `web/src/api/data.js`. No existing test's expected value changed; `tests/characterization` is untouched.

checks: In `web/`: `npm test -- --coverage`: **81 passed** (6 files), 99.33% of lines, 93.51% of branches. `npm run build`: passed. Backend unchanged since Entry 126 (1028 passed).

evidence: `docs/design/S-2.md`; `docs/backend-design.md` §4 (S-2 rows, page calls); backlog AC-7 to AC-10, AC-39 to AC-43; run output `agent-patches/.work/runs/s2-page-cov.txt` (git-ignored).

risk: The page has no follow-up button yet; AC-42 is covered on the page only through `data.followUpRequest`. Not checked by hand in a browser or by the `contract-checker` yet.

### Entry 128 — Second-Round Decisions on the Production v1 Proposals

artifact: `docs/proposals/production-v1/README.md` (new section with the five decisions and the "Passwords" decision), `docs/proposals/production-v1/S-6-finish-NFR-3-stripe.md` (the AC-38 conflict note becomes "Conflict resolved"), `prompts/138-PROD-Second-Round-Decisions.md` and this entry, from `agent-patches/AGENT-126-PROD-second-round-decisions.patch`. Branch `feat/production-v1`, based on `dea60d7`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent.

prompts: Gustavo Abreu's two answers, quoted in `prompts/138-PROD-Second-Round-Decisions.md`, section 1.

review: The decisions are Gustavo Abreu's; for S-9 he states the team discussed it offline. The agent only recorded them. The proposals stay PROPOSED until each is moved into `docs/design/`, `docs/backend-design.md` and the backlog.

checks: Documentation only; no tests run, no code changed. `git apply --check` on AGENT-126: passed.

evidence: The two answers above; `docs/proposals/production-v1/README.md` "Decisions the team must make before any P0 code".

risk: DD-9's legal check and the production email provider remain open. AC-38 still needs rewording by a human before S-18 is accepted.

### Entry 129 — Allure Test Reports for the Backend and the Page

artifact: `requirements.txt`, `package.json`, `package-lock.json`, `tests/allure_labels.py` (new), `vite.config.js`, `allurerc.mjs` (new), `Makefile`, `.gitignore` (the Allure lines only), `prompts/139-PROD-Allure-Reports.md` and this entry, from `agent-patches/AGENT-127-PROD-allure-reports.patch`. Branch `feat/production-v1`, based on `21418c4`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent.

prompts: Gustavo Abreu's request for Allure reports, quoted in `prompts/139-PROD-Allure-Reports.md`, section 1; his choice "Allure 3, Node only" approved the three new dependencies.

review: Gustavo Abreu chose the tool and approved the dependencies; he has not reviewed the files. No test and no expected value changed; the label plugin is not loaded by a normal `python -m pytest` run, and Vitest adds the reporter only with `ALLURE=1`.

checks: `ALLURE=1 npx vitest run`: 81 passed, 81 Allure results; `npx allure generate allure-results`: report built. `python -m pytest -p tests.allure_labels --alluredir=allure-results tests/test_models.py`: 215 passed; a result carries feature "Typed models" and tag INV-4. The full `make report` was not run (the backend suite takes about 17 minutes).

evidence: The commands above, run by the agent on 2026-12-08.

risk: `npm audit` reports 6 moderate advisories in `glob` and `minimatch`, pulled in by the dev-only Allure CLI; they never reach the built page. Allure labels come from test names, so a test without an AC or INV ID in its name has only a feature label.

### Entry 130 — Production v1 Handover Plan

artifact: `docs/plans/production-v1-handover.md` (new), `prompts/140-PROD-Handover-Plan.md` and this entry, from `agent-patches/AGENT-128-PROD-handover-plan.patch`. Branch `feat/production-v1`, based on `ac4c782`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent.

prompts: Gustavo Abreu's request for a handover plan and the two requests it carries forward, quoted in `prompts/140-PROD-Handover-Plan.md`, section 1.

review: Gustavo Abreu asked for the plan; he has not reviewed it. It records only decisions he made in this session (listed in its §5); the task designs in its §6 are the agent's proposals, to be shown as a plan before each task starts.

checks: Documentation only; no tests run. Every commit, file path, ledger number and status string it cites was checked against the repository when written (`Paid` in `app/payments.py`; the latest story in the review is S-18).

evidence: `git log` of `feat/production-v1`; `docs/proposals/production-v1/README.md`; `app/db.py` (`init_db`); `tests/conftest.py` (per-test schema).

risk: The plan goes out of date as tasks finish; whoever finishes a task should update its numbering table (§2). The Liquibase design must keep the locked `tests/conftest.py` working; the plan says how, but it is untested.

### Entry 131 — T1 Liquibase Schema Ownership: Design First

artifact: `docs/adr/0010-liquibase-owns-the-schema.md` (new), `docs/design/S-1.md` D16,
`docs/backend-design.md` §1 and §6, `prompts/141-PROD-Liquibase-Design.md` and this entry,
from `agent-patches/AGENT-129-PROD-liquibase-design.patch`. Branch `feat/production-v1`,
based on `00ed4f7`. Commit: the commit on that branch that adds this entry.

tool: OpenAI Codex, 2026-12-08, main agent; read-only design reviewer subagent.

prompts: Gustavo Abreu's explicit approval to prepare, check, apply and commit the T1
documentation plan, quoted verbatim in `prompts/141-PROD-Liquibase-Design.md`.

review: Gustavo Abreu approved the scope and execution; he has not reviewed the resulting
text. The agent reviewed the design against the handover, existing D16/D18, startup DDL,
settings and locked per-test fixture. No human review of the patch is claimed.

checks: Documentation only; `git apply --check` and diff whitespace/scope checks passed.
No tests run: the approved step changes documentation only; migration tests, the full backend
suite and real fresh-database migration remain required in the implementation step.

evidence: `docs/plans/production-v1-handover.md` T1/T2; S-1 D16/D18; ADR 0001;
`app/db.py::init_db()`, `app/settings.py`, `tests/conftest.py` (read only).

risk: Target design precedes implementation. The compatibility SQL runner is not Liquibase;
future changesets must account for repeat initialization and its supported subset. The
Liquibase image tag remains unselected and requires approval before adding the dependency.
Local `.claude/settings.json` and `.gitignore` edits are excluded. No runtime behavior changes.

### Entry 132 — T1 Migration Tests Before Implementation

artifact: `tests/test_migrations.py`, from `agent-patches/AGENT-130-PROD-liquibase-tests.patch`;
`prompts/142-PROD-Liquibase-Tests-First.md` and this entry from AGENT-131. Branch
`feat/production-v1`, based on `1c4f2db`. Commit: the commit adding this entry.

tool: OpenAI Codex, 2026-12-08; `migration_test_writer` test-writer subagent authored the tests
from ADR 0010, S-1 D16/D18 and backend design §1/§6 only, without reading application code.
Main agent transcribed its draft, generated/applied the patch and ran the tests.

prompts: User approval "approved", following the two-commit T1 plan and image recommendation;
quoted in `prompts/142-PROD-Liquibase-Tests-First.md`.

review: Gustavo Abreu approved execution; he has not reviewed the tests. Main agent reviewed
scope and design sources. No existing test or expected value changed.

checks: Before implementation, `.venv/bin/python -m pytest tests/test_migrations.py -q`:
11 failed, 3 passed, 1 warning (1.20 s). Failures identify the missing changelog and reader seam;
existing schema shape, repeated initialization and isolation pass. Patch application and
whitespace checks passed. Full-suite validation belongs to the implementation commit.

evidence: `agent-patches/.work/runs/t1-tests-before.txt` (raw, git-ignored); accepted ADR 0010,
S-1 D16/D18 and backend design §1/§6.

risk: The suite intentionally fails until implementation. Parser fixtures use the agreed
private `_CHANGELOG_MASTER` Path seam. Only the documented subset is supported; actual
Liquibase behavior requires a separate Docker migration check.

### Entry 133 — T1 Liquibase Migrations and Compatibility Initialization

artifact: `db/changelog/db.changelog-master.yaml`, `db/changelog/sql/001-baseline.sql`,
`app/db.py`, `docker-compose.yml`, `Makefile`, `db/liquibase.Dockerfile` from
`agent-patches/AGENT-132-PROD-liquibase-implementation.patch` and the search-path correction
`AGENT-133-PROD-liquibase-search-path.patch`; `prompts/143-PROD-Liquibase-Implementation.md`
and this entry from `AGENT-134-PROD-liquibase-implementation-provenance.patch`. Branch
`feat/production-v1`, based on tests-first commit `dd1f96d`. Commit: this entry's commit.

tool: OpenAI Codex, 2026-12-08, main agent; read-only `migration_impl_review` code-reviewer
subagent reviewed the implementation and final search-path fix, with no blocking findings.

prompts: Gustavo Abreu's approval of the two-commit plan and Liquibase 5.0.4, plus his separate
approval of pgJDBC 42.7.15 and `db/liquibase.Dockerfile`, quoted in prompt 143.

review: Gustavo Abreu approved scope, execution and dependencies; he has not reviewed the
resulting code. The main agent reviewed the diff and retained the locked tests unchanged.
The baseline preserves actual existing DDL exactly; it does not add the related_request_id
self-reference CHECK that the existing contract mentions but existing DDL lacks.

checks: Migration tests: 14 passed, 1 warning (0.90 s). Full backend suite:
1042 passed, 1 warning in 1618.56s (0:26:58). `git diff --check`, Compose configuration and patch checks passed.
Docker build verified the downloaded driver's SHA-256. Real `make migrate` passed on a
fresh isolated PostgreSQL database with pre-provisioned non-public schema `t1_verify`;
repeat migration ran 0 changesets, and `make migrate-status` reported up to date. Catalog
comparison of original, compatibility and Liquibase schemas matched columns, types,
nullability, identities, constraints and indexes. Public schema stayed empty and the
Liquibase lock was released. Liquibase adopted an already initialized schema containing a
community without data loss; subsequent compatibility initialization preserved that row
and migration metadata. Initial real execution exposed an incorrect changelog lookup path;
explicit LIQUIBASE_SEARCH_PATH and master basename fixed it before successful checks.

evidence: Raw output under `agent-patches/.work/runs/` (git-ignored):
`t1-tests-before.txt`, `t1-tests-after.txt`, `t1-full-backend.txt`, `t1-image-build.txt`,
`t1-migrate-fresh.txt`, `t1-migrate-repeat.txt`, `t1-migrate-status.txt`,
`t1-migrate-existing.txt`, `t1-schema-parity.txt`, `t1-existing-data.txt`,
`t1-driver-verification.txt`. Isolation used a separate Compose project
`communityconnect-t1-check` with its own volume and loopback port 55432.

risk: The compatibility reader supports only the documented narrow include/changeset format
and fails on other constructs; it is not Liquibase tracking. Future changesets must remain
compatible with repeated initialization. Rollback SQL is supplied but was not executed;
it would destroy baseline data and needs separate operational authorization. Non-public
schemas must be provisioned before real migration. Runtime SQL and settings semantics stay
unchanged. T2 views remain reserved, with no applied placeholder. Local `.claude/settings.json`
and `.gitignore` changes are excluded; nothing pushed. ADR 0010's pending-image wording is
historical to its documentation commit; the later image/driver approvals are recorded here.

### Entry 134 — T2 Sample-Data View Contract and Local Inspection Guide

artifact: `docs/sample-data.md` (new), `docs/backend-design.md` §1,
`prompts/144-PROD-Sample-Data-View-Contract.md` and this entry, through
`agent-patches/AGENT-135-PROD-sample-data-contract.patch`. Branch `feat/production-v1`,
based on `bc568ad`. Commit: the commit adding this entry.

tool: OpenAI Codex, 2026-12-08, main agent; read-only `t2_readonly_review` reviewer.

prompts: Gustavo Abreu's approval of all three T2 commits and adminer:6.3.1-standalone,
quoted verbatim in prompt 144.

review: Gustavo Abreu approved scope and execution; he has not reviewed the resulting text.
Main agent checked the guide against the loader, seed helpers, baseline and Make/Compose
behavior. The read-only reviewer checks source accuracy and local setup details.

checks: Documentation-only step. Patch application, whitespace and scope checks passed.
No tests run; tests-first results and implementation validation belong to the next commits.
Demo source confirms eight users, nine memberships, three communities, five units, two
requests, three schedules and no initial payments or ADMIN account.

evidence: `scripts/load_demo_data.py`, `app/seed.py`, ADR 0010, backend design §1,
production v1 handover T2 and the baseline changelog.

risk: The documented T2 views and Adminer service precede implementation. Views expose all
rows in the chosen schema for development inspection, not API authorization boundaries.
The postgres login remains administrative. Payment fixtures in tests will be distinct from
the untouched demo loader. No application code, dependency or existing test changed here.

### Entry 135 — T2 Inspection View Tests Before SQL

artifact: `tests/test_sample_data_views.py` (new, 20 cases) and the BASE TABLE metadata-query
filter in `tests/test_migrations.py`, from `agent-patches/AGENT-136-PROD-sample-data-tests.patch`;
`prompts/145-PROD-Sample-Data-Tests-First.md` and this entry from AGENT-137. Branch
`feat/production-v1`, based on documentation commit `7af5dba`. Commit: this entry's commit.

tool: OpenAI Codex, 2026-12-08; `t2_test_writer` test-writer authored the tests from the
committed view contract only, without application source inspection. Child scratch writes
were sandbox-blocked; it delivered text and the main agent transcribed/generated the patch.

prompts: Gustavo Abreu's approval of all three T2 commits, quoted in prompt 145.

review: Gustavo Abreu approved scope and execution; he has not reviewed the tests. Main agent
reviewed assertions against the view contract. The existing EXPECTED_COLUMNS mapping and
assertions remain unchanged; only its metadata query now excludes view columns. No locked
test, fixture, expected value or application file changed.

checks: Before SQL implementation, `.venv/bin/python -m pytest tests/test_sample_data_views.py
tests/test_migrations.py -q`: 20 failed, 14 passed, 1 warning (4.06 s). All new failures are
missing view objects/metadata. Existing migration tests pass. Patch/whitespace checks passed.

evidence: `agent-patches/.work/runs/t2-tests-before.txt` (raw, git-ignored);
`docs/sample-data.md`, backend design §1 and baseline table contract, ADR 0010.

risk: This commit intentionally fails until T2 SQL is implemented. Dedicated payment fixtures
cover Paid/Failed/Pending amounts and retries; the real demo loader remains unchanged and
starts with zero payments. DML rejection asserts the non-updatable SQLSTATE class, rather
than accepting arbitrary SQL errors.

### Entry 136 — T2 Read-Only Sample-Data Views and Local Adminer

artifact: `db/changelog/sql/002-sample-data-views.sql`, its include in
`db/changelog/db.changelog-master.yaml`, and `docker-compose.yml` Adminer service,
from `agent-patches/AGENT-138-PROD-sample-data-views-adminer.patch`;
`prompts/146-PROD-Sample-Data-Views-Adminer.md` and this entry from AGENT-139.
Branch `feat/production-v1`, based on tests-first commit `6cd48c8`.
Commit: the commit adding this entry.

tool: OpenAI Codex, 2026-12-08, main agent; `t2_impl_review` read-only code-reviewer checked
SQL row meanings, nulls, history ordering, secret exclusion, non-updatability, repeated init
and Adminer service scope. No blocking findings.

prompts: Gustavo Abreu approved all three T2 commits and adminer:6.3.1-standalone,
quoted verbatim in prompt 146. No further dependency or application-code changes.

review: Gustavo Abreu approved scope and execution; he has not reviewed the resulting code.
Main agent reviewed the final diff. Baseline, application code, locked tests and tests-first
assertions remain unchanged. User's local .claude/settings.json and .gitignore edits excluded.

checks: Before implementation, 20 new failures and 14 existing migration passes (Entry 135).
After SQL, focused view/migration suite: 34 passed, 1 warning (3.50 s). Full backend suite:
1062 passed, 1 warning in 1947.83s (0:32:27). Patch application, diff whitespace and Compose configuration checks passed.
Real Liquibase baseline-to-T2 migration ran only SQL 002 and retained the existing demo data;
fresh migration applied both changesets. Fresh/upgrade view definitions matched, metadata
reported all three non-updatable/non-insertable, migration locks released and public schema
remained empty. Repeat migration ran zero changesets and status reported up to date.
All four documented query blocks executed unchanged against the isolated demo database:
9 people/role rows, 2 request rows and initially 0 payment rows; all original base-table counts
preserved. Adminer 6.3.1 returned HTTP 200, defaulted to server db, accepted PostgreSQL login,
selected schema demo, and displayed all three views including seeded people/request rows.
Compose default service list is only db; Adminer is opt-in tools and loopback-bound to 8081.

evidence: Raw git-ignored output under `agent-patches/.work/runs/`: `t2-tests-before.txt`,
`t2-tests-after.txt`, `t2-full-backend.txt`, `t2-adminer-pull.txt`,
`t2-baseline-before-upgrade.txt`, `t2-demo-before-upgrade.txt`, `t2-migrate-upgrade.txt`,
`t2-migrate-fresh.txt`, `t2-migrate-repeat.txt`, `t2-migrate-status.txt`,
`t2-real-view-checks.txt`, `t2-adminer-smoke.txt` and `t2-compose-config.json`.
Isolation used project communityconnect-t2-check, separate volume and host database port 55433;
production and the user's existing database/sample rows were not used for migration checks.

risk: Adminer is an administrative local tool; its postgres login can modify base tables,
even though supplied joined views reject writes. Never deploy it to production. Views inspect
all rows in the selected schema and are not API authorization boundaries. Payments start empty
in the untouched demo loader; dedicated fixtures cover Paid/Failed/Pending attempts and totals.
Rollback directives supplied but not executed. No real payment processing, new runtime setting,
API endpoint or base-table change. No push. See docs/sample-data.md for setup and queries.

### Entry 137 — T3 S-19 design and optional demo workflow

artifact: `docs/design/S-19.md`, `docs/sample-data.md`, `prompts/147-PROD-S19-Design.md` and this entry, through `agent-patches/AGENT-140-PROD-S19-Design.patch`.
Branch `feat/production-v1`, based on `fcbd258`. Commit: the commit adding this entry.

tool: OpenAI Codex, 2026-12-08; main agent; t3_design_review independently reviewed access/snapshot, metrics and demo semantics.

prompts: Gustavo Abreu's approval of all seven T3 steps, quoted verbatim in `prompts/147-PROD-S19-Design.md`.

review: Gustavo Abreu approved scope and execution; he has not reviewed the resulting files.
Main agent reviewed the diff and design references. No human review is invented.

checks: Documentation only; patch application, whitespace and scope checks passed. No tests run before contract/tests stages.

evidence: Approved T3 plan; production v1 handover T3; S-1 R2; S-6 OQ4; current demo loader/page conventions.

risk: Design precedes implementation. No base-table, loader, dependency or application change. Buckets are display groups, not SLAs. Optional admin refuses unsupported layouts.

### Entry 138 — T3 S-19 API contract and invariants

artifact: `docs/backend-design.md`, `prompts/148-PROD-S19-API-Contract.md` and this entry, through `agent-patches/AGENT-141-PROD-S19-API-Contract.patch`.
Branch `feat/production-v1`, based on `4066f6f`. Commit: the commit adding this entry.

tool: OpenAI Codex, 2026-12-08; main agent, building on independently reviewed S-19 design.

prompts: Gustavo Abreu's approval of all seven T3 steps, quoted verbatim in `prompts/148-PROD-S19-API-Contract.md`.

review: Gustavo Abreu approved scope and execution; he has not reviewed the resulting files.
Main agent reviewed the diff and design references. No human review is invented.

checks: Documentation only; patch, whitespace and scope checks passed. No tests run before test-writing step.

evidence: docs/design/S-19.md; approved T3 plan; existing caller/error contract.

risk: Contract precedes implementation. Existing endpoints retain their contract; aggregate response introduces no base-table migration.

### Entry 139 — T3 S-19 acceptance criteria and traceability

artifact: `docs/requirements/backlog.md`, `docs/requirements/traceability.md`, `prompts/149-PROD-S19-Acceptance-Criteria.md` and this entry, through `agent-patches/AGENT-142-PROD-S19-Acceptance-Criteria.patch`.
Branch `feat/production-v1`, based on `6a0212f`. Commit: the commit adding this entry.

tool: OpenAI Codex, 2026-12-08; main agent, criteria derived from approved S-19 design and API contract.

prompts: Gustavo Abreu's approval of all seven T3 steps, quoted verbatim in `prompts/149-PROD-S19-Acceptance-Criteria.md`.

review: Gustavo Abreu approved scope and execution; he has not reviewed the resulting files.
Main agent reviewed the diff and design references. No human review is invented.

checks: Documentation only; AC/INV ranges checked against accepted/proposed IDs, patch application and whitespace/scope checks passed. No tests run before tests-first step.

evidence: docs/design/S-19.md; backend design INV-77..83 and estate contract; approved human request.

risk: Traceability names planned artifacts, not passing tests. No existing acceptance criterion or test expected value changed.

### Entry 140 — T3 S-19 backend tests before implementation

artifact: `tests/test_estate_summary.py`, `tests/test_estate_demo.py`, `tests/test_export_openapi.py`, `prompts/150-PROD-S19-Backend-Tests-Provenance.md` and this entry, through `agent-patches/AGENT-144-PROD-S19-Backend-Tests-Provenance.patch`.
Branch `feat/production-v1`, based on `3674886`. Commit: the commit adding this entry.

tool: OpenAI Codex, 2026-12-08; t3_backend_test_writer wrote tests from committed docs only; main agent generated/applied AGENT-143 and ran the draft. No app/scripts source was inspected by test-writer.

prompts: Gustavo Abreu's approval of all seven T3 steps, quoted verbatim in `prompts/150-PROD-S19-Backend-Tests-Provenance.md`.

review: Gustavo Abreu approved scope and execution; he has not reviewed the resulting files.
Main agent reviewed the diff and design references. No human review is invented.

checks: Before implementation, .venv/bin/python -m pytest tests/test_estate_summary.py tests/test_estate_demo.py tests/test_export_openapi.py -q: 22 failed, 14 passed, 12 errors, 1 warning (29.29 s). Failures identify missing route/models/provisioning CLI/helper; fixture errors identify the not-yet-added age setting. Patch/whitespace checks passed.

evidence: agent-patches/.work/runs/t3-backend-before.txt; S-19; backend INV-77..83; AC-60..66. Test artifacts from AGENT-143-PROD-S19-Backend-Tests.patch; this provenance from AGENT-144.

risk: Tests intentionally fail before code. Only the explicitly approved OpenAPI route/model set additions change existing expectations. Existing selector assertion remains unchanged as the user requested. Snapshot tests cover no persisted writes/freshness; actual isolation semantics require code review.

### Entry 141 — T3 S-19 backend implementation and demo admin

artifact: `app/access.py`, `app/db.py`, `app/main.py`, `app/models.py`, `app/seed.py`, `app/settings.py`, `scripts/add_demo_admin.py`, `docs/openapi.json`, `prompts/151-PROD-S19-Backend-Provenance.md` and this entry, through `agent-patches/AGENT-147-PROD-S19-Backend-Provenance.patch`.
Branch `feat/production-v1`, based on `85ad49f`. Commit: the commit adding this entry.

tool: OpenAI Codex, 2026-12-08; main agent; t3_backend_review independently reviewed SQL scope, snapshots, counts, Paid/age/month semantics, safe fields and serialized demo provisioning, with no blocking findings (including a final CLI-argument review).

prompts: Gustavo Abreu's approval of all seven T3 steps, quoted verbatim in `prompts/151-PROD-S19-Backend-Provenance.md`.

review: Gustavo Abreu approved scope and execution; he has not reviewed the resulting files.
Main agent reviewed the diff and design references. No human review is invented.

checks: Focused before code:22 failed/14 passed/12 errors; after code:48 passed,1 warning(32.05s); final CLI-targeted tests:16 passed,1 warning(4.04s), help exits0 and unknown args exit1 before any database connection. Full backend: 1098 passed, 1 warning in 2725.54s (0:45:25). OpenAPI export/check, patch and whitespace checks passed. Real HTTP on isolated server8013 verified admin MR/PH scope, counts/status, non-admin404 and unauthenticated401, caller query IDs ignored, fresh Paid totals and zero-filled months after two manual demo records.

evidence: AGENT-145 backend patch, AGENT-146 OpenAPI patch, AGENT-155 CLI argument safeguard; raw agent-patches/.work/runs/t3-backend-before.txt, t3-backend-after.txt, t3-full-backend.txt, t3-openapi-export.txt, t3-openapi-check.txt, t3-api-smoke.txt, t3-isolated-admin.txt, t3-demo-final.txt, t3-demo-help.txt, t3-demo-unknown-argument.txt. Isolated project communityconnect-t3-check, databaseport55434/schema t3_demo.

risk: No base-table migration, real processor operation, default-loader or locked-test change. Membership reads stay in access.py; GET uses one REPEATABLE READ READ ONLY snapshot. Demo helper refuses unsupported standard-layout/sequence states and requires fake/demo settings. Page/tests steps follow separately. User subsequently authorized a normal feature-branch push after all seven steps/checks.

### Entry 142 — T3 S-19 page tests before implementation

artifact: `web/src/panels/estate.test.jsx`, `web/src/api/data.test.js`, `web/src/test/fakeApi.js`, `prompts/152-PROD-S19-Page-Tests-Provenance.md` and this entry, through `agent-patches/AGENT-150-PROD-S19-Page-Tests-Provenance.patch`.
Branch `feat/production-v1`, based on `79f73ad`. Commit: the commit adding this entry.

tool: OpenAI Codex, 2026-12-08; t3_page_test_writer authored tests/fake route from S-19 and contract without production-source inspection; main agent applied patches and ran them.

prompts: Gustavo Abreu's approval of all seven T3 steps, quoted verbatim in `prompts/152-PROD-S19-Page-Tests-Provenance.md`.

review: Gustavo Abreu approved scope and execution; he has not reviewed the resulting files.
Main agent reviewed the diff and design references. No human review is invented.

checks: Before page code, root Node22 run: 15 failed | 81 passed (96). Earlier identical scratch run:15 failed/81 passed(10.47s). Existing tests/expectations untouched; whitespace/patch checks passed.

evidence: AGENT-148 page tests, AGENT-149 four-digit fake years, AGENT-156 numeric max-year termination; raw t3-page-before.txt and t3-page-root-before.txt.

risk: Tests intentionally fail until page code. User declined editing web/src/demo.test.js, which remains unchanged; base USERS stays eight and optional admin is exposed separately in step7. Fake changes model only the approved estate contract, not production implementation.

### Entry 143 — T3 S-19 admin estate page

artifact: `web/src/panels/EstatePanel.jsx`, `web/src/App.jsx`, `web/src/demo.js`, `web/src/api/data.js`, `web/src/styles/components.css`, `vite.config.js`, `package.json`, `package-lock.json`, `prompts/153-PROD-S19-Page-Provenance.md` and this entry, through `agent-patches/AGENT-154-PROD-S19-Page-Provenance.patch`.
Branch `feat/production-v1`, based on `c20dce0`. Commit: the commit adding this entry.

tool: OpenAI Codex, 2026-12-08; main agent; t3_page_review independently reviewed scope, accessibility, async safety, optional-admin/base-user contract and lazy loading with no blocking findings.

prompts: Gustavo Abreu's approval of all seven T3 steps, quoted verbatim in `prompts/153-PROD-S19-Page-Provenance.md`.

review: Gustavo Abreu approved scope and execution; he has not reviewed the resulting files.
Main agent reviewed the diff and design references. No human review is invented.

checks: Root Node22 page tests: 96 passed (96), lines 98.98%, 80% gate passed; npm build passed. Candidate checks:96 passed,98.98% lines. Original selector assertion untouched and passes. OpenAPI export/check passed; backend full result recorded in Entry141. Browser preview showed one ADMIN estate with2 communities/4 units/4 residents, real status/paid/age tables and charts, plus resident view without estate. HTTP checks confirmed role denials, fresh totals and zero-filled months.

evidence: AGENT-151 page, AGENT-152 lazy charts, AGENT-153 exact dependency pins, this AGENT-154 provenance; raw t3-page-final-coverage.txt, t3-page-final-build.txt, t3-node22-ci.txt, t3-lazy-candidate-coverage.txt/build.txt, t3-api-smoke.txt and t3-openapi-final-check.txt, plus t3-candidate-audit.json; native browser observations at8014/app.

risk: No sign-in mode, base table, default-loader, old data-module behavior, locked file or original selector test changed. Installed node@22 symlink points to25.6; checks use official SHA256-verified Node22.22.2 in ignored scratch, without altering system tools. Existing six moderate dev-only Allure advisories remain. Charts load only when needed; initial bundle244kB and lazy chart chunk455kB in candidate. Preview data remains isolated; no real payments. User subsequently authorized pushing the finished feature branch to origin after all seven commits/checks; no force-push or merge. The successful push result will be verified against remote HEAD and reported separately.

### Entry 144 — T4 Mermaid / C4 Architecture Diagrams

artifact: `docs/architecture/01-context.md`, `02-containers.md`, `03-components.md`, `04-deployment.md`, `05-sequences.md`, `06-data-model.md`, `07-constraints.md` (all new), `docs/architecture.md` (contents section), `prompts/154-PROD-T4-Architecture-Diagrams.md` and this entry, from `agent-patches/AGENT-157-PROD-t4-architecture-diagrams.patch`. Branch `feat/production-v1`, based on `0249555`. Commit: the commit on that branch that adds this entry.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent. Drafted while ChatGPT Codex built T3 (Entries 137 to 143) and committed after it.

prompts: Gustavo Abreu's request for Mermaid/C4 diagrams and his go-ahead for T4, quoted in `prompts/154-PROD-T4-Architecture-Diagrams.md`, section 1.

review: Gustavo Abreu chose the location; he has not reviewed the diagrams. The architecture lead (Sandeep Garg) owns `docs/architecture.md`; the pages say the contract wins if they differ.

checks: Documentation only; no tests run. Every named table, column, view, route, message, setting, default, port and file was checked against the code at `0249555` (four first-draft errors fixed, listed in prompt 154). Rendering was **not** checked: no Mermaid parser is installed and none was added.

evidence: `db/changelog/sql/001-baseline.sql`, `002-sample-data-views.sql`; `app/main.py`, `app/payments.py`, `app/db.py`, `app/settings.py`; `docker-compose.yml`; `web/src/App.jsx`, `web/src/panels/EstatePanel.jsx`; `docs/design/S-19.md`; `docs/backend-design.md` §2.

risk: Mermaid's C4 diagram types are experimental; a page may not render on GitHub until checked. The diagrams go out of date as S-9, S-12 and NFR-1 land; each story should update the page it changes.

### Entry 145 — T5 Cold-Reader README and Setup Check

artifact: `README.md` (rewritten), `scripts/check_setup.sh` (new), `Makefile` (`check`, `setup-db`, `demo-admin`), `.env.example` (schema `demo`), `prompts/155-PROD-T5-Cold-Reader-README.md` and this entry, from `agent-patches/AGENT-158-PROD-t5-readme-setup-check.patch`. Branch `feat/production-v1`, based on `433fef1`. Commit: the commit on that branch that adds this entry. Supersedes the unapplied README patches AGENT-77 and AGENT-104.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 8, 2026, main agent.

prompts: Gustavo Abreu's request for a cold-reader README with prerequisites and a way to validate the setup, quoted in `prompts/155-PROD-T5-Cold-Reader-README.md`, section 1.

review: Gustavo Abreu authorized the agent, for this task only, to rewrite and commit `README.md`, which AGENTS.md otherwise reserves for humans. He has not reviewed the result. AGENTS.md's "Commands" section still says the commands are provisional until a team member tries them on a fresh clone.

checks: On the developer's Mac: `bash scripts/check_setup.sh`: Part 1 all PASS or WARN (Node 25.6 is outside `package.json` engines: WARN), exit 0; Part 2 reported the missing `.env` and the unmigrated `public` schema correctly. On a throwaway schema `t5check`: `make setup-db` (2 changesets applied), `make demo-data` (8 users), `make demo-admin` (`ADMIN user_id=9`) all succeeded. `COMMUNITYCONNECT_DB_SCHEMA='bad;name' make setup-db` stopped with "Invalid COMMUNITYCONNECT_DB_SCHEMA". No test suite was run: no application code or test changed.

evidence: The command output above, run by the agent on 2026-12-08.

risk: **Not yet followed on a fresh clone by a person**, which is the real test of a cold-reader README (handout 4a). The check script is tested only on macOS (bash 3.2); Linux and WSL are untested. The throwaway schema `t5check` remains in the local `communityconnect` database; a person may drop it.

### Entry 146 — 5b Characterization Rerun with a Clean Database per Test

artifact: `scripts/characterization_isolated.py` (new), from `agent-patches/AGENT-159-PROD-5b-characterization-isolated-rerun.patch`; `evidence/final/characterization-after-isolated.txt` (raw output of that script); `FINAL.md` §1 row 5b, §6 5b and the remaining-items table and this entry, from `agent-patches/AGENT-161-PROD-5b-final-and-ledger.patch`; `prompts/156-PROD-5b-Characterization-Isolated-Rerun.md`, from `agent-patches/AGENT-162-PROD-5b-prompt-156.patch`. Branch `feat/production-v1`, based on `9ef965e`. Commit: the commit on that branch that adds this entry. Answers the instructor's final-milestone feedback on 5b ("46 of 107 characterization tests fail after the swap, and nine of those differences were never resolved").

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 17, 2026, main agent; no subagents.

prompts: Gustavo Abreu's requests to triage the 46 characterization failures, prepare a runner script, apply it and run it, and draft this update, quoted in `prompts/156-PROD-5b-Characterization-Isolated-Rerun.md`, section 1.

review: Gustavo Abreu approved the runner-script patch, applying it and running it. He has not reviewed the classification. The agent first triaged the 46 differences of Entry 112 from the failure output in `evidence/final/characterization-after.txt` and found that most failed in setup on data left by earlier tests, and that the Entry 112 classification, made from test names, was contradicted by the output in places (a `null` body is not 422; the "Invalid date" and D25 rows never reached their check). The script keeps tests and application code unchanged and gives every test a freshly seeded schema. It runs one `DROP SCHEMA` statement outside the five SQL modules AGENTS.md names, built with `psycopg.sql.Identifier` and limited to schema names starting with `char5b_`; the team should accept this or move it into `app/seed.py`. The patch file's first header line names a scratch path instead of `/dev/null`; `git apply --numstat` confirms the target `scripts/characterization_isolated.py`.

checks: `git apply --check` and `--numstat` on AGENT-159: clean, one new file. `python scripts/characterization_isolated.py --only "resetStore > restarts id generation"`: 1 test, ran alone, ids start at 1. Full run, `COMMUNITYCONNECT_DATABASE_URL=postgresql://postgres:postgres@localhost:5433/communityconnect`, Node 25.6.0: **81 passed, 26 failed** of 107 (exit 1, as expected when any test differs). Compared with Entry 112's 46: no new difference; 20 differences gone. No backend or page test suite was run: no application code or test changed.

evidence: `evidence/final/characterization-after-isolated.txt`; `evidence/final/characterization-after.txt` (Entry 112); CS 690 Final Project Milestone handout 5b; `docs/backend-design.md` §4 and §5; S-1 D12; S-6 D25.

risk: The 9 differences caused by D25 hide the behaviours those tests were written for (D16 counting, D17 no retry, cross-community runs, manual-payment skip and attempt number); the characterization rerun does not cover them, and their mapping to backend tests is not checked here. The `null`-body bug in `web/src/api/data.js` is recorded, not fixed. The run used Docker PostgreSQL on host port 5433 because a local PostgreSQL 18 held 5432; the script refuses to run if its backend port is busy but does not check which server it reaches on the database URL.

### Entry 147 — 3a Architecture Document and Diagram Show the System as Built

artifact: `docs/architecture.md` and `docs/architecture.svg`, from `agent-patches/AGENT-164-PROD-3a-architecture-as-built.patch`; this entry, from `agent-patches/AGENT-167-PROD-3a-ledger-entry-147.patch` (replaces AGENT-166, whose checks and risk fields were wrong); `prompts/157-PROD-3a-Architecture-As-Built.md`, from `agent-patches/AGENT-168-PROD-3a-prompt-157.patch`. Branch `feat/production-v1`, based on `b8f9d9b`. Commit: the commit on that branch that adds this entry. Answers the instructor's final-milestone feedback on 3a ("The architecture document and diagram still show the page and new endpoints as planned").

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 17, 2026, main agent; no subagents.

prompts: Gustavo Abreu's requests to draft the architecture.md patch, apply it and draft this entry, quoted in `prompts/157-PROD-3a-Architecture-As-Built.md`, section 1.

review: Gustavo Abreu approved applying AGENT-164. Nobody has yet compared the result with the running system; Sandeep Garg owns the architecture document (its status line still reads "draft prepared by Claude Code (AGENT-30) for team review", left for him to change). Changes: every "planned" marker is removed from the page, `models.py`, `POST /payment-runs`, the manual-payment endpoint, the demo loader and `tests/api`, in the Mermaid diagram, its footnote, the parts list and the SVG. The page box is now solid in the SVG. Dashed lines and boxes now mean development- or setup-only paths (the Vite proxy and the demo loader). The footnote states that `POST /payment-runs` exists only in demo mode (S-6 D36). The end-to-end example's step 2 was also corrected: it showed `submitRequest(userId, communityId, …)`, but `web/src/api/data.js` sets the caller with `setCurrentUser(userId)` and takes `submitRequest(communityId, {category, description})`. The diagram keeps the final-milestone scope; the production-v1 additions (S-2 manager routes, S-19 estate summary) are in `docs/architecture/` (Entry 144).

checks: `git apply --check` and `--numstat` on AGENT-164: `docs/architecture.md` +13/−11, `docs/architecture.svg` +8/−8. No "planned" remains in either file (`grep -i planned`). The SVG parses as XML (`xml.dom.minidom`). The routes named were checked against the decorators in `app/main.py` and the page mount at `/app` (`app/main.py`, `StaticFiles`). The SVG was rendered with macOS Quick Look (`qlmanage -t`) and viewed: every changed label fits inside its box (the preview crops to a square, so the unchanged processor and database boxes on the right were cut off in the preview, not in the file). No test suite was run: no application code or test changed.

evidence: `app/main.py` (routes, `/app` mount); `web/src/api/data.js` (`setCurrentUser`, `submitRequest`); S-1 FA-1; S-6 D36, D37; ADR 0004, ADR 0005; CS 690 Final Project Milestone handout 3a.

risk: Two SVG labels are one or two characters longer than before (`models.py: typed bodies (ADR 0004)`, `+ POST /payment-runs (demo mode only)`); the rendered preview shows them inside the box, but the SVG was checked in one renderer only. The diagram does not show the routes added after `v1.0`; readers must use `docs/architecture/` for those.

### Entry 148 — 5d End-to-End Screenshots Through the Page, Across a Backend Restart

artifact: `evidence/final/screens/01-start.png`, `02-R1-request-submitted.png`, `03-M1-status-run-manual-payment.png`, `04-after-restart-R1.png`, `05-after-restart-M1.png` (new; raw tool output, copied by the agent at the human's request); this entry, from `agent-patches/AGENT-170-PROD-5d-ledger-entry-148.patch`; `prompts/158-PROD-5d-End-to-End-Screenshots.md`, from `agent-patches/AGENT-171-PROD-5d-prompt-158.patch` (its reference here fixed by `AGENT-172`). Branch `feat/production-v1`, based on `7dfac59`. Commit: the commit on that branch that adds this entry. Answers the instructor's final-milestone feedback on 5d ("No end-to-end evidence: no screenshots after a restart").

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 18, 2026, main agent; no subagents. Browser: Playwright (Python package already installed in the system Python 3.14) driving its cached headless Chromium; nothing was installed.

prompts: Gustavo Abreu's requests to capture the end-to-end screenshots for 5d, copy them and draft this entry, quoted in `prompts/158-PROD-5d-End-to-End-Screenshots.md`, section 1.

review: Gustavo Abreu asked for the screenshots and their copy into `evidence/`. He has not reviewed them. The agent viewed every screenshot. The first after-restart screenshot of R1 was taken while the page was scrolled, so the sticky header covered the "Mountain Ridge · Resident" heading; the agent made the driver scroll to the top before each screenshot and retook screenshots 04 and 05 against the same restarted backend (that phase only reads data). Screenshots 01 to 03 were taken before that change and show no such fault.

checks: Setup: `npm run build` (Node 25.6.0); `scripts/load_demo_data.py` into a new schema `e2e5d` (8 users); `uvicorn app.main:app --port 8000` with `COMMUNITYCONNECT_DB_SCHEMA=e2e5d`, `COMMUNITYCONNECT_PROCESSOR=fake`, `COMMUNITYCONNECT_DEMO_MODE=true` and the Docker database on host port 5433 (a local PostgreSQL 18 held 5432); `.env` was not read. Through the page at `http://localhost:8000/app/`: R1 submitted request #3 (Electrical, "Hallway light flickers on the second floor"), shown Open (AC-1); M1 moved it to In progress (AC-7); M1 started a demo run dated 2027-01-05: "Charged 1, failed 1, skipped 0" (unit 12 debit Paid, AC-19; unit 20 declined token Failed, AC-22's decline, not its retry; unit 14 ACH not charged, OQ2); M1 recorded a manual payment for unit 14, 2027-01, Paid (AC-21). Restart: the API process was stopped (`curl` to `/app/` returned no response, code 000), started again ("Application startup complete"), and the page reloaded. After the restart R1 saw #3 In progress and the unit 12 Paid payment, and M1 saw all three requests and the same three payments. Console errors: none, in both phases. No test suite was run: no application code or test changed.

evidence: `evidence/final/screens/` (five PNGs); CS 690 Final Project Milestone handout 5d; S-6 D25 (the run date is in 2027 because the demo schedules were created on 2026-12-18 and are due only on a date strictly after that), D36; S-6 §8 OQ2.

risk: The driver script (`drive.py`) and the API start script stayed in the agent's scratch folder and are not in the repository, so the run cannot be repeated exactly from the repo; the steps are in this entry. Only the API process was restarted, not the database container; persistence across a database restart rests on the Docker volume `pgdata` and was not shown here. AC-22's retry after the delay and AC-18's schedule creation through the page are not shown. The schema `e2e5d` remains in the local database; a person may drop it.

### Entry 149 — 6d End-to-End Column of the Traceability Matrix

artifact: `FINAL.md` §7 6d (the "End to end" column for AC-1 to AC-6 and AC-18 to AC-22, and the matrix introduction), §1 row 6d and the remaining-items table, from `agent-patches/AGENT-173-PROD-6d-end-to-end-column.patch`; this entry, from `agent-patches/AGENT-174-PROD-6d-ledger-entry-149.patch`; `prompts/159-PROD-6d-End-to-End-Column.md`, from `agent-patches/AGENT-175-PROD-6d-prompt-159.patch`. Branch `feat/production-v1`, based on `821b61e`. Commit: the commit on that branch that adds this entry. Answers the instructor's final-milestone feedback on 6d ("The end-to-end column of the traceability matrix says 'NOT DONE YET' for every criterion").

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 18, 2026, main agent; no subagents.

prompts: Gustavo Abreu's requests to draft the 6d column update, apply it, and draft this entry and its prompt, quoted in `prompts/159-PROD-6d-End-to-End-Column.md`, section 1.

review: Gustavo Abreu approved applying AGENT-173. Nobody has checked the column against the screenshots. The agent graded each AC against its Then clause in `docs/requirements/backlog.md`, not against the panel used: **Shown** when a screenshot in `evidence/final/screens/` (Entry 148) shows the Then clause, **Partly shown** when it shows part (the missing part is named in the cell), Not shown otherwise. Result: Shown AC-1, AC-19; Partly shown AC-6 (status in R1's list, not through "Look up"), AC-18 (R1's debit schedule, not the AC's ACH schedule), AC-21 (manual payment recorded after the run, so "no scheduled charge is made" is not shown), AC-22 (the declined charge is Failed; the retry is not shown); Not shown AC-2 to AC-5 and AC-20 (the API was restarted after the run, not during it). The matrix introduction says the column is not yet reviewed by a team member; §1 row 6d is marked **TEAM TO CONFIRM**.

checks: `git apply --check` and `--numstat` on AGENT-173: `FINAL.md` +17/−14. No row of the matrix still ends in "NOT DONE YET". Each cell was compared with the screenshot it cites (the agent viewed all five in Entry 148). The counts in §1 row 6d (2 shown, 4 partly shown, 5 not shown) match the cells. No test suite was run: no application code or test changed.

evidence: `evidence/final/screens/` (Entry 148, commit `821b61e`); `docs/requirements/backlog.md` (AC-1 to AC-6, AC-18 to AC-22); CS 690 Final Project Milestone handout 6d.

risk: Five ACs have no end-to-end evidence and four have only part of it; further screenshots through the page could cover AC-2 to AC-6, AC-18 (R5's ACH schedule) and AC-21 (manual payment before the run), while AC-20 (restart during a run) and AC-22's retry are shown only by their API tests. Three places in `FINAL.md` still say 5d is not done (§1 row 5d, the story summary for S-1 and S-6, and §6 5d); they are outside this change.

### Entry 150 — FINAL.md No Longer Says 5d Is Not Done

artifact: `FINAL.md` §1 row 5d, §1b story summary (S-1 and S-6 "Does not work yet" cells), §6 5d and the remaining-items row for §6 5d, from `agent-patches/AGENT-177-PROD-5d-final-md-status.patch`; this entry, from `agent-patches/AGENT-178-PROD-5d-ledger-entry-150.patch`; `prompts/160-PROD-5d-FINAL-md-Status.md`, from `agent-patches/AGENT-179-PROD-5d-prompt-160.patch`. Branch `feat/production-v1`, based on `fb17e7e`. Commit: the commit on that branch that adds this entry. Follows Entries 148 and 149: three places in `FINAL.md` still said 5d was not done after the screenshots were committed.

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 18, 2026, main agent; no subagents.

prompts: Gustavo Abreu's requests to fix the three `FINAL.md` places that still said 5d was not done, apply the fix, and draft this entry and its prompt, quoted in `prompts/160-PROD-5d-FINAL-md-Status.md`, section 1.

review: Gustavo Abreu approved applying AGENT-177. Nobody has reviewed the new text. §1 row 5d now says the screenshots are done and not yet reviewed by a team member. The §1b cells say "No failure seen" and list which ACs the screenshots show, as graded in §7 6d (Entry 149). §6 5d now has a table of the five screenshots and what each shows, the limits recorded in Entry 148 (`npm run build` and `uvicorn` rather than `make run`; only the API process restarted; the driver script not in the repository), and a README note: at `v1.0` "Try the story" was still the Milestone 2 S-6 text (`a030c4b`), and README §4 "Run it", rewritten after `v1.0` (`9ef965e`, Entry 145), walks through both stories in the page but has no explicit restart step. The "Facts the team can build on" bullets in §6 5d are unchanged. A first attempt at the patch stopped on a wrong search string ("call the API" where the file reads "calls the API") after the shell had already created `agent-patches/AGENT-176-PROD-5d-final-md-status.patch`, which is empty; AGENT-177 replaces it, and AGENT-176 should be deleted by a person.

checks: `git apply --check` and `--numstat` on AGENT-177: `FINAL.md` +26/−7. After the change, no text in `FINAL.md` says 5d is not done (`grep -i` for "5d … not done", "5d) not done" and "`screens/` does not exist"). The README description was checked against README §4 as it is at `9ef965e`. No test suite was run: no application code or test changed.

evidence: `evidence/final/screens/` (Entry 148, `821b61e`); `FINAL.md` §7 6d (Entry 149, `fb17e7e`); `README.md` §4 at `9ef965e`; CS 690 Final Project Milestone handout 5d.

risk: The other half of the 5d feedback ("Try the story" covers only S-6 without the page) is answered only by pointing to README §4 as rewritten after `v1.0`; the README still has no explicit restart step. The "Facts the team can build on" bullet that cites Entry 104 ("`make run` and `make demo-data` had not been run end to end yet") is left as written, and `make run` itself was not used in Entry 148.

## Commit index: commits up to `v1.0` that no entry names by SHA

Most entries name their own commit as "the commit that adds this entry", which cannot carry its
own SHA. This index names those commits. It covers the 37 non-merge commits reachable from `v1.0`
whose SHA did not appear anywhere in this ledger at `v1.0` (found by matching every 7- to
40-character hexadecimal string in the ledger against `git log v1.0`). The "Ledger" column comes
from each commit's own diff of `LEDGER.md`: the entry headings it adds, or the entries whose lines
it changes. Prepared by Claude Code (AGENT-180) for Sandeep Garg to check; "No entry found" means
no entry records the change and the team should decide whether one is needed.

| SHA | Date | Author | Commit | Ledger |
|---|---|---|---|---|
| `3cc67a4` | 2026-11-09 | Kundan Singh | Ledger entry 35: record team review of entries 19-34 | Adds Entry 35; corrects wording in Entries 2 to 34 |
| `362a869` | 2026-11-19 | Sandeep Garg | docs: finalize S-6 requirements review | **No entry found**: changes `docs/design/S-6.md`, `docs/requirements/backlog.md`, `docs/requirements/traceability.md` and adds `docs/reviews/S-6-requirements-finalization.md` |
| `6ab756e` | 2026-11-19 | Sandeep Garg | recorded approval for a teammate | **No entry found**: `docs/reviews/S-6-requirements-finalization.md` |
| `4692bda` | 2026-11-19 | Sandeep Garg | LEDGER changes | Adds Entries 36 to 39 |
| `35ea8a6` | 2026-11-20 | Sandeep Garg | updated LEDGER entries | Adds Entries 40 to 44 |
| `38e1fb8` | 2026-11-21 | Sandeep Garg | fix(s6): prevent scheduled charges when month is already Paid | No ledger change. The change Entry 51 (AGENT-03 F-02 Paid guard) describes: `app/payments.py`, `tests/test_s6_payments.py`, `.claude/settings.json` |
| `497a006` | 2026-11-21 | Sandeep Garg | docs: record AGENT-03 F-02 remediation and test evidence | Adds Entries 48 and 51 |
| `7d74583` | 2026-11-22 | Sandeep Garg | docs: record AGENT-03 F-01 F-03 remediation evidence | Adds Entry 52; prompts for Entries 51 and 52 |
| `7850e77` | 2026-11-22 | Sandeep Garg | update prompts files | No ledger change: prompt files for Entries 51 and 52 |
| `09f82a7` | 2026-11-22 | Sandeep Garg | docs: record AGENT-03 Entry 53 prompts and verification | Adds Entry 53 |
| `17f5efc` | 2026-11-22 | Sandeep Garg | docs(s6): finalize AC-22 post-merge status | Edits Entry 54; prompts 60 and 61; `CLAUDE.md` |
| `7d24517` | 2026-11-22 | Sandeep Garg | docs(m2): finalize S-6 decisions and record agent reviews | Adds Entries 55 to 57 |
| `cba5418` | 2026-11-22 | Sandeep Garg | docs(m2): correct ledger commit references | Edits Entries 58 to 61 |
| `490c3f1` | 2026-11-22 | Sandeep Garg | docs(m2): correct ledger entries | Edits Entry 60 |
| `8653aee` | 2026-11-22 | Sandeep Garg | chore(m2): configure agents and verify tests | Adds Entry 62; `evidence/m2-agent-config-tests.txt` |
| `85a7dc0` | 2026-11-23 | Sandeep Garg | LEDGER update | Edits Entry 63 |
| `be85189` | 2026-11-23 | Sandeep Garg | docs(m2): add commit SHAs to ledger entries 64-68 | Edits Entries 64 to 68 |
| `8229dd8` | 2026-11-23 | Sandeep Garg | docs(m2): record ledger traceability commit SHA | Adds Entry 75 |
| `4d3c01c` | 2026-11-23 | Sandeep Garg | docs(m2): update Ledger formatting | Edits Entries 74 and 75 |
| `09fbb27` | 2026-11-23 | Sandeep Garg | docs(m2): record headless reviewer provenance in ledger | Adds Entry 76 |
| `43d5516` | 2026-11-23 | Sandeep Garg | docs(m2): finalize audit dispositions and ledger entry 77 | Adds Entry 77; `MILESTONE2.md` |
| `54495a5` | 2026-11-23 | Sandeep Garg | docs(m2): finalize coverage analysis and ledger entry 78 | Adds Entry 78; `MILESTONE2.md` |
| `a030c4b` | 2026-11-23 | Sandeep Garg | docs(m2): finalize demonstration mutation dispositions and deliverable mapping | Adds Entry 79; `MILESTONE2.md`, `README.md` |
| `3118f2b` | 2026-11-23 | Sandeep Garg | docs(m2): add milestone submission draft | No ledger change: `MILESTONE2.md` |
| `8ef82d4` | 2026-11-23 | Sandeep Garg | docs(m2): update README while preserving milestone 1 | No ledger change: `README.md` |
| `54db6d3` | 2026-11-23 | Sandeep Garg | docs(m2): add team reflection and individual contribution statements | No ledger change: `MILESTONE2.md`, `docs/M2-team-reflection.md`, `docs/contributions/` |
| `60fdc0f` | 2026-11-23 | Sandeep Garg | docs(m2): restructure milestone report and include headless review findings | No ledger change: `MILESTONE2.md` |
| `7116b37` | 2026-11-23 | Sandeep Garg | docs(m2): record verified headless review commit references | No ledger change: `MILESTONE2.md` |
| `6cce974` | 2026-11-23 | Sandeep Garg | docs(m2): provide required mutation-before evidence filename | No ledger change: `evidence/mutation-before.txt` |
| `b1e984c` | 2026-11-23 | Sandeep Garg | docs(m2): finalize team reflection with safety and mutation evidence | No ledger change: `MILESTONE2.md`, `docs/M2-team-reflection.md` |
| `ebd048e` | 2026-11-23 | Sandeep Garg | docs(m2): synchronize final submission verification checklist | No ledger change: `MILESTONE2.md` |
| `2ad085e` | 2026-11-23 | Sandeep Garg | docs(m2): finalize S-6 requirements traceability and test-lock references | **No entry found**: `MILESTONE2.md`, `docs/requirements/traceability.md`, one paragraph of `docs/design/S-6.md` (test-lock status) |
| `09841f8` | 2026-11-23 | Sandeep Garg | docs(m2): document integration tests and real PostgreSQL boundaries | No ledger change: `MILESTONE2.md` |
| `3873227` | 2026-11-23 | Sandeep Garg | docs(m2): finalize team responsibility mapping and individual contributions | No ledger change: `MILESTONE2.md`, `docs/contributions/` |
| `6c5dd76` | 2026-12-07 | Gustavo Abreu | docs(final): add final milestone expectations (FINAL-01, AISE stage 1) | Adds Entry 81 |
| `789a7ad` | 2026-12-07 | Gustavo Abreu | chore(final): agent setup for final milestone: AGENTS.md, contract-checker, headless scripts (FINAL-05, 4a) | Adds Entry 85 |
| `e552cea` | 2026-12-08 | Gustavo Abreu | test(final): lock check against the pushed final-tests-locked tag (4b, 4f) | Adds Entry 119 |

Merge commits not named either (not counted above): `3877bed` (pull request #1), `8617c99` (merge of
`main`), `b4be5e1` (#10), `66a1fe3` (#11), `5c577b1` (#12), `d3e79cc` (#14).

Commits after `v1.0` whose entries name them only as "the commit that adds this entry" (a later
entry may cite them as its base, which does not say which entry they belong to):

| SHA | Date | Author | Commit | Ledger |
|---|---|---|---|---|
| `b8f9d9b` | 2026-12-17 | Gustavo Abreu | test(prod): 5b characterization rerun with a clean database per test | Adds Entry 146 |
| `7dfac59` | 2026-12-18 | Gustavo Abreu | docs(prod): 3a architecture document and diagram show the system as built | Adds Entry 147 |
| `821b61e` | 2026-12-18 | Gustavo Abreu | docs(prod): 5d end-to-end screenshots through the page across a restart | Adds Entry 148 |
| `fb17e7e` | 2026-12-18 | Gustavo Abreu | docs(prod): 6d end-to-end column of the traceability matrix | Adds Entry 149 |
| `e47dd38` | 2026-12-18 | Gustavo Abreu | docs(prod): FINAL.md no longer says 5d is not done | Adds Entry 150 |
| `dc896f1` | 2026-12-18 | Gustavo Abreu | docs(prod): ledger commit index for the 37 commits no entry named | Adds Entry 151 and this index |

The commit that adds these six rows is itself named only by the next commit that touches this
index.

### Entry 151 — Commit Index for the 37 Commits No Entry Named by SHA

artifact: `LEDGER.md`, section "Commit index: commits up to `v1.0` that no entry names by SHA", from `agent-patches/AGENT-180-PROD-8-ledger-commit-index.patch`; this entry, from `agent-patches/AGENT-181-PROD-8-ledger-entry-151.patch`; `prompts/161-PROD-8-Ledger-Commit-Index.md`, from `agent-patches/AGENT-182-PROD-8-prompt-161.patch`. Branch `feat/production-v1`, based on `e47dd38`. Commit: the commit on that branch that adds this entry. Answers the instructor's final-milestone feedback on 8 ("37 commits, mostly from Milestone 2, are not named by SHA in the ledger").

tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), December 18, 2026, main agent; no subagents.

prompts: Gustavo Abreu's requests to list the 37 commits, draft the commit-index table, apply it, and draft this entry and its prompt, quoted in `prompts/161-PROD-8-Ledger-Commit-Index.md`, section 1.

review: Gustavo Abreu approved applying AGENT-180 and chose to commit it himself. **Sandeep Garg, author of 33 of the 37 commits, has not checked the table**; the section's introduction says it was prepared for him to check. The agent mapped each commit from its own diff of `LEDGER.md` (entry headings added, or entries whose lines changed), not from commit messages: 19 commits add entries, 6 edit entries, 9 change no ledger text, `38e1fb8` (the F-02 Paid-guard code fix) is mapped by subject to Entry 51, which describes it without its SHA, and 3 are marked **No entry found** (`362a869`, `6ab756e`, `2ad085e`: changes to `docs/design/S-6.md`, the backlog, traceability and the S-6 requirements review record that no entry records; a search for the review file's name found no entry). Edits to the entry just before an added one (a separator line) were not listed as edits.

checks: The count was reproduced: of the commits reachable from `v1.0`, 43 have a SHA that no 7- to 40-character hexadecimal string in the `v1.0` ledger matches; 37 without merge commits, the instructor's number. None of the 37 is named by the current ledger as its own record (`a030c4b` appears only in Entry 150, as the commit that last changed the README text). The table has 37 rows; `git apply --check` on AGENT-180: `LEDGER.md` +53. No test suite was run: no application code or test changed.

evidence: `git log v1.0`; `git show v1.0:LEDGER.md`; each commit's `git show -- LEDGER.md`; CS 690 Final Project Milestone handout 8.

risk: The mapping of `38e1fb8` to Entry 51 rests on the commit subject and Entry 51's text, not on a SHA. Three documentation changes, two of them to the S-6 design doc and requirements, still have no entry. The index covers only commits up to `v1.0`: the commits of Entries 146 to 150 (`b8f9d9b`, `7dfac59`, `821b61e`, `fb17e7e`, `e47dd38`) and this one are also named only as "the commit that adds this entry".
