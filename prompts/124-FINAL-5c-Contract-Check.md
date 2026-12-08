# Prompt 124 — Contract Check and Answers (Deliverable 5c)

## Objective

Handout 5c:
1. Run the `contract-checker` subagent against the page and the backend.
2. Answer every finding: fixed (with the commit) or rejected (with a reason).

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `contract-checker` subagent ran headless through `scripts/contract_check.sh`;
  - the main agent wrote fixes 2 and 3;
  - the `test-writer` subagent wrote their tests and, with the human's approval, changed one
    expected value.
- Human: Gustavo Abreu.
- Outputs:
  - `evidence/final/contract-check.md` (raw);
  - `AGENT-98` (fixes);
  - `AGENT-99` (new tests);
  - `AGENT-101` (the approved change to one test);
  - `AGENT-102` (this prompt and Entry 114);
  - `docs/openapi.json` (re-exported).

## 1. Human prompts and answers (verbatim)

> answer the contract check findings when it finishes

> commit the contract fixes when the tests pass

> commit the contract fixes when the suite finishes

Answer to the agent's question about the test the fix broke:
- "Update that test (Recommended)".

## 2. The five findings and the answers (checked at `c92c135`; verdict `pass`, all minor)

| # | Finding | Answer |
|---|---|---|
| 1 | `web/src/demo.js` hard-codes REQUEST_CATEGORIES, which backend-design §6 says must not be copied | **Rejected.** No §4 route returns the categories. Adding one changes the contract, which is the team's decision (AGENTS.md "API contract rule"). The server still enforces INV-4: a changed setting gives 422 "Unknown category", and the page shows it. Accepted demo limitation. |
| 2 | `SchedulePanel` treated every error from `GET .../payment-schedules/mine` as "no schedule" | **Fixed in this commit.** 404 (S-6 D22, no schedule) still shows the form; any other error shows its `detail`. Tests: `web/src/panels/schedule-errors.test.jsx`. |
| 3 | `docs/openapi.json` had FastAPI's 422 schema (`detail` as a list), no 401/404/409 responses, and `month` optional and nullable | **Fixed in this commit.** `ErrorOut {detail: string}` replaces `HTTPValidationError`/`ValidationError`; every operation lists exactly its §4 error codes with `ErrorOut`; `month` is required with the D9 pattern. Runtime behaviour unchanged. Tests: `tests/test_openapi_errors.py`. `docs/openapi.json` re-exported. |
| 4 | `/docs`, `/redoc`, `/openapi.json` are served but not listed in §4 | **Rejected for the code.** `/openapi.json` is the document §7 publishes and the locked spec-layer tests read. **For the team:** add a line to §4 listing these documentation routes (contract change, design doc first). |
| 5 | §4's "through `/app/` in production" wording vs. the API at the root | **Rejected, as a false positive:** the page is served from `/app/` and calls the API at the root of the same origin. **For the team:** clarify that sentence in `docs/backend-design.md`. |

## 3. How the agent did it

1. **The run.** The headless run wrote the raw report.
2. **The answers.** The agent proposed an answer for each finding and made fixes 2 and 3 as a
   patch.
3. **A test broke.** Fix 2 made a committed page test fail: the test expected one alert when the
   server is unreachable, and now there are two, because the schedule panel no longer hides its
   error.
   - AGENTS.md forbids changing an expected value to make code pass, so the agent asked the
     human.
   - He approved updating that one test; `test-writer` changed only that expected value.
4. **Checks.** The page tests and the full backend suite were run, and the OpenAPI document was
   re-exported and checked.
