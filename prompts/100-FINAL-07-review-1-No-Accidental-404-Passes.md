# Prompt 100 — FINAL-07 Review Change 1: No Accidental 404 Passes (Deliverable 4b)

## Objective

Handout 4b review rule: each API test must fail because the endpoint is missing, not because of a
mistake in the test. Six tests on the two new routes (`POST /payment-runs` and
`POST /communities/{cid}/units/{uid}/manual-payments`) passed before the build, only because the
routes did not exist. Make them fail for the right reason, without changing any existing
assertion.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the patch;
  - the main agent reviewed it and applied it on the human's instruction.
- Human: Gustavo Abreu.
- Output: `agent-patches/AGENT-40-FINAL-review-no-accidental-404-passes.patch`, applied and
  committed on its own. Its sibling, AGENT-41, is a separate review change.

## 1. Human prompts (verbatim)

> prepare Kundan's review changes as patches

> apply AGENT-40 and commit

## 2. Brief given to test-writer (summary)

- **Positive check.** Add a positive check inside each affected test, after its 404 assertions:
  an allowed caller (M1) sends the same request and must get the success response the contract
  gives. The expected values come only from `docs/backend-design.md` §4–§5 and S-6 D16, D18, D25,
  D27, D36 and D37.
- **Restrictions:**
  - never change an existing assertion;
  - keep each 404 check free of side effects;
  - keep the `CD-001 pending` markers accurate;
  - leave the demo-mode-off test as it is, with only a comment, because a 404 there is the
    contract (D36).
- **Undecided points become questions,** not tests: `today: null`, an empty body, the `today`
  format, GET with demo mode on, 422 while the lock is held, and the "Dues are not set" case.

## 3. Main-agent review

- **Patch check:** `git apply --check` passed.
- **Setup verified:** `test_payment_runs_404_not_a_manager_api` already creates R1's day-5
  schedule, so the control's `charged: 1` on 2026-12-05 follows from D18 and D25.
- **Unit choice:** the manual-payment controls use MR/MR-12 because Pine Hollow and Elm Court
  have no dues, and there a control would hit 409 "Dues are not set" (CD-3).
