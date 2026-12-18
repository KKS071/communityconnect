# FINAL.md: CommunityConnect, CS 690 final milestone

Draft of the factual parts, made from the repository on branch `feat/final-milestone` at `0f384a5`, updated for `b7b2a8c`
(previous draft: `2ed58d7`). Every SHA below is from `git log`; every "Entry n" is a `LEDGER.md`
entry. Text the team must write is marked `> TEAM TO WRITE`; agent classifications the team must
check are marked **TEAM TO CONFIRM**. Work that does not exist yet is marked **NOT DONE YET**.

Stories: **S-1** (maintenance requests, AC-1 to AC-6) and **S-6** (scheduled dues payment,
AC-18 to AC-22).

---

## 1. Deliverable map

| Deliverable | Path(s) / tag | Status | Commit(s) / Entry |
|---|---|---|---|
| 1a M2 follow-up | FINAL.md §3 | not done (team text) | — |
| 1b Scope | FINAL.md §3 | partial (facts drafted) | — |
| 2a Data model and invariants | `docs/backend-design.md` §1–§2 | done | `2883916` (Entry 83) |
| 2b API contract | `docs/backend-design.md` §3–§5 | done; contract-check findings 4 and 5 ask the team to clarify §4 wording (§6 below) | `2883916` (Entry 83); Entry 114 |
| 2b OpenAPI copy | `docs/openapi.json`, `scripts/export_openapi.py` | done; re-exported with `ErrorOut` and per-operation error codes; `--check` exit 0 after re-export | `65ca391` (Entry 105), `25cead2` (Entry 106), `b3f2196` (Entry 114) |
| 2c Spec layer | `app/models.py`, `app/main.py` | done | `b4dae5c` (Entry 95), `4e9d845` (Entry 96); `ErrorOut` added `b3f2196` (Entry 114) |
| 2c Invariant table | FINAL.md §4 | done (this draft) | — |
| Design amendments FA-1 to FA-4 | `docs/design/S-1.md`, `docs/design/S-6.md` | done | `4faeefc` (Entry 82) |
| 3a Architecture | `docs/architecture.md`, `docs/architecture.svg` | done | `9a7dabc` (Entry 84) |
| 3b ADRs | `docs/adr/0001`–`0006` | done | `9a7dabc` (Entry 84); accepted via CD-001 `9713c0d` (Entry 93) |
| 4a Agent setup | `AGENTS.md`, `.claude/agents/contract-checker.md`, `scripts/review_task.sh`, `scripts/contract_check.sh` | partial: AGENTS.md says commands are provisional until the fresh-clone check; `scripts/contract_check.sh` has now been run (5c) | `789a7ad` (Entry 85); Entry 114 |
| 4a Permission rules | `.claude/settings.json` (`Edit(./tests/api/**)` deny) | done | `929b9ec` (Entry 94) |
| 4b API tests | `tests/api/` | done | draft `b434039` (Entry 87); review changes `11372b9`, `3ce3ae3` (Entries 90, 91) |
| 4b Red run | `evidence/final/api-red.txt` | done | `d1575cf` (Entry 92) |
| 4b Lock tag | tag `final-tests-locked` on `929b9ec` | **NOT VERIFIED**: tag still absent at `0f384a5` (`git tag` lists only `m2-green`, `m2-submit`, `m2-tests-locked`). A human must create and push it | `929b9ec` (Entry 94) |
| 4c Plan | `docs/plans/backend-plan.md` | done; committed before the first build commit (`261f09b` precedes `fe5c783`) | `261f09b` (Entry 88) |
| 4d Build tasks 1–12 | `app/`, `scripts/`, `Makefile`, … | done | §5.3 below (Entries 89, 95–105) |
| 4d Task prompts | `prompts/99-…` to `prompts/115-…` | done | Entries 89, 95–105 |
| 4d Reviewer report | `evidence/final/reviewer-task-6.json`, `reviewer-task-7.json`, `reviewer-task-7-rerun.json` | done; 3 minor findings open | Entries 100, 102, 107 |
| 4f Green run | `evidence/final/green.txt` (854 passed) | done (backend only); latest full run since then: **876 passed** (Entry 114, not saved as a file) | `822d64a` (Entry 107); `b3f2196` (Entry 114) |
| 4f Lock check | `evidence/final/lock-check.txt` | done against `929b9ec`; must be re-run against the tag and before v1.0 | `822d64a` (Entry 107) |
| 5 Page scaffold | `web/`, `package.json`, `package-lock.json`, `vite.config.js` | done | `a76e060` (Entry 108) |
| 5 v0 page (localStorage data module) | `web/src/api/data.js`, `web/src/demo.js`, `web/src/panels/` | done | `e61e3f8` (Entry 110) |
| 5a Characterization tests | `tests/characterization/data.characterization.test.js`, `evidence/final/characterization-before.txt` | done (107 passed), committed before `data.js` changed | `7216f99` (Entry 111) |
| 5b Swap + after-run | `web/src/api/data.js`, `evidence/final/characterization-after.txt` | done: 61 passed / 46 differ with a shared database; clean rerun per test (`evidence/final/characterization-after-isolated.txt`): 81 passed / 26 differ, classified (24 intended, 2 one v0 bug kept); **TEAM TO CONFIRM** | `c92c135` (Entry 112); Entry 146 |
| 5c Contract check | `evidence/final/contract-check.md` | done: verdict pass, 5 minor findings, all answered (2 fixed, 3 rejected) | `b3f2196` (Entry 114) |
| 5 Design system and mobile layout | `web/src/styles/`, `web/src/panels/Badge.jsx`, panels | done (not yet checked visually on a phone, Entry 115); `docs/design-system.md` is a patch for a human to apply (`AGENT-104`) | `0f384a5` (Entry 115) |
| 5 Native form controls | `web/src/panels/*.jsx` | done: date and month pickers, a 1–28 day list, a number field; 59 page tests, lines 100% | `b7b2a8c` (Entry 116) |
| 5d End to end | README §4 "Run it", `evidence/final/screens/` | done: five screenshots through the page across an API restart, not yet reviewed by a team member; README §4 (rewritten after `v1.0`, `9ef965e`) covers both stories in the page but has no explicit restart step | `821b61e` (Entry 148); `9ef965e` (Entry 145) |
| 6a Coverage gates | `Makefile` (`--cov-fail-under=80`), `vite.config.js` (`thresholds: { lines: 80 }`) | done: backend 96.32% (`evidence/final/make-test.txt`); page 100% lines (`evidence/final/coverage-frontend.txt`). No separate `coverage-backend.txt` file | `a9b83d3` (Entry 104), `a76e060` (Entry 108), `c92c135` (Entry 112), `b3f2196` (Entry 114) |
| 6b Property test | `tests/test_api_properties.py`, `evidence/final/property-test.txt` | done (1 passed) | `2ed58d7` (Entry 109) |
| 6c Mutation | `pyproject.toml` `[tool.mutmut]`, `evidence/final/mutation-backend.txt` | done: 87.0% killed ÷ tested; triage drafted, **TEAM TO CONFIRM** | `3c7a7ae` (Entry 113) |
| 6d Traceability | FINAL.md §7 | done: end-to-end column filled from the 5d screenshots (2 shown, 4 partly shown, 5 not shown); **TEAM TO CONFIRM** | `821b61e` (Entry 148) |
| 7 Run it / pins / `.env.example` | `README.md`, `requirements.txt`, `requirements-mutation.txt`, `package-lock.json`, `.env.example`, `Makefile` | partial: pins and `.env.example` done; README "Run it" section not written | `fe5c783` (Entry 89), `a9b83d3` (Entry 104) |
| 7 Fresh clone | `evidence/final/fresh-clone.md` | **NOT DONE YET** | — |
| 7 Release | tag `v1.0`, GitHub release | **NOT DONE YET** | — |
| 8 Ledger | `LEDGER.md`, `prompts/` | in progress (Entries 81–115 so far; prompts up to `prompts/125-…`) | — |
| 9 FINAL.md | `FINAL.md` | this draft | — |
| 10 Report | `docs/final-report.pdf` | **NOT DONE YET** | — |
| 11 Slides / video | slides PDF, video link §9 | **NOT DONE YET** | — |

