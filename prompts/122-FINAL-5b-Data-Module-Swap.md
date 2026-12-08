# Prompt 122 — Phase 6 Step 4: `data.js` Switched to the API (Deliverable 5b)

## Objective

Handout 5b:
1. Switch the page's data module from localStorage (v0) to the API, keeping the function names
   and signatures.
2. Run the characterization tests (5a) again.
3. Call each difference an intended change or a bug.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the main agent switched `data.js` and ran the characterization tests against a live API;
  - the `test-writer` subagent reworked the component tests and wrote the `data.js` unit tests.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-94` (`data.js`, Vitest include split, `test:characterization` script);
  - `AGENT-95` (tests);
  - `AGENT-96` (coverage exclude for the test-only fake API);
  - `AGENT-97` (this prompt and Entry 112).

## 1. Human prompts (verbatim)

> Please help me get to the final outcome if we can parallelize

> commit step 4 when the component tests are done

## 2. How the agent did it

1. **Switched `data.js` to `fetch`.**
   - It sends `X-User-Id` and JSON bodies, and returns `{ok, status, data | detail}`.
   - The base URL is the same origin, or `VITE_API_BASE` when tests call a live API.
   - The characterization tests now run only with `npm run test:characterization`
     (`CHARACTERIZATION=1`), because they need a live API.
2. **Ran the characterization tests against a live API.** First the demo-loaded backend, then,
   for a fairer comparison, a backend with only the demo users, communities, units and Mountain
   Ridge dues (no requests, schedules or payments).
   - uvicorn on port 8010, `PROCESSOR=fake`, `DEMO_MODE=true`.
   - Result: **61 passed, 46 different**, saved in `evidence/final/characterization-after.txt`.
3. **Classified the differences.** The agent classified the 46 from the test names and the
   design docs. The rows marked "Check" need a human decision.

## 3. The 46 differences (agent's classification; the team confirms or changes it in FINAL.md 5b)

| # | Characterization test (5a) that differs after 5b | Classification | Why |
|---|---|---|---|
| 1 | createSchedule > a null body rejects with a TypeError | Intended (v0 bug fixed) | The API answers 422 "Invalid request body" (S-1 D7, S-6 D12) instead of v0's TypeError. |
| 2 | createSchedule > a rejected create stores nothing | Check | "stores nothing" was checked through v0's store; with the API the check sees earlier tests' rows. Human to confirm. |
| 3 | createSchedule > a resident creates an active schedule for their unit; token is not returned | Intended | R1 already has a schedule from an earlier test on the server (one per unit, S-6 D11), so later creates get 409; v0 was reset between tests. |
| 4 | createSchedule > a second schedule for the same unit -> 409 Schedule already exists; values checked first | Intended | R1 already has a schedule from an earlier test on the server (one per unit, S-6 D11), so later creates get 409; v0 was reset between tests. |
| 5 | createSchedule > all three methods and days 1 and 28 are accepted | Intended | R1 already has a schedule from an earlier test on the server (one per unit, S-6 D11), so later creates get 409; v0 was reset between tests. |
| 6 | createSchedule > day 15.0 is accepted as an integer | Intended | R1 already has a schedule from an earlier test on the server (one per unit, S-6 D11), so later creates get 409; v0 was reset between tests. |
| 7 | createSchedule > requests, schedules and payments share one id counter | Intended | Each table has its own ids on the server (backend-design §1). |
| 8 | createSchedule > the schedule has no created_at field | Intended | Pinned v0's stored fields; the API's ScheduleOut also omits created_at, but the test read v0's localStorage, which no longer exists. |
| 9 | createSchedule > the token is stored as given, not trimmed | Intended | Pinned v0's stored token in localStorage; the server stores it and never returns it (INV-8). |
| 10 | getMySchedule > a neighbor's schedule is not returned | Intended | Same: schedules from earlier tests persist on the server. |
| 11 | getMySchedule > empty data -> 404 Not found (same body as a hidden record) | Intended | The server keeps earlier tests' data (no reset between tests), so 'empty' no longer holds; the contract answers are the same (200 [] / 404). |
| 12 | getMySchedule > manager, board member, resident of another community, unknown community -> 404 | Intended | Same: schedules from earlier tests persist on the server. |
| 13 | getMySchedule > returns the caller schedule without the token | Intended | Same: schedules from earlier tests persist on the server. |
| 14 | getRequest > a non-canonical id such as '01' is accepted | Intended (v0 bug fixed) | Path ids must match ^[1-9][0-9]*$ (backend-design §4); '01' is 404. |
| 15 | getRequest > empty data -> 404 | Intended | The server keeps earlier tests' data (no reset between tests), so 'empty' no longer holds; the contract answers are the same (200 [] / 404). |
| 16 | listPayments > a manager sees every unit of the community for that month, ordered by unit | Check | Likely earlier tests' data in the same month. Human to confirm. |
| 17 | listPayments > a resident sees only their own unit's payments | Check | Likely earlier tests' data. Human to confirm. |
| 18 | listPayments > empty data -> 200 [] for a manager and for a resident | Intended | The server keeps earlier tests' data (no reset between tests), so 'empty' no longer holds; the contract answers are the same (200 [] / 404). |
| 19 | listRequests > a numeric-string community id is accepted | Check | The API accepts '1' (a canonical id); the difference is likely earlier tests' data, not the id. Human to confirm. |
| 20 | listRequests > empty data -> 200 [] | Intended | The server keeps earlier tests' data (no reset between tests), so 'empty' no longer holds; the contract answers are the same (200 [] / 404). |
| 21 | listRequests > returns only the caller own requests, newest first | Check | Likely earlier tests' data (more requests than v0 had). Human to confirm. |
| 22 | recordManualPayment > a manager records a Paid manual payment at the community dues | Check | Likely earlier tests' data (the month already Paid -> 409). Human to confirm. |
| 23 | recordManualPayment > a month already Paid by a run -> 409 Payment already recorded | Intended | Same 409 on the server, but D25 means the run may not have charged; the setup differs. |
| 24 | recordManualPayment > after a Failed scheduled payment, a manual payment is allowed and also has attempt 1 | Check | Server behaviour depends on D25 and earlier data; the contract (D27) allows a manual payment after only Failed attempts. Human to confirm the attempt number. |
| 25 | recordManualPayment > the payment shows in the list | Check | Likely earlier tests' data. Human to confirm. |
| 26 | resetStore > a corrupt store makes every data call reject until resetStore is called | Intended | Data now lives on the server (S-1 D12); the page cannot reset it, so `resetStore` is a no-op and the v0 store, its id counter and its corrupt-store behaviour no longer exist. |
| 27 | resetStore > removes stored requests, schedules and payments | Intended | Data now lives on the server (S-1 D12); the page cannot reset it, so `resetStore` is a no-op and the v0 store, its id counter and its corrupt-store behaviour no longer exist. |
| 28 | resetStore > restarts id generation: the first id after a reset equals the first id before it | Intended | Data now lives on the server (S-1 D12); the page cannot reset it, so `resetStore` is a no-op and the v0 store, its id counter and its corrupt-store behaviour no longer exist. |
| 29 | runPayments > a manager of any community runs payments for every community (M2 charges MR) | Intended | Same scope (CD-1 option A: any manager runs every community), but D25 and earlier data change the counts. |
| 30 | runPayments > a manual payment for the month makes the run count the unit as skipped | Intended | D16 counting with D25 on the server. |
| 31 | runPayments > a new month is charged again | Intended (v0 gap fixed) | D25 on the server. |
| 32 | runPayments > a schedule whose day has not come yet is not charged and not counted | Intended (v0 gap fixed) | The server applies S-6 D25 (due only after the schedule's creation date) and D16 counting. |
| 33 | runPayments > a second run counts the Paid unit as skipped and does not retry the Failed one | Intended (v0 gap fixed) | The server retries a Failed attempt after RETRY_DELAY_DAYS (S-6 D17, D35, AC-22) and counts per D16. |
| 34 | runPayments > an impossible calendar date such as 2026-02-30 is accepted | Intended (v0 bug fixed) | The API checks a real calendar date (S-6 D36 step 3): 422 "Invalid date". |
| 35 | runPayments > charges card schedules due by today; declined token -> Failed; ach is skipped silently | Intended (v0 gap fixed) | D25 creation-date rule and D16 counts on the server; schedules created during the test are not due for an earlier date. |
| 36 | runPayments > day 00 is accepted and charges nothing | Intended (v0 bug fixed) | 422 "Invalid date" (S-6 D36 step 3). |
| 37 | runPayments > malformed or non-string today -> 422 Invalid date | Intended | The API gives 422 "Invalid request body" for a non-string today and 422 "Invalid date" for a bad string (S-6 D36 step 3); v0 gave "Invalid date" for both. |
| 38 | runPayments > month 13 is accepted and creates a payment with an invalid billing_month | Intended (v0 bug fixed) | 422 "Invalid date"; no payment with billing month 2026-13 (INV-14). |
| 39 | runPayments > only the current month is charged; an earlier unpaid month is not caught up | Intended | Same rule (OQ3) on the server, but D25 and earlier tests' data change the counts. |
| 40 | runPayments > payments carry no failed_on, processor_id or idempotency_key | Intended | Pinned v0's stored payment keys; the API stores them and returns only PaymentOut (backend-design §4). |
| 41 | runPayments > without today, the month comes from the UTC date, not the local date | Intended | Same: the server's UTC date. |
| 42 | runPayments > without today, the run uses the real clock (UTC date) | Intended | Without today the server uses its own clock's UTC date (S-6 D36 step 3), not the browser's. |
| 43 | submitRequest > a non-canonical community id such as '01' is accepted as community 1 | Intended (v0 bug fixed) | Path ids must match ^[1-9][0-9]*$ (backend-design §4); '01' is 404. |
| 44 | submitRequest > a null body rejects with a TypeError | Intended (v0 bug fixed) | The API answers 422 "Invalid request body" (S-1 D7, S-6 D12) instead of v0's TypeError. |
| 45 | submitRequest > a rejected submission stores nothing | Check | "stores nothing" was checked through v0's store; with the API the check sees earlier tests' rows. Human to confirm. |
| 46 | submitRequest > length is counted in UTF-16 code units: 1001 emoji -> Description is too long | Intended (v0 bug fixed) | The API counts characters with Python len() on the trimmed text (S-1 D9), so 1001 emoji fit. |
