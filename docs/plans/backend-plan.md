# Backend plan: CommunityConnect final milestone (handout 4c)

**Status:** drafted by Claude Code in plan mode on 2026-12-07, before any build edit, and approved
by Gustavo Abreu (project lead) in plan mode. It still needs the team's correction pass: at least
one change, with its reason, goes into FINAL.md (handout 4c). It is committed before the first
build commit (SEQ-3).

## Context

**Done so far:**
- `docs/backend-design.md` (the contract);
- ADRs 0001–0006;
- AGENTS.md and the contract-checker;
- the CD-001 proposal;
- the API tests in `tests/api/` (FINAL-07, `b434039`, not yet locked).

**Handout 4c** asks for a plan before any build: a How section (files, data shapes, schema, how the
page calls the API) and numbered tasks, each naming the AC or INV IDs it makes pass.

**Expected starting state:** before the build, most of `tests/api/` fails. The tests that fail are
the ones for the two new routes, the typed models and OpenAPI, the 500 handler and INV-8 to INV-17.
Each task below turns a named group of them green, without changing a test.

**Sources:**
- `docs/backend-design.md` §1–§7;
- S-1 D6, D7, D13, D15, D17, D21 (FA-1 to FA-4);
- S-6 D16, D27, D28, D31, D32, D36–D38;
- `docs/decisions/CD-001-architecture-decisions-for-acceptance.md`.

**Gate:** tasks 4, 5 and 6 build CD-1 option A. If Sandeep picks B or C, the design doc and the
contract change first, and then those tasks are re-planned.

## How

### Files

| File | Change | Task |
|---|---|---|
| `app/models.py` (new) | Request models `RequestIn`, `ScheduleIn`, `ManualPaymentIn`, `PaymentRunIn`; response models `RequestOut`, `ScheduleOut` (no `token`), `PaymentOut`, `RunResultOut`; `to_invalid(ValidationError) -> Invalid` | 2 |
| `app/main.py` | Body validated in a dependency placed after the membership dependency; `response_model` on every route; a 500 handler; the two new routes; `/app` static mount; the processor chosen only in `__getattr__` | 3, 4, 6, 7, 10 |
| `app/access.py` | `require_manager(conn, user, cid)`, `require_any_manager(conn, user)`, `require_unit_in_community(conn, uid, cid)`; all raise `NotFound` | 5 |
| `app/db.py` | `payment_run_lock()` context manager (`pg_try_advisory_lock` on its own connection, fixed key constant, unlocked in `finally`); `create_manual_payment` returns `(None, "NoDues")` instead of raising | 6, 7 |
| `app/payments.py` | `DuesNotConfigured(ValueError)`; `record_manual_payment` raises it on `"NoDues"` | 7 |
| `app/settings.py` | `PROCESSOR`, `FAKE_DECLINED_TOKENS`, `DEMO_MODE` read from the environment (D38) | 4 |
| `app/processor.py` | `configure_from_settings()`: `fake` → `FakeProcessor(FAKE_DECLINED_TOKENS)`, `stripe_test` → `StripeTestProcessor`, anything else → `ValueError` at start | 4 |
| `app/seed.py` | `set_request_status(request_id, status)` (S-1 D17 FA-4) | 8 |
| `scripts/load_demo_data.py`, `scripts/export_openapi.py` (new) | Demo loader and OpenAPI export | 9, 12 |
| `Makefile`, `.env.example` (new), `docker-compose.yml` | `make install/run/test/demo-data`; the host port comes from `${COMMUNITYCONNECT_DB_PORT:-5432}` | 11 |
| `requirements*.txt` | Pinned versions, applied by a human (AGENTS.md) | 1 |

**Not changed:** `tests/acceptance/`, `tests/conftest.py`, `tests/api/` (locked by then), `docs/`,
`pytest.ini`.

### Data shapes (`app/models.py`)

- **Request models** use strict types (`StrictStr`, `StrictInt`, so `true` is not a day) and
  `extra="ignore"`.
- **Value rules** are `field_validator`s that raise `PydanticCustomError("cc_value", <message>)`.
  The messages are those in contract §4:
  - "Description is required"
  - "Description is too long"
  - "Unknown category"
  - "Unknown method"
  - "Day must be 1 to 28"
  - "Token is required"
  - "Invalid billing month"
  - "Invalid date"
- **`to_invalid`:**
  - Any error that is not `cc_value` (missing field, wrong type, not an object) becomes
    "Invalid request body" (§5 step 4).
  - Otherwise the first `cc_value` error in field order is returned (§5 step 5).
  - The field order follows S-1 D6: description is checked before category.
- **Settings are read when a request is checked,** not when the module is imported, so tests can
  override them (D8): `settings.MAX_DESCRIPTION_CHARS` and `settings.REQUEST_CATEGORIES`.
- **`RequestIn` trims the description** (D9).
- **`PaymentRunIn.today`:**
  - It is `StrictStr | None = None`.
  - It must match `^\d{4}-\d{2}-\d{2}$` and parse with `date.fromisoformat`, otherwise
    "Invalid date". That rejects `"20261205"`, a gap noted in FINAL-07.