Earlier tags: `m2-tests-locked`, `m2-green`, `m2-submit`.

---

## 2. Team roles

From the repository:

| Person | Role on record | Source |
|---|---|---|
| Gustavo Abreu | Project lead | `README.md:8`; `MILESTONE2.md:49`; CD-001 "Requested by" |
| Kundan Singh | Requirements lead; also quality and test lead since Matthew Belanger left | `README.md:9-10`; `MILESTONE2.md:50`; Entry 94 ("test lead") |
| Sandeep Garg | Architecture lead; decided ADRs 0001–0006 and accepted CD-001 (offline, reported by Gustavo Abreu) | `README.md:10`; `MILESTONE2.md:51`; `docs/adr/*` "Decided by"; `docs/decisions/CD-001-architecture-decisions-for-acceptance.md`; Entry 93 |

Final-milestone facts on record: Gustavo Abreu approved the backend plan (Entry 88) and each build
task plan (Entries 89, 95–105), added the `tests/api/**` deny rule by hand (Entry 94), approved the
page scaffold packages (Entry 108), approved the mutation scope (Entry 113), approved changing one
expected value in `web/src/panels/panels.test.jsx` after contract-check fix 2 (Entry 114), and chose
the design-system approach (Entry 115); Kundan Singh accepted review changes 1 and 2 and decided G-3,
offline, as reported by Gustavo Abreu (Entry 94); Sandeep Garg accepted CD-001 offline, as reported
by Gustavo Abreu (Entry 93). Entries 109–114 record that the human has **not yet reviewed** the
property test, the v0 page, the characterization tests, the 5b classification and the mutation triage.

> TEAM TO WRITE: who led each of: backend design, backend build, connecting the page, the
> test-strength work, the report, and the presentation (handout 9). The ledger records approvals,
> not this split.

---

## 3. Milestone 2 follow-up and scope (Deliverable 1)

### 1a. Follow-up

> TEAM TO WRITE: one to three sentences per item in the instructor's Milestone 2 feedback, or
> "No items." The feedback is not in the repository (`.agentic-sdlc/artifacts/01-requirements.md`
> FM-1a-1, AMB-12).

Carried forward from Milestone 2 (candidates from `.agentic-sdlc/artifacts/01-requirements.md`
FM-1a-2; the team confirms): 2 surviving mutants (a concurrency-policy question and an equivalent
mutant, `docs/audits/mutation-summary.md`); no daily-run CLI; Stripe processor is a placeholder.

> TEAM TO WRITE: what you will do about each carried-forward item.

### 1b. Scope

| Story | ACs | Works today (facts) | Does not work yet |
|---|---|---|---|
| S-1 | AC-1 to AC-6 | All API tests pass (`evidence/final/green.txt`; latest full run 876 passed, Entry 114). Page: `RequestsPanel` calls `submitRequest`, `listRequests`, `getRequest` in `web/src/api/data.js`, which calls the API (`c92c135`) | No failure seen. Through the page (5d, Entry 148): AC-1 shown, AC-6 partly shown, AC-2 to AC-5 not shown (§7 6d) |
| S-6 | AC-18 to AC-22 | All API tests pass, including `POST /payment-runs` (demo mode) and manual payments. Page: `SchedulePanel` (AC-18), `PaymentsPanel`, `ManagerPanel` (`runPayments`, `recordManualPayment`) call the API (`c92c135`, `b3f2196`) | No failure seen. Through the page (5d, Entry 148): AC-19 shown; AC-18, AC-21, AC-22 partly shown; AC-20 not shown (§7 6d) |

How to run (facts on record): `make run` (database, build the page, start the API; page at
`/app/`) and `make demo-data` (load demo data into an empty schema) exist since `a9b83d3`
(Entry 104) and `a92db7e` (Entry 102). Entry 104's risk says `make install`, `make run` and
`make demo-data` had not been run end to end at that point; the loader itself was checked on a fresh
schema (`evidence/final/demo-data.txt`, Entry 102).

Extra stories: none in the repository. > TEAM TO WRITE: confirm, and edit the "what works" sentences.

---

## 4. Invariant table (2c)

Rules from `docs/backend-design.md` §2. "Enforced at" gives the file:line at `0f384a5`. Since
`2ed58d7`, `b3f2196` inserted 19 lines near the top of `app/main.py` (cited lines moved by +19) and
added `ErrorOut` at the end of `app/models.py` (cited lines unchanged); `app/db.py`, `app/access.py`
and `app/payments.py` are unchanged. API tests are in `tests/api/test_spec_layer_api.py` (locked);
other tests named where their file names the INV.

