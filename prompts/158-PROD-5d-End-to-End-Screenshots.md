# Prompt 158 — 5d End-to-End Screenshots Through the Page, Across a Backend Restart

## Objective

Answer the instructor's final-milestone feedback on handout 5d ("No end-to-end evidence: no
screenshots after a restart"): use the real page against the real API and database, restart the
backend, and show with screenshots that the data is still there.

## Execution

- Date: 2026-12-18.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent; no subagents. Browser:
  Playwright (already installed in the system Python 3.14) with its cached headless Chromium.
- Human: Gustavo Abreu.
- Outputs: `evidence/final/screens/` (five PNGs, raw tool output, copied by the agent at the
  human's request); `AGENT-170` (Entry 148); `AGENT-171` (this prompt); `AGENT-172` (Entry 148's
  prompt reference).

## 1. Human prompts (verbatim)

The instructor's feedback that started the session is quoted in
`prompts/156-PROD-5b-Characterization-Isolated-Rerun.md`, section 1; the line answered here is:

> - No end-to-end evidence: no screenshots after a restart, and "Try the story" covers only S-6 without the page (5d).

> capture the end-to-end screenshots for 5d

> copy the screenshots and draft Entry 148

> apply AGENT-170, draft prompt 158, and commit

## 2. What was done

1. Looked for a browser driver: `chromium-cli` was not installed and the project has no
   Playwright dependency; the system Python 3.14 had the Playwright package and its browsers were
   cached, so nothing was installed.
2. Read `web/src/App.jsx` and the panels for the controls to drive (the user selector, the
   request form, the manager's request list, the payment-run and manual-payment forms, the
   payments table).
3. Built the page (`npm run build`), loaded the demo data into a new schema `e2e5d`, and started
   the API on port 8000 with the fake processor and demo mode, against the Docker database on
   host port 5433 (a local PostgreSQL 18 held 5432). `.env` was not read.
4. Before the restart, through the page: R1 submitted request #3; M1 moved it to In progress,
   started a demo run dated 2027-01-05 (D25: after the schedules' creation date) with the result
   "Charged 1, failed 1, skipped 0", and recorded a manual payment for unit 14. Screenshots 01–03.
5. Stopped the API (no response while stopped), started it again, reloaded the page, and showed
   the same request and payments as R1 and as M1. Screenshots 04–05.
6. Viewed every screenshot. The first screenshot 04 was garbled (taken while scrolled; the sticky
   header covered the heading), so the driver now scrolls to the top before each screenshot, and
   04 and 05 were retaken against the same restarted backend (that phase only reads).
7. Stopped the API. Copied the screenshots into `evidence/final/screens/`; drafted Entry 148.

## 3. Open for the team

- Review the screenshots, and name the reviewer in Entry 148.
- Decide whether to add the driver script to the repository so the run can be repeated; it is
  only in the agent's scratch folder.
- README "Try the story" still covers only S-6 without the page (the other half of the 5d
  feedback), and the end-to-end column of the traceability matrix (6d) can now be filled in.
- Drop the `e2e5d` schema from the local database when no longer needed.