- **Response models:**
  - The fields are exactly those in §4.
  - `ScheduleOut` has no `token`, which makes INV-8 hold by construction.

### Check order (contract §5) and the FastAPI constraint

FastAPI parses a declared body before it runs dependencies. So each route declares its body as a
dependency that depends on the access check:

```python
def json_body(model, access_dep):
    async def dep(request: Request, member=Depends(access_dep)):
        raw = await request.body()
        try:
            return member, model.model_validate_json(raw)
        except ValidationError as e:
            raise to_invalid(e)
    return dep
```

- **Request order:** `current_user` (401) → `_parse_id` (404) → access (404) → body (422) →
  state (409).
- **Content-Type is never read** (D15).
- **OpenAPI:** each request model is published through `openapi_extra` (the requestBody `$ref`),
  and its schema is registered under `components.schemas`. The response models are published
  through `response_model`.
- **Errors:**
  - `@app.exception_handler(Exception)` returns `500 {"detail": "Internal server error"}` and never
    includes a traceback (§3, D36 step 6).
  - Starlette's `RequestValidationError` returns 422 "Invalid request body" as a safety net.

### Schema

- **Unchanged** (`docs/backend-design.md` §1), so there is no migration.
- **The run lock is not a table.** It is a PostgreSQL session advisory lock,
  `pg_try_advisory_lock(RUN_LOCK_KEY)`, with the key a constant in `app/db.py`.
- **The lock lives on a dedicated connection** that is held for the whole run and released in
  `finally`, including when the run stops (D31, D32).
- **`POST /payment-runs` is a plain `def` route,** so it runs in the threadpool. A blocking run then
  does not stall the event loop, and the threaded 409 test can get its second request served.

### Processor and demo mode (D28, D36, D38)

- **`create_app()` never changes the processor.** The test fixtures install it first
  (`tests/test_s6_properties.py:67-69`).
- **`main.__getattr__("app")`** calls `processor.configure_from_settings()` once, and only on the
  uvicorn path.
- **The run route is registered** in `create_app()` only when `settings.DEMO_MODE` is true at that
  moment. With demo mode off, `/payment-runs` is an unknown path and returns 404 (S-1 D21).

### How the page calls the API (Phase 6, `web/src/api/data.js`)

Every function is async and resolves to `{ok, status, data | detail}`. It sends `X-User-Id` from
the user selector and JSON bodies with `Content-Type: application/json`. In development the Vite
proxy forwards `/communities`, `/requests` and `/payment-runs` to `:8000`. In production the page
is served at `/app/` by the same app, so no CORS is needed.

| data.js function | Endpoint | Success | Errors the page shows |
|---|---|---|---|
| `submitRequest(cid, {category, description})` | `POST /communities/{cid}/requests` | 201 RequestOut | 401, 404, 422 message |
| `listRequests(cid)` | `GET /communities/{cid}/requests` | 200 RequestOut[] | 401, 404, empty state |
| `getRequest(rid)` | `GET /requests/{rid}` | 200 RequestOut | 404 "Not found" (AC-4) |
| `createSchedule(cid, {method, day_of_month, token})` | `POST /communities/{cid}/payment-schedules` | 201 ScheduleOut | 404, 409, 422 |
| `getMySchedule(cid)` | `GET /communities/{cid}/payment-schedules/mine` | 200 ScheduleOut | 404 = "no schedule" |
| `listPayments(cid, month)` | `GET /communities/{cid}/payments?month=` | 200 PaymentOut[] | 404, 422 |
| `runPayments(today?)` | `POST /payment-runs` (demo) | 200 RunResultOut | 404, 409, 422, 500 |
| `recordManualPayment(cid, uid, billing_month)` | `POST /communities/{cid}/units/{uid}/manual-payments` | 201 PaymentOut | 404, 409 (×3), 422 |

## Tasks

Each task uses the handout 4d prompt: "Implement [IDs] from docs/backend-design.md. Change only
[files]. Do not change [files]. Show me a plan and wait. Stop when [check] passes."

- Every task has its own commit, `task n: … (IDs)`, with its own ledger entry and prompt.
- **Check:** the named tests pass, `python -m pytest` passes in full, and no test's expected value
  changes.
- Whoever the allow list permits runs the check. Today `pytest tests/api` must be run by a person
  (G-5).