| INV | Rule (short) | Enforced at | Tests that try to break it |
|---|---|---|---|
| INV-1 | Residents see only their own requests | Query `submitted_by = %s` `app/main.py:174`; detail check `app/main.py:185-188`; `access.require_resident` `app/access.py:19` | `test_inv1_resident_sees_only_own_requests_api` |
| INV-2 | Hidden = missing: `404 {"detail":"Not found"}` | `access.NotFound` `app/access.py:6` and handler `app/main.py:130`; `_parse_id` `app/main.py:65`; HTTP-error handler `app/main.py:134` | `test_inv2_hidden_record_same_as_missing_api`; `tests/test_access.py` |
| INV-3 | Only residents create/read requests and schedules | `community_resident` dependency `app/main.py:79-84` → `require_resident`; `app/main.py:186` | `test_inv3_only_residents_create_or_read_requests_and_schedules_api` |
| INV-4 | Category in list; trimmed description 1..MAX chars | `RequestIn` `app/models.py:52-75`; DB CHECK `app/db.py:42` | `test_inv4_category_and_trimmed_description_rules_api`; `tests/test_models.py` |
| INV-5 | New request is `Open`; rejected POST adds nothing | INSERT literal `'Open'` `app/main.py:165` after body validation (`json_body`, `app/main.py:106`); DB CHECK `app/db.py:43` | `test_inv5_new_request_open_and_rejected_post_adds_nothing_api` |
| INV-6 | At most one schedule per unit | `schedules.unit_id UNIQUE` `app/db.py:48`; 409 check `app/main.py:199-204` | `test_inv6_one_schedule_per_unit_api` |
| INV-7 | Method ach/debit/credit; day 1–28; token not blank | `ScheduleIn` `app/models.py:77-105`; DB CHECKs `app/db.py:49-51` | `test_inv7_schedule_value_rules_api`; `tests/test_models.py` |
| INV-8 | Token never in a response | `ScheduleOut` has no `token` `app/models.py:165-166` | `test_inv8_token_never_returned_api`; `tests/test_models.py` |
| INV-9 | At most one `Paid` per unit and month | Partial unique index `app/db.py:67`; unit-row lock `claim_pending_payment` `app/db.py:170,188`; `create_manual_payment` `app/db.py:282,295` | `test_inv9_one_paid_payment_per_unit_month_api`; `tests/test_manual_payment_errors.py`; `tests/test_api_properties.py` |
| INV-10 | Unique idempotency key; each call uses its own | `idempotency_key UNIQUE` `app/db.py:63`; `_charge_pending` `app/payments.py:37-56` | `test_inv10_each_attempt_uses_its_own_idempotency_key_api` |
| INV-11 | Run creates nothing for a `Paid` month | `has_paid_payment` `app/payments.py:83,98`; re-check under lock in `claim_pending_payment` `app/db.py:170` | `test_inv11_run_creates_nothing_for_paid_month_api` |
| INV-12 | Manual payment refused while `Pending` or `Paid` | `create_manual_payment` under unit lock `app/db.py:282-295`; `AlreadyPaid`/`PaymentPending` `app/payments.py:140-142`; 409 mapping `app/main.py:255-261` | `test_inv12_manual_payment_refused_while_pending_or_paid_api`; `tests/test_manual_payment_errors.py` |
| INV-13 | Completed payment never overwritten | `finish_payment … WHERE … status = 'Pending'` `app/db.py:233,245`; run stops on conflict `app/payments.py:52-56` | `test_inv13_completed_payment_never_overwritten_api`; `tests/test_api_properties.py` |
| INV-14 | amount > 0; billing_month `YYYY-MM` 01–12 | DB CHECKs `app/db.py:58-59`; `ManualPaymentIn` `app/models.py:107-119`; `record_manual_payment` `app/payments.py:128-135` | `test_inv14_amount_positive_and_billing_month_format_api`; `tests/test_models.py`; `tests/test_api_properties.py` |
| INV-15 | One API payment run at a time | Advisory try-lock `db.payment_run_lock()` `app/db.py:102-120`; 409 `app/main.py:274-277` | `test_inv15_one_api_run_at_a_time_and_lock_released_api`; `tests/test_run_lock.py` |
| INV-16 | Payments listed only to the unit's resident or a community manager | `require_payment_viewer` `app/access.py:27`; unit filter `app/main.py:223-240` | `test_inv16_payments_listed_only_to_unit_resident_or_manager_api`; `tests/test_access.py` |
| INV-17 | Only a community manager records a manual payment, for its own unit | `community_manager_unit` `app/main.py:95-102` → `require_manager` `app/access.py:46`, `require_unit_in_community` `app/access.py:66` | `test_inv17_manual_payment_only_by_manager_for_own_unit_api`; `tests/test_access.py` |

`tests/test_api_properties.py` (6b, Entry 109) checks INV-9, INV-13 and INV-14 after every request;
it also mentions INV-6, 7, 8, 12, 16, 17 in comments.

---

## 5. Changes to the API tests (4b), the plan (4c), and the build (4d, 4f)

### 5.1 API tests (4b)

| # | Change | Commit | Entry |
|---|---|---|---|
| Draft | `tests/api/` by `test-writer` (97 functions, ~292 cases) | `b434039` | 87 |
| Review change 1 | Positive check after the 404 assertions in six tests on the two new routes, so none passes only because the route is missing | `11372b9` | 90 |
| Review change 2 | Run-lock test fails fast with the first response's status, instead of waiting 10 s and failing vaguely | `3ce3ae3` | 91 |
| Red run | `evidence/final/api-red.txt` at `3ce3ae3`: **113 failed, 179 passed, 1 warning in 644.49 s** | `d1575cf` | 92 |
| Lock | `Edit(./tests/api/**)` deny rule added by hand by Gustavo Abreu | `929b9ec` | 94 |

G-3 decision as recorded (Entry 94): Kundan Singh decided G-3 **yes**: tests of behaviour built in
Milestones 1 and 2 may pass in the red run; only the new endpoints, typed models and new error
codes had to be red. Six open review questions were deferred and the tests locked as written.
The 179 passing cases are AC-1 to AC-6, AC-18's schedule test, existing error codes, Content-Type
on existing routes, INV-1 to INV-7, and the two `test_payment_runs_404_demo_mode_off_api` cases
(Entry 92).

