# Prompt 97 — FINAL-07: API Acceptance Tests Drafted First (Deliverable 4b, Phase 3)

## Objective

Draft the API acceptance test suite `tests/api/` from the API contract (`docs/backend-design.md`),
the S-1 and S-6 design docs and the acceptance criteria, before any Phase 5 build task:
- one or more tests per AC of S-1 (AC-1 to AC-6) and S-6 (AC-18 to AC-22);
- one test per contract status and message;
- spec-layer tests (OpenAPI, Content-Type, check order);
- one `test_invN_*` per invariant INV-1 to INV-17.

The suite is committed but **not locked**. The tag `final-tests-locked`, the red run
`evidence/final/api-red.txt` and the `Edit(./tests/api/**)` deny rule wait for:
- Sandeep Garg's acceptance of CD-001;
- the test lead's review;
- the G-3 decision.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - The main agent briefed the work and reviewed the result.
  - The `test-writer` subagent wrote the tests.
- Human: Gustavo Abreu.
- Outputs:
  - `agent-patches/AGENT-35-FINAL-api-tests.patch`: six new files under `tests/api/`, written by
    test-writer.
  - `agent-patches/AGENT-36-FINAL-ledger-and-prompt-FINAL-07-v3.patch (v1 and v2 had malformed `diff --git` headers and were not used)`: this prompt and Entry 87.
  - Both applied by the agent on the human's instruction and committed together on
    `feat/final-milestone`.

## 1. Human prompts (verbatim)

> yes, draft the tests/api suite

> apply it and commit, and draft the ledger entry

## 2. Brief given to the test-writer subagent (summary)

- **Sources:** expected values only from `docs/backend-design.md` §2–§7, `docs/design/S-1.md`,
  `docs/design/S-6.md` (D27, D31, D32, D36–D38, §8) and `docs/requirements/backlog.md`.
  - Never from reading or running `app/`.
  - Existing fixtures (`tests/conftest.py`, `tests/helpers.py`,
    `tests/acceptance/s6_support.py`) were read for patterns only.
- **CD-001 tags:** every test whose expected value depends on an item not yet accepted is marked
  `# CD-001 pending: CD-n`:
  - CD-1: who may run a payment run, its scope, and `today`;
  - CD-3: 409 "Dues are not set";
  - CD-4: the wording of the seven new messages.
- **Restrictions:**
  - do not modify the locked `tests/conftest.py`;
  - no `skip` or `xfail`;
  - assert exact values;
  - do not run pytest (not in the allow list);
  - check syntax with `py_compile`;
  - build one new patch, check `test ! -e` first, then run `git apply --check`.
- **Report back:** a red/green prediction from the docs for each test, and every contract gap
  together with the choice made.

## 3. How the main agent reviewed it

- **Patch:** re-ran `git apply --check` and confirmed the six headers. Only `tests/api/` is
  touched.
- **`FakeProcessor.calls[...][2]` is part of the contract.** The idempotency key is read from
  there, and S-6 D29 specifies `calls` as `(token, amount_cents, idempotency_key)`.
- **`skipped: 1` matches D16.** It is expected after a run in a month already `Paid`. D16 counts
  due schedules left unpaid because the month was `Paid`. No test asserts `skipped` after a
  replay, as D16 requires.
- **Left open:** the threaded 409 test (`GatedProcessor`) may be timing-sensitive. Its stability
  is unknown until a human runs it.
