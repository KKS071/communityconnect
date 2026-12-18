# Prompt 156 — 5b Characterization Rerun with a Clean Database per Test

## Objective

Answer the instructor's final-milestone feedback on handout 5b ("46 of 107 characterization tests
fail after the swap, and nine of those differences were never resolved"): find out which of the
46 differences are real, rerun the characterization tests so each test starts from the state v0
gave it, and classify every remaining difference as an intended change or a bug.

## Execution

- Date: 2026-12-17.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent; no subagents.
- Human: Gustavo Abreu.
- Outputs: `AGENT-159` (`scripts/characterization_isolated.py`); `AGENT-161` (`FINAL.md` §6 5b,
  §1 row 5b and the remaining-items table; Entry 146); `AGENT-162` (this prompt);
  `evidence/final/characterization-after-isolated.txt` (raw script output, copied by the agent
  at the human's request). `AGENT-160` was written with broken paths (`a/a/FINAL.md`), does not
  apply, and is superseded by `AGENT-161`.

## 1. Human prompts (verbatim)

The session opened with the instructor's feedback, pasted by Gustavo Abreu:

> The Milestone 2 follow-up was not written (1a).
> - The architecture document and diagram still show the page and new endpoints as planned (3a).
> - AGENTS.md commands are still marked provisional (4a).
> - 46 of 107 characterization tests fail after the swap, and nine of those differences were never resolved (5b).
> - No end-to-end evidence: no screenshots after a restart, and "Try the story" covers only S-6 without the page (5d).
> - The end-to-end column of the traceability matrix says "NOT DONE YET" for every criterion (6d).
> - At v1.0 the README has no "Run it" section for the page, the make commands or the demo data (7).
> - No fresh-clone check (7).
> - 37 commits, mostly from Milestone 2, are not named by SHA in the ledger (8).
> - Several ledger entries say nobody reviewed the agent's work, including the page, the property test and the mutation triage (8).
> - The three review catches were never chosen or written (8).
> - FINAL.md is an unfinished draft, with 15 "TEAM TO WRITE" notes and no team roles (9).
> - No final report in the repository (10).
> - No slides or backup video (11).
>
> The backend is very good. The contract, the 17 data rules and the locked tests are careful work, and all 876 backend and 59 page tests pass. The project was tagged before the written deliverables were done. All 39 final milestone commits are by Gustavo, although the Milestone 2 feedback asked every member to commit their own work.

> this is the feedback from my professor

> start by triaging the 46 characterization test failures

> yes, prepare the runner script patch

> check my settings .json for claude and update yourself
> let's continue

> apply the patch and run the script

> I stopped postgres, start docker and continue

> triage the results when the run finishes

> draft the FINAL.md 5b update and ledger entry

> apply the patch, copy the evidence, and draft the prompt file

## 2. What was done

1. Checked each feedback item against the repository and reported which were confirmed, which
   were already fixed on `feat/production-v1` after `v1.0`, and which only a human can do.
2. Triaged the 46 differences in `evidence/final/characterization-after.txt` from the failure
   output, not from test names. Found that the 5b rerun shared one database with no reset between
   tests (`resetStore` is a no-op since the swap), so 37 of the 46 failed in setup on earlier
   tests' data, and that the Entry 112 classification was contradicted by the output in places.
3. Wrote `scripts/characterization_isolated.py` (`AGENT-159`): one backend (port 8010, fake
   processor, demo mode) on a dedicated `char5b_` schema; before each test the schema is dropped,
   recreated and seeded with only the demo people, communities, units and Mountain Ridge dues
   (ids as in `web/src/demo.js`, checked); each test runs alone with an anchored `-t` pattern,
   and the script stops unless exactly one test ran. No test or application file changed.
4. After the human's approval, applied the patch and ran the script. The system PostgreSQL 18
   still held port 5432 after the human's attempt to stop it, so the agent started the project's
   Docker database on host port 5433 (`COMMUNITYCONNECT_DB_PORT=5433`) and passed
   `COMMUNITYCONNECT_DATABASE_URL` without reading `.env`. A one-test dry run, then the full run:
   **81 passed, 26 failed** of 107; no new difference compared with the 46.
5. Classified the 26 from the failure output: 8 intended (data now on the server), 7 intended
   (v0 bugs fixed by the contract), 9 intended (S-6 D25: due only after the schedule's creation
   date), 2 one bug kept from v0 (a `null` body throws a `TypeError` synchronously in
   `web/src/api/data.js`).
6. Drafted `FINAL.md` §6 5b and Entry 146 (`AGENT-161`); after approval, applied it and copied the
   raw output to `evidence/final/characterization-after-isolated.txt`.

## 3. Settings note

At the start of the session `.claude/settings.json` had an uncommitted change that empties
`permissions` (no allow or deny rules). The agent kept to the removed rules (changes as patches
in `agent-patches/`, no `.env` reads, no push) because CLAUDE.md still requires them. A command
that would have read `.env.example` was rejected by the human, and the agent did not retry it.

## 4. Open for the team

- Confirm the classification of the 26 differences and remove the `TEAM TO CONFIRM` note in
  `FINAL.md` §6 5b; name the reviewer in Entry 146.
- Decide whether to fix the `null`-body bug in `web/src/api/data.js` or accept it.
- Accept the script's `DROP SCHEMA` statement outside the five SQL modules named in AGENTS.md, or
  move it into `app/seed.py`.
- Check that the behaviours the 9 D25 tests no longer reach are covered by backend tests.
- Delete the unusable `agent-patches/AGENT-160-PROD-5b-final-and-ledger.patch`.