> TEAM TO WRITE (Kundan): one or two sentences on how each change was found during the review
> (recomputing expected values; the agent's records say the decisions were given offline).

### 5.2 Plan changes (4c)

Plan: `docs/plans/backend-plan.md`, made in plan mode, committed `261f09b` (Entry 88), before the
first build commit `fe5c783`. Entry 88 records that the plan was approved without changes in plan
mode. Changes actually recorded later:

| Change | What the plan said | What was done | Entry / commit |
|---|---|---|---|
| A. Task 1 before the lock | Task 1 starts only after `tests/api/` is locked | Gustavo Abreu chose to do task 1 first, since pinning changes no code or test | Entry 89, `fe5c783` |
| B. Two requirements files | `requirements.txt`, `requirements-dev.txt`, `requirements-mutation.txt` | `requirements.txt` + `requirements-mutation.txt` only | Entry 89, `fe5c783` |
| C. `to_invalid` returns a string | (task 2) `to_invalid` | Returns the message string, not an `Invalid` exception, to avoid `models.py` importing `main.py` (circular); task 3 wraps it | Entry 95, `b4dae5c` |
| D. `DuesNotConfigured` via `"NoDues"` | Plan "Changes" item 1 | `db.create_manual_payment` returns `(None, "NoDues")`; `payments.record_manual_payment` raises `DuesNotConfigured` (circular-import reason) | Entry 100, `fbb88ae` |
| E. Task 9 file list widened | Task 9 files: `scripts/` | `app/seed.py` `schema_is_empty()` added; Gustavo chose it because SQL may live only in five `app/` files | Entry 102, `a92db7e` |
| F. Mutation scope narrowed | Phase 7: mutate the backend logic | Mutated `app/payments.py`, `app/access.py`, `app/models.py` only, with a fast test selection; `app/main.py` and `app/db.py` left out (too slow; reasons in `pyproject.toml`); Gustavo Abreu approved the scope | Entry 113, `3c7a7ae` |

> TEAM TO WRITE: pick the change(s) you present as "the change we made to the plan and why"
> (handout 4c asks for at least one, made as a team) and write the reason in your own words.

### 5.3 Build tasks (4d)

| Task | Commit | IDs | Tests added | Full suite after (from the entry) | Entry |
|---|---|---|---|---|---|
| 1 | `fe5c783` | FM-7-2 | none | not run (packages unchanged) | 89 |
| 2 | `b4dae5c` | INV-4, 7, 8, 14 | `tests/test_models.py` (215 cases) | 113 failed, 596 passed (same 113 as red run) | 95 |
| 3 | `4e9d845` | AC-1, AC-2, AC-18; INV-3, 5 | none | 104 failed, 605 passed | 96 |
| 4 | `588d1e5` | S-6 D28, D38 | `tests/test_runtime_settings.py` (36) | 104 failed, 641 passed | 97 |
| 5 | `ac8315d` | INV-2, 16, 17 | `tests/test_access.py` (35) | 104 failed, 676 passed | 98 |
| 6 | `2990697` | AC-19, 20, 22; INV-10, 11, 13, 15 | `tests/test_run_lock.py` (8) | 64 failed, 724 passed | 99 |
| 7 | `fbb88ae` | AC-21; INV-9, 12, 14, 17 | `tests/test_manual_payment_errors.py` (15) | 820 passed, 0 failed (with task 8) | 100 |
| 8 | `2c3f798` | S-1 D13, D17 FA-4 | `tests/test_seed.py` (17) | 820 passed (with task 7) | 101 |
| 9 | `a92db7e` | FM-7-1 | `tests/test_load_demo_data.py` (13) | 833 passed | 102 |
| 10 | `7600c56` | ADR 0005; S-1 FA-1, D21 | `tests/test_static.py` (9) | 841 passed, 1 error (transient connection reset; re-run passed) | 103 |
| 11 | `a9b83d3` | FM-7-1, FM-7-3 | none | `make test`: 842 passed, coverage 96.32% (`evidence/final/make-test.txt`) | 104 |
| 12 | `65ca391` | handout 2b | `tests/test_export_openapi.py` (12) | 854 passed (the green run) | 105 |

After the build: `2ed58d7` added `tests/test_api_properties.py` (1 test, Entry 109) and `b3f2196`
added `tests/test_openapi_errors.py` (21 tests, Entry 114); full run at `b3f2196`: **876 passed,
0 failed, 1 warning in 867.93 s** (Entry 114).

### 5.4 Reviewer runs (4d)

| Run | File | Verdict | Findings | Status |
|---|---|---|---|---|
| Task 6 (`ac8315d..2990697`) | `evidence/final/reviewer-task-6.json` | pass | minor, `app/db.py:116` (INV-15): an unlock error after a failed run hides the run's error | open (Entries 100, 107) |
| Task 7, first | `evidence/final/reviewer-task-7.json` | fail (interrupted before reviewing) | none | — |
| Task 7, re-run | `evidence/final/reviewer-task-7-rerun.json` | pass | minor, `app/db.py:158` (INV-9): `create_pending_payment` unused and lacks unit-row lock; minor, `app/db.py:299` (AC-21): no-dues check before Paid/Pending, D37 lists the other order | open (Entries 102, 107) |

Line numbers are those in the reviewed commit (`app/db.py` is unchanged since). > TEAM TO WRITE:
decision on each open finding.

### 5.5 Green and lock check (4f)

- `evidence/final/green.txt`: `python -m pytest -v` on the code of `65ca391`: **854 passed,
  1 warning in 958.92 s** (Entry 107, commit `822d64a`). This file remains the 4f evidence.
- Latest backend full run: **876 passed, 0 failed, 1 warning in 867.93 s** at `b3f2196`
  (Entry 114; includes the property test and `tests/test_openapi_errors.py`). It is recorded in the
  ledger only, not as a raw output file. Entry 114 says it supersedes `green.txt` as the latest
  backend result.
- `evidence/final/lock-check.txt`: `git diff --stat 929b9ec HEAD -- tests/api tests/acceptance`
  printed nothing (tag absent, so the lock commit was used). `git show --stat` of every commit from
  `e61e3f8` to `0f384a5` lists no file under `tests/api/` or `tests/acceptance/`.
- **NOT DONE YET:** the check against the real `final-tests-locked` tag, and again before `v1.0`.

---

## 6. Page: characterization (5a, 5b) and contract check (5c); end to end (5d)

Page history: scaffold `a76e060` (Entry 108); v0 page on a localStorage data module `e61e3f8`
(Entry 110); characterization `7216f99` (Entry 111); swap to the API `c92c135` (Entry 112);
contract-check fixes `b3f2196` (Entry 114); design system and mobile layout `0f384a5` (Entry 115).

### 5a. Characterization tests (`7216f99`, Entry 111)

- `tests/characterization/data.characterization.test.js`: 107 tests, one `describe` per exported
  function of `web/src/api/data.js` (normal input, empty data, bad input), written by `test-writer`
  by running the v0 module. Committed before any change to `data.js`.
- `evidence/final/characterization-before.txt`: **107 passed** (`npm run test:characterization`).
- Suspected bugs were pinned, not fixed, and marked `// NOTE (5a)`. Entry 111 counts **22 distinct
  notes**. The test file has 26 `NOTE (5a)` comments (plus one in the header); grouped by test they
  give the 24 rows below. The rows are as written in the file; "After 5b" points to the row of the
  5b table (§6 5b) where that test differs, or says it did not differ.

| # | Test file line | Suspected bug (v0) | After 5b |
|---|---|---|---|
| 1 | 110 | User id `' '` becomes user 0 instead of "no user" | no difference |
| 2 | 118 | User id `true` becomes user 1 (R1); the contract answers 401 "Unknown user" | no difference |
| 3 | 126 | User ids `' 1 '` and `'1e0'` become user 1 | no difference |
| 4 | 150 | `resetStore` and `setCurrentUser` are synchronous; every other export is async | no difference |
| 5 | 182 | A corrupt store makes every call reject with a `SyntaxError` instead of answering `{ok: false, ...}` | 5b row 26 (intended) |
| 6 | 282, 433 | Non-canonical id `'01'` accepted (contract: path id `^[1-9][0-9]*$`, else 404) | 5b rows 14, 43 (v0 bug fixed) |
| 7 | 302, 561 | A `null` body throws a `TypeError` instead of 422 "Invalid request body" | 5b rows 1, 44 (v0 bug fixed) |
| 8 | 332 | Description length counted in UTF-16 units: 1001 emoji refused as too long | 5b row 46 (v0 bug fixed) |
| 9 | 355 | Description checked before category; contract §5 says field order (category first) | no difference: the API gave the same answer. **TEAM TO CONFIRM** against `docs/backend-design.md` §5 (not in Entry 111's list) |
| 10 | 484 | Schedules have no `created_at` | 5b row 8 (intended) |
| 11 | 498 | One id counter for requests, schedules and payments | 5b row 7 (intended) |
| 12 | 757 | ACH schedules are not counted in charged / failed / skipped | 5b row 35 (v0 gap fixed) |
| 13 | 759 | No Pending state: v0 writes Paid or Failed at once | 5b row 35 (v0 gap fixed) |
| 14 | 801 | No `failed_on`, `processor_id` or idempotency key; nothing enforces INV-10 | 5b row 40 (intended) |
| 15 | 813 | No retry after `RETRY_DELAY_DAYS`, no `MAX_PAYMENT_ATTEMPTS` (AC-22 missing) | 5b row 33 (v0 gap fixed) |
| 16 | 867 | Dues hard-coded in `data.js`; communities without dues silently skipped | no difference |
| 17 | 877 | A run covers every community (M2 charges MR) | 5b row 29 (intended) |
| 18 | 933 | `2026-02-30` accepted as a date | 5b row 34 (v0 bug fixed) |
| 19 | 946 | `2026-13-15` accepted; stores billing month `2026-13` (breaks INV-14) | 5b row 38 (v0 bug fixed) |
| 20 | 961 | `2026-03-00` accepted as a date | 5b row 36 (v0 bug fixed) |
| 21 | 968 | Without `today`, the run uses the browser's UTC date (not repeatable) | 5b row 42 (intended) |
| 22 | 991 | Without `today`, the month comes from the UTC date, not the local date | 5b row 41 (intended) |
| 23 | 1059 | A manual payment after a Failed attempt is also attempt 1 | 5b row 24 (**Check**) |
| 24 | 1062 | Never 409 "Scheduled payment is pending" (OQ5), because there is no Pending state | 5b row 24 (**Check**) |

> TEAM TO WRITE: which of these you count as bugs (handout 5a asks to "note bugs"), and confirm
> row 9.

### 5b. Swap to the API (`c92c135`, Entry 112)

- `web/src/api/data.js` now calls the API with `fetch` and `X-User-Id`, same function names and
  signatures as v0. Shape change recorded in Entry 112 and prompt 122: `resetStore` is a no-op
  (data now lives on the server, S-1 D12). The component tests run against a test-only fake API
  (`web/src/test/fakeApi.js`), which simplifies the backend (every charge Paid at once; no Pending,
  decline, retry or run lock).
- `evidence/final/characterization-after.txt`: first rerun against a live demo backend (uvicorn on
  port 8010, `PROCESSOR=fake`, `DEMO_MODE=true`): **61 passed, 46 differ** of 107. This run is
  **not a fair comparison**: all 107 tests shared one database with no reset between them
  (`resetStore` is a no-op since the swap), so most tests failed in setup on rows left by earlier
  tests (409 "Schedule already exists", extra rows in lists). The first classification of these
  46 (Entry 112, prompt 122 §3) was made from test names, not from the failure output, and is
  replaced by the one below.
- `evidence/final/characterization-after-isolated.txt`: rerun with a clean database for every test
  (Entry 146). `scripts/characterization_isolated.py` starts the same backend on a dedicated
  schema; before each test it drops and recreates that schema and seeds only what v0's demo store
  held (the demo people, communities, units and Mountain Ridge dues, ids as in `web/src/demo.js`),
  then runs that test alone and checks that exactly one test ran. No test and no application file
  changed. Result: **81 passed, 26 differ** of 107. All 26 were among the 46; no test that passed
  in the first rerun fails here. The other 20 differences, including 8 of the 9 rows marked Check,
  were data left by earlier tests.

Classification of the 26 differences, from the failure output of the isolated run:

| Classification | Count | Characterization tests that differ | Reason |
|---|---|---|---|
| Intended: data now lives on the server | 8 | resetStore × 3 (removes stored data; restarts ids; a corrupt store rejects); createSchedule "the schedule has no created_at field", "the token is stored as given, not trimmed", "requests, schedules and payments share one id counter"; runPayments "payments carry no failed_on, processor_id or idempotency_key", "without today, the month comes from the UTC date" | These tests read v0's `localStorage` store, which no longer exists (S-1 D12); ids are per table on the server |
| Intended: a v0 bug fixed by the contract | 7 | submitRequest and getRequest `'01'` id → 404; submitRequest 1001 emoji → 201; runPayments `2026-02-30`, `2026-13-15`, `2026-03-00` → 422 "Invalid date"; runPayments non-string `today` → 422 "Invalid request body" | Ids must match `^[1-9][0-9]*$` (`docs/backend-design.md` §4); the description limit counts code points (`MAX_DESCRIPTION_CHARS` = 2000); calendar dates are checked; a non-string `today` is a shape error (§5 step 4) |
| Intended: S-6 D25 (due only after the schedule's creation date) | 9 | runPayments "charges card schedules due by today…", "a second run counts the Paid unit as skipped…", "a schedule whose day has not come yet…", "a new month is charged again", "a manager of any community runs payments for every community", "a manual payment for the month makes the run count the unit as skipped", "without today, the run uses the real clock"; recordManualPayment "a month already Paid by a run → 409", "after a Failed scheduled payment, a manual payment is allowed…" | The tests create schedules on the day they run and then run a month in the past (or fake only the browser's clock); D25 charges a schedule only on a date strictly after its `created_at` date, so nothing is charged. v0 had no D25 check (Entry 110). The two recordManualPayment tests follow from that: no scheduled payment exists |
| Bug kept from v0 | 2 | submitRequest and createSchedule "a null body rejects with a TypeError" | `web/src/api/data.js` (lines 52 and 64) destructures `null` and throws synchronously instead of returning a rejected promise; the contract answers a non-object body with 422 "Invalid request body". Low impact: the page never passes `null`. Not fixed |
| Total | 26 | | |

No difference shows the API breaking the contract. Limits:

- The 9 D25 tests no longer reach what they were written to check (outcome counting D16, no retry
  of a Failed charge D17, runs started by a manager of any community, a manually paid month being
  skipped, the attempt number of a manual payment). The characterization rerun says nothing about
  those behaviours; the backend tests do, and the mapping has not been checked here.
- Corrections to the first classification: a `null` body is **not** answered with 422 (the v0
  `TypeError` remains); Check row 24 is the D25 consequence, not leftover data; "only the current
  month is charged" (a "v0 gap fixed" row) passes in the isolated run.
- The isolated run used the project database in Docker on host port 5433, because a local
  PostgreSQL 18 held port 5432.

> TEAM TO CONFIRM: the classification of the 26 differences above, and whether the `null`-body
> bug is fixed or accepted. Delete this note once a team member has reviewed it, and name them in
> Entry 146's review field.

### 5c. Contract check (`b3f2196`, Entry 114)

`scripts/contract_check.sh` (headless `contract-checker` subagent) at `c92c135`:
`evidence/final/contract-check.md`, **verdict pass, five minor findings**. Answers from
`prompts/124-FINAL-5c-Contract-Check.md` §2:

| # | Finding | Answer | SHA / reason |
|---|---|---|---|
| 1 | `web/src/demo.js` hard-codes `REQUEST_CATEGORIES`, which backend-design §6 says must not be copied | **Rejected** | No §4 route returns the categories; adding one changes the contract (team decision). The server still enforces INV-4 (422 "Unknown category"), and the page shows it. Accepted demo limitation |
| 2 | `SchedulePanel` treated every error from `GET .../payment-schedules/mine` as "no schedule" | **Fixed** | `b3f2196`: 404 (S-6 D22) still shows the form; any other error shows its `detail`. Tests `web/src/panels/schedule-errors.test.jsx` (3); one expected value in `panels.test.jsx` changed with Gustavo Abreu's approval (two alerts instead of one) |
| 3 | `docs/openapi.json` had FastAPI's 422 schema (`detail` a list), no 401/404/409 responses, `month` optional and nullable | **Fixed** | `b3f2196`: `ErrorOut {detail: string}`; every operation lists exactly its §4 error codes; `month` required with the D9 pattern; runtime unchanged. Tests `tests/test_openapi_errors.py` (21; 19 fail before the fix); `docs/openapi.json` re-exported |
| 4 | `/docs`, `/redoc`, `/openapi.json` served but not listed in §4 | **Rejected for the code** | `/openapi.json` is the document §7 publishes and the locked spec-layer tests read. **Team to clarify `docs/backend-design.md`**: add the documentation routes to §4 (contract change, design doc first) |
| 5 | §4's "through `/app/` in production" wording vs. the API at the root | **Rejected (false positive)** | The page is served from `/app/` and calls the API at the root of the same origin. **Team to clarify `docs/backend-design.md`**: reword that sentence |

Checks after the fixes (Entry 114): page `npm run coverage` 59 passed, lines 100% (119/119); full
`python -m pytest` 876 passed; `scripts/export_openapi.py --check` exit 0.

> TEAM TO WRITE: the change to `docs/backend-design.md` §4 for findings 4 and 5 (or a decision
> not to change it).

### 5d. End to end

**Screenshots done; not yet reviewed by a team member.** Five screenshots in
`evidence/final/screens/` (`821b61e`, Entry 148), taken by the agent through the page at
`http://localhost:8000/app/` against the API and the Docker database, with the demo data in a
fresh schema, the fake processor and demo mode:

| Screenshot | What it shows |
|---|---|
| `01-start.png` | The page before a user is chosen |
| `02-R1-request-submitted.png` | R1 submits request #3; it is listed Open with today's date |
| `03-M1-status-run-manual-payment.png` | M1 moves #3 to In progress; a demo run dated 2027-01-05 reports "Charged 1, failed 1, skipped 0" (unit 12 Paid, unit 20 declined and Failed, unit 14 ACH not charged); M1 records a manual payment for unit 14 |
| `04-after-restart-R1.png` | After the API was stopped and started again: R1 still sees #3 In progress and the unit 12 payment |
| `05-after-restart-M1.png` | After the restart: M1 still sees the three requests and the three payments |

Which ACs these show is in §7 6d (AC-1 and AC-19 shown; AC-6, AC-18, AC-21 and AC-22 partly shown;
AC-2 to AC-5 and AC-20 not shown). Limits (Entry 148): the page was built with `npm run build` and
the API started with `uvicorn`, not with `make run`; only the API process was restarted, not the
database container; the driver script is not in the repository.

README: at `v1.0`, "Try the story" was still the Milestone 2 S-6 text (last changed `a030c4b`).
Since then README §4 "Run it" (`9ef965e`, Entry 145) walks through both stories in the page (R1
submits and looks up requests; M1 moves requests, records a manual payment and starts a demo run)
and says the data stays in the Docker volume between runs; it has no explicit restart step.

Facts the team can build on:

- `make run` and `make demo-data` exist (`a9b83d3`, Entry 104; loader `a92db7e`, Entry 102). Entry
  104 records that `make run` and `make demo-data` had not been run end to end yet.
- Design system and mobile layout committed in `0f384a5` (Entry 115): own tokens and plain CSS, no
  new dependency; 24 text colour pairs meet WCAG AA by computed contrast (6.37:1 to 17.85:1);
  `npm run coverage` 59 passed, lines 100% (121/121). Not yet looked at on a phone or screen reader,
  and no accessibility audit tool was run (Entry 115 risk). `docs/design-system.md` is prepared as
  `agent-patches/AGENT-104-FINAL-docs-design-system.patch` for a human to apply.
- Native form controls for the panels (`b7b2a8c`, Entry 116): a date picker for the run date, month
  pickers for both months, a 1–28 day list (S-6 D1) and a number field for the request id. Three
  page tests the controls made impossible to enter were replaced by tests of the new guarantees;
  the server rules stay tested in the backend and API tests (Entry 116).

---

## 7. Test strength: coverage (6a), property test (6b), mutation score (6c) and traceability (6d)

### 6a Coverage

| Side | Gate | Result | Evidence | Entry / commit |
|---|---|---|---|---|
| Backend | `--cov-fail-under=80` (`Makefile`) | **96.32%** total (branch coverage on), 842 passed | `evidence/final/make-test.txt` (at `a9b83d3`; the page was not yet built, so `make test` skipped the page tests) | Entry 104, `a9b83d3` |
| Page | `thresholds: { lines: 80 }` (`vite.config.js`) | **100% lines** (119/119), statements 100%, branches 93.82%, functions 100%; 59 passed | `evidence/final/coverage-frontend.txt` (updated in `b3f2196`) | Entry 114, `b3f2196` |

After `0f384a5`, Entry 115 reports lines 100% (121/121), branches 93.82%, 59 passed; the evidence
file was not re-saved in that commit.

### 6b Property test

`tests/test_api_properties.py` (`2ed58d7`, Entry 109), written by `test-writer`: Hypothesis draws
1 to 15 API requests per example on a fresh schema and after every request checks no 500, the error
shape `{"detail": <str>}`, exact status and message where the contract fixes them, and INV-9,
INV-13, INV-14 through the API. `max_examples=25`, `derandomize=True`. Evidence
`evidence/final/property-test.txt`: **1 passed, 1 warning in 24.37 s**. Entry 109 risk: with
`derandomize=True` the same 25 examples run every time.

### 6c Mutation score (`3c7a7ae`, Entry 113)

mutmut 3.10.0 on the code at `c92c135`. Mutated: `app/payments.py`, `app/access.py`,
`app/models.py`. Tests run: `tests/test_models.py`, `tests/test_access.py`,
`tests/test_manual_payment_errors.py`, `tests/test_s6_payments.py`, `tests/acceptance`. Reasons for
every module left out are in `pyproject.toml` (`app/main.py` and `app/db.py` not mutated: too slow;
`db.py` was mutated in Milestone 2). Separate test database `communityconnect_test_mut`.
Evidence: `evidence/final/mutation-backend.txt`.

| Measure | Value |
|---|---|
| Mutants | 384 |
| Killed | 334 |
| Timed out | 27 |
| Survived | 23 |
| No tests | 0 |
| **Score, killed ÷ tested** | 334 / 384 = **87.0%** |
| Detected, (killed + timeout) ÷ tested | 361 / 384 = **94.0%** |

Survivor triage (10 rows covering all 23 survivors; agent's reading from
`prompts/123-FINAL-6c-Mutation-Run.md` §3, **TEAM TO CONFIRM**; Gustavo Abreu has not reviewed it,
Entry 113). No test was added to kill any survivor yet.

| # | Mutant(s) | Change | Verdict | Why / what would kill it |
|---|---|---|---|---|
| 1 | `x_run_due_payments__mutmut_24`, `_71`, `_115`, `_155` (4) | `continue` → `break` in the replay and schedule loops | Test gap | Tests have one Pending payment or one due unit per run; a two-unit run where the first is skipped would kill them |
| 2 | `x_run_due_payments__mutmut_84`, `_150`; `x__count_outcome__mutmut_14` (3) | `counts[...] += 1` → `= 1` | Test gap | No test counts 2 or more in one bucket in one run |
| 3 | `x_run_due_payments__mutmut_28`, `_29`, `_30`, `_77` (4) | ACH skip in the D26 replay changed, or `continue` → `break` | Test gap | No test replays a Pending payment whose method is `ach` (D34: such a payment can only be made by hand) |
| 4 | `x__charge_pending__mutmut_28` | `processor_id` saved as `None` | Test gap | No test reads the stored `processor_id` (D20); `PaymentOut` does not return it |
| 5 | `x_run_due_payments__mutmut_109` | `attempt < MAX_PAYMENT_ATTEMPTS` → `<=` | Probably equivalent | `db.claim_pending_payment` re-checks the attempt limit under the unit lock (Entry 54, D35); to be confirmed |
| 6 | `x_run_due_payments__mutmut_100` | Retry condition changed | Check | Same area as row 5; read the diff (`mutmut show app.payments.x_run_due_payments__mutmut_100`) |
| 7 | `x__charge_pending__mutmut_38`, `_39`, `_40` (3) | `"Unchanged"` return value renamed | Equivalent | The caller only distinguishes Paid and Failed |
| 8 | `x__timestamp__mutmut_2`, `_3`, `_4` (3) | `created_at` format string changed | Test gap | No test of `payments.py` in the selection compares `created_at` with the clock; `tests/api` does, but is not in the selection |
| 9 | `x__charge_pending__mutmut_13` | `ValueError` message becomes `None` | Equivalent for behaviour | Tests check that the run stops (D31), not the message text |
| 10 | `x_require_member__mutmut_7` | SQL keywords in lower case | Equivalent | SQL keywords are case-insensitive |

Totals by verdict: 13 test gap, 1 probably equivalent, 1 check, 8 equivalent or
behaviour-equivalent (Entry 113). Entry 113 risks: the score says nothing about the routes
(`app/main.py` not mutated); timeouts were counted as detected.

> TEAM TO WRITE: what the score says (and whether to close the test gaps before v1.0).

### 6d Traceability matrix

Evidence IDs from `docs/requirements/traceability.md`. "API pass" is the commit after which the
API test passes (from `evidence/final/api-red.txt` and Entries 92, 99, 100). "Page" lists the
commits that connect the AC's flow on the page: `e61e3f8` (v0 panels, Entry 110), `c92c135`
(`data.js` calls the API, Entry 112), `b3f2196` (schedule errors shown, Entry 114), `0f384a5`
(design system, Entry 115). "End to end" is the run through the page, across an API restart, in
`evidence/final/screens/` (5d, Entry 148, commit `821b61e`): **Shown** when a screenshot shows the
AC's Then clause, **Partly shown** when it shows part of it (the missing part is named), and Not
shown otherwise. Not reviewed by a team member yet.

| Evidence | Story | AC | Acceptance test | API test(s) (`tests/api/`) | Story code (M1/M2) | API pass | Page | End to end |
|---|---|---|---|---|---|---|---|---|
| E-1, E-2, E-12 | S-1 | AC-1 | `tests/test_s1_requests.py::test_ac1_resident_submits_request_shown_as_open` | `test_s1_api.py::test_ac1_resident_submits_request_shown_as_open_api`, `::test_ac1_new_request_listed_first_api` | `fa7b712` | passed in red run | `e61e3f8`, `c92c135`, `0f384a5` (`RequestsPanel`) | **Shown**: `screens/02` (R1 submits a request; listed Open with today's date). The run used Electrical, "Hallway light flickers…", not the AC's Plumbing example |
| E-1, E-12 | S-1 | AC-2 | `tests/test_s1_requests.py::test_ac2_blank_description_rejected_and_list_unchanged` | `test_s1_api.py::test_ac2_blank_description_rejected_and_list_unchanged_api` | `7c5bf42` | passed in red run | `e61e3f8`, `c92c135`, `0f384a5` (`RequestsPanel`) | Not shown |
| E-1, E-12 | S-1 | AC-3 | `tests/test_s1_requests.py::test_ac3_other_community_resident_does_not_see_request` | `test_s1_api.py::test_ac3_other_community_resident_does_not_see_request_api` | `5fdd3a0` | passed in red run | `e61e3f8`, `c92c135`, `0f384a5` (`RequestsPanel`) | Not shown (no Pine Hollow resident was used) |
| E-1, E-12 | S-1 | AC-4 | `tests/test_s1_requests.py::test_ac4_other_community_direct_id_returns_not_found` | `test_s1_api.py::test_ac4_other_community_direct_id_returns_not_found_api` | `0bbd3fc` | passed in red run | `e61e3f8`, `c92c135`, `0f384a5` (`RequestsPanel`, `getRequest`) | Not shown |
| E-1, E-12 | S-1 | AC-5 | `tests/test_s1_requests.py::test_ac5_neighbor_in_same_community_does_not_see_request` | `test_s1_api.py::test_ac5_neighbor_in_same_community_does_not_see_request_api` | `229f127` | passed in red run | `e61e3f8`, `c92c135`, `0f384a5` (`RequestsPanel`) | Not shown (R3 was not used) |
| E-2, E-12 | S-1 | AC-6 | `tests/test_s1_requests.py::test_ac6_resident_sees_in_progress_status` | `test_s1_api.py::test_ac6_resident_sees_in_progress_status_api` | passed after S-1 task 4 `0bbd3fc`; task 6 `ac93726` changed no code (Entry 28); demo needs `2c3f798` | passed in red run | `e61e3f8`, `c92c135`, `0f384a5` (`RequestsPanel` shows status) | **Partly shown**: `screens/04` (after the restart, R1's list shows request #3 In progress); not through "Look up" |
| E-21 | S-6 | AC-18 | `tests/acceptance/test_s6_acceptance.py::test_ac18_schedule_shown_on_payments_page` | `test_s6_api.py::test_ac18_ach_schedule_shown_by_mine_api`, `::test_ac18_ach_schedule_not_charged_by_run_api` | `6b1317f` | `2990697` (task 6) | `e61e3f8`, `c92c135`, `b3f2196`, `0f384a5` (`SchedulePanel`) | **Partly shown**: `screens/02`, `04` show R1's schedule ("day 5 of each month, debit"); the AC's ACH schedule was not shown through the page |
| E-21 | S-6 | AC-19 | `…::test_ac19_due_day_charges_exactly_once` | `test_s6_api.py::test_ac19_due_day_charges_exactly_once_api`, `::test_ac19_not_charged_before_due_day_api`, `::test_ac19_run_without_today_uses_clock_date_api` | `ce8671e` | `2990697` | `e61e3f8`, `c92c135`, `0f384a5` (`ManagerPanel` run, `PaymentsPanel`) | **Shown**: `screens/03`–`05` (run dated 2027-01-05: unit 12 debit, one payment, Paid, $185.00, attempt 1; R1 sees it after the restart) |
| E-9 | S-6 | AC-20 | `…::test_ac20_restart_mid_run_keeps_one_payment` | `test_s6_api.py::test_ac20_restart_after_charge_keeps_one_payment_api` | `caa65a8` | `2990697` | `e61e3f8`, `c92c135`, `0f384a5` (`ManagerPanel` run, `PaymentsPanel`) | Not shown (the backend was restarted after the run, not during it); `screens/04`, `05` show the data survives an API restart |
| E-9 | S-6 | AC-21 | `…::test_ac21_manual_payment_prevents_scheduled_charge` | `test_s6_api.py::test_ac21_manual_payment_prevents_scheduled_charge_api` | `456802f` | `fbb88ae` (task 7) | `e61e3f8`, `c92c135`, `0f384a5` (`ManagerPanel` manual payment) | **Partly shown**: `screens/03` (M1 records a manual payment for unit 14, Paid); recorded after the run, not before it, so "no scheduled charge is made" is not shown |
| E-21 | S-6 | AC-22 | `…::test_ac22_declined_charge_retried_after_delay` | `test_s6_api.py::test_ac22_declined_charge_retried_after_delay_api`, `::test_ac22_retry_after_delay_can_succeed_api` | `719aecc` | `2990697` | `e61e3f8`, `c92c135`, `0f384a5` (`ManagerPanel` run, `PaymentsPanel`); v0 had no retry, the API does (5b row 33) | **Partly shown**: `screens/03`, `05` (unit 20's declined charge is Failed, attempt 1); the retry after RETRY_DELAY_DAYS is not shown |

Notes: the S-1 AC tests are in `tests/test_s1_requests.py`, not in `tests/acceptance/`, so the 4f
lock check covers only S-6 acceptance tests and `tests/api/` (FM-4f-1). The "Page" column records
which commits touch the page code for that flow; it is not evidence that the flow works end to end
(the page tests run against a fake API, Entry 112).

---

## 8. Three review catches (Deliverable 8)

Candidates on record (facts only; the team chooses three and writes the narrative):

| # | Entry | What the AI produced | What was caught (as recorded) | Commit |
|---|---|---|---|---|
| C1 | 90 | `test-writer`'s `tests/api/` draft (Entry 87) | Seven 404 cases on the two new routes would pass before the build only because the routes did not exist | `11372b9` |
| C2 | 91 | Same draft's run-lock test | With the route missing it waited 10 s and failed with a vague message, hiding the reason | `3ce3ae3` |
| C3 | 100, 107 | Task 6 code (`app/db.py` run lock) | `reviewer` finding `app/db.py:116`: unlock error after a failed run hides the run's error (open) | `2990697` |
| C4 | 102, 107 | Task 7 code | `reviewer` findings `app/db.py:158` (unused `create_pending_payment` without unit lock, INV-9) and `app/db.py:299` (check order vs D37) (open) | `fbb88ae` |
| C5 | 108 | Page scaffold after `npm install` | `node_modules` repeatedly lacked `@rolldown/binding-darwin-x64`, so Vite and Vitest could not start ("Cannot find native binding", npm/cli#4828); the agent checked the lockfile and npm configuration and, with explicit authorization, installed the one binding with `--no-save`; that install's `EBADENGINE` warning led to narrowing `engines.node` to `^22.22.2 \|\| ^24.15.0 \|\| >=26.0.0` before commit | `a76e060` |
| C6 | 95 | Plan's `to_invalid` design | Would need `models.py` to import `main.py` (circular); changed to return a string | `b4dae5c` |
| C7 | 45, 51 | M2 S-6 code for AC-18 to AC-21 | AGENT-03 retrospective audit (25 findings, `c639e82`); F-02: a run could charge a month that already had a `Paid` row; fixed with `has_paid_payment` guard and six regression tests | `d575033` (as recorded in Entry 51) |
| C8 | 76 | M2 headless `reviewer` | Two outdated comments at `app/payments.py:81, 92` still calling ACH settlement open after OQ2 was settled; corrected by hand | see Entry 76 |
| C9 | 114 | The page's `SchedulePanel` (main agent, `e61e3f8`/`c92c135`) | `contract-checker` finding 2: every error from `GET .../payment-schedules/mine` (401, 500, network failure) was shown as "no schedule", so the create form appeared and a later create gave 409. Fixed: only 404 shows the form, other errors show `detail`; the fix broke one committed page test, the agent stopped and asked, and Gustavo Abreu approved changing that expected value | `b3f2196` |
| C10 | 110 | Main agent writing the v0 page | The agent copied the page files straight into `web/`, bypassing the patch workflow; it put the tree back and applied the same files as a patch (`AGENT-88`) | `e61e3f8` |

> TEAM TO WRITE: choose three. For each: entry number, what the AI produced, what you caught,
> how you caught it, and what would have happened if you had not. Mark the one shown in the talk.

---

## 9. Backup demo recording (11b)

> TEAM TO WRITE: link to the 3–6 minute backup video of the full demo.

---

## Remaining TEAM TO WRITE / TEAM TO CONFIRM items

| Where | Item |
|---|---|
| §2 | Who led each area (handout 9) |
| §3 1a | Response to each Milestone 2 feedback item; plan for each carried-forward item |
| §3 1b | Confirm scope and "what works" sentences |
| §5.1 | How each API-test review change was found (Kundan) |
| §5.2 | The plan change(s) to present, in the team's words |
| §5.4 | Decision on each of the 3 open reviewer findings |
| §6 5a | Which notes are bugs; confirm row 9 (field order) |
| §6 5b | Confirm the classification of the 26 differences from the clean rerun (Entry 146); fix or accept the `null`-body bug |
| §6 5c | Change (or not) `docs/backend-design.md` §4 for findings 4 and 5 |
| §6 5d | Review the screenshots (Entry 148); decide whether README §4 needs an explicit restart step; decide whether to capture the ACs not shown (§7 6d) |
| §7 6c | Confirm the survivor triage; what the score says |
| §7 6d | Confirm the end-to-end column; decide whether to capture the ACs marked Partly shown or Not shown |
| §8 | Choose three catches and write them |
| §9 | Backup video link |
| §1 | Human actions: create and push `final-tests-locked`; re-run the lock check against it; fresh-clone check; README "Run it"; `v1.0` release; report; slides |