| # | Change | Files | IDs | Tests that turn green |
|---|---|---|---|---|
| 1 | Pin exact versions: runtime in `requirements.txt`, test tools in `requirements-dev.txt`, mutmut in `requirements-mutation.txt` (Rust stays optional) | requirements*.txt, applied by a human | FM-7-2 | Full suite unchanged |
| 2 | Typed request and response models, and `to_invalid` | `app/models.py`, `tests/test_models.py` (new unit tests) | INV-4, INV-7, INV-8, INV-14 | `tests/test_models.py` |
| 3 | Spec layer in `main.py`: the `json_body` dependency on the 3 existing POST routes, `response_model` everywhere, `openapi_extra`, 500 and `RequestValidationError` handlers | `app/main.py` | AC-1, AC-2, AC-18; INV-3, INV-5; §3, §5, §7 | `test_spec_layer_api.py` OpenAPI rows for existing routes, text/plain; all S-1 and S-6 regression tests still pass |
| 4 | Settings `PROCESSOR`, `FAKE_DECLINED_TOKENS`, `DEMO_MODE`; `processor.configure_from_settings()` called only in `main.__getattr__` | `app/settings.py`, `app/processor.py`, `app/main.py` | S-6 D28, D38 | Full suite; manual check that `COMMUNITYCONNECT_PROCESSOR=bogus` fails at start |
| 5 | `require_manager`, `require_any_manager`, `require_unit_in_community` | `app/access.py` | INV-2, INV-16, INV-17 | Unit tests in `tests/test_access.py` (new) |
| 6 | `POST /payment-runs`: demo gate, then `require_any_manager`, then `PaymentRunIn`, then `db.payment_run_lock()` (409), then `run_due_payments`, mapping a stop to 500 | `app/main.py`, `app/db.py` | AC-19, AC-20, AC-22; INV-10, INV-11, INV-13, INV-15 | `test_s6_api.py` AC-19/20/22; `test_payment_runs_*`; `test_inv10/11/13/15` |
| 7 | Manual-payment route; `DuesNotConfigured`; 409 for each of its three causes | `app/main.py`, `app/payments.py`, `app/db.py` | AC-21; INV-9, INV-12, INV-17 | `test_ac21_*`, `test_manual_payment_*`, `test_inv9/12/14/16/17` |
| 8 | `seed.set_request_status` | `app/seed.py`, `tests/test_seed.py` (new) | S-1 D17 FA-4 (AC-6 demo) | `tests/test_seed.py` |
| 9 | `scripts/load_demo_data.py`: refuses a schema that isn't empty; seeds through `app/seed.py`; prints the users table | `scripts/` | FM-7-1 | Run against an empty schema; output saved in `evidence/final/` |
| 10 | Mount `web/dist` at `/app` (only if it exists); no catch-all route | `app/main.py`, `tests/test_static.py` (new) | ADR-0005, S-1 D21 | `test_static.py`; `test_unknown_path_404_api` still passes |
| 11 | `Makefile`, `.env.example`, port variable in the compose file | `Makefile`, `.env.example`, `docker-compose.yml` | FM-7-1, FM-7-3 | `make test` passes on a human machine |
| 12 | `scripts/export_openapi.py` → `docs/openapi.json` (a human commits it after the last contract change) | `scripts/` | Handout 2b | The file matches `/openapi.json` |

**Already met, no build task:** AC-3, AC-4, AC-5 and AC-6 (API), INV-1 and INV-6 hold today
(Milestone 1 and 2 code). Task 3 must keep them green: `test_s1_api.py`, `test_inv1_*` and
`test_inv6_*`. AC-6 in the demo also needs task 8.

**Reviews:**
- After tasks 6 and 7, run `scripts/review_task.sh <base> <head> task-6` (and `task-7`). It
  writes `evidence/final/reviewer-task-6.json` (and the task-7 file).
- **Green (4f):** `python -m pytest -v | tee evidence/final/green.txt`, then
  `git diff --stat final-tests-locked HEAD -- tests/api tests/acceptance` must print nothing.

**Phase 6 tasks** come after task 12 (page v0 with localStorage, then characterization, then the
fetch swap, then the contract check). They are planned separately once the backend is green.

## Changes from the earlier plan, for the team to confirm (candidates for FINAL.md 4c)

1. **Who reports "Dues are not set".** `db.create_manual_payment` returns `(None, "NoDues")`, and
   `payments.record_manual_payment` raises `DuesNotConfigured`.
   - **Why:** if `db.py` raised it, `db.py` would have to import the class from `payments.py`,
     which already imports `db.py` (a circular import). Existing callers still see a `ValueError`
     subclass (`tests/test_s6_payments.py:525`).
2. **`POST /payment-runs` is a sync `def` route.** This keeps a blocking run off the event loop and
   makes the threaded 409 test meaningful.
3. **`today` must match `YYYY-MM-DD` exactly,** not just parse with `date.fromisoformat`. This
   closes the FINAL-07 gap.
4. **The run route is registered when the app is created, from the value of `DEMO_MODE` at that
   moment** (not checked on each request). This matches D36: "the endpoint exists only when
   DEMO_MODE is on".

## After this plan

1. The team corrects this plan and records at least one change, with its reason, in FINAL.md.
2. Task 1 starts only after `tests/api/` is locked (`final-tests-locked`) and CD-001 is accepted.

## Verification

- Every AC from AC-1 to AC-6 and AC-18 to AC-22, and every INV from INV-1 to INV-17, appears in at
  least one task row. Check with `grep -o 'INV-[0-9]*\|AC-[0-9]*'` against the contract.
