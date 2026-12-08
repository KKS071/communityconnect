Checked commit: `c92c135` (contract-checker subagent, read-only; no files edited)

1. **Request categories are hard-coded in the page**
   - **file:** `web/src/demo.js`
   - **line:** 37 (used at `RequestsPanel.jsx:9, 47`)
   - **endpoint:** `POST /communities/{community_id}/requests`
   - **aspect:** request field
   - **contract:** §6 says REQUEST_CATEGORIES, MAX_DESCRIPTION_CHARS, RETRY_DELAY_DAYS and MAX_PAYMENT_ATTEMPTS stay named settings in `app/settings.py` and are never hard-coded anywhere else. AGENTS.md workflow rule 6 says the same.
   - **backend:** checks `category` against `settings.REQUEST_CATEGORIES` (`app/models.py:72`).
   - **page:** `CATEGORIES = ['Plumbing', 'Electrical', 'Landscaping', 'Pool', 'Other']` is a copy of the default setting.
   - **side_to_change:** page. The other option is to change the contract, either by adding a route that lists the categories or by allowing this demo copy. No §4 route returns the categories, which is why the page copies them.
   - **severity:** minor. The API still enforces INV-4. If the setting changes, the page offers out-of-date options and the server returns 422 "Unknown category".
   - **problem:** The page copies the value of a named setting that §6 says must not be hard-coded anywhere else.

2. **Schedule panel hides every error from `GET .../payment-schedules/mine`**
   - **file:** `web/src/panels/SchedulePanel.jsx`
   - **line:** 15–16
   - **endpoint:** `GET /communities/{community_id}/payment-schedules/mine`
   - **aspect:** status code
   - **contract:** The §4 row lists 401, and 404 for "not a resident, or no schedule". §3 says every error carries `{"detail": ...}`.
   - **backend:** matches the contract (`app/main.py:193-202`).
   - **page:** `setSchedule(res.ok ? res.data : null)` treats every failure (401, 404, 500, or a network failure with status 0) as "no schedule". It never shows `detail` and displays the create form instead.
   - **side_to_change:** page
   - **severity:** minor. A 404 is the normal "no schedule" case, and the page handles it correctly. Any other error is hidden, and a later create attempt shows 409 "Schedule already exists".
   - **problem:** This is the only read path that drops the error status and the `detail` message, so a server or caller error looks like an empty schedule.

3. **`docs/openapi.json` gives the wrong error shape and leaves out the contract's errors**
   - **file:** `docs/openapi.json`
   - **line:** 4–16 (`HTTPValidationError`, where `detail` is an array). The 422 responses at lines 327, 366, 425, 468, 515, 573 and 640 refer to it.
   - **endpoint:** all routes, for example `POST /communities/{community_id}/requests`
   - **aspect:** error shape
   - **contract:** §3 says every error body is `{"detail": "<message>"}` with a string, including 422 framework validation errors. §7 says the models are published in the OpenAPI document.
   - **backend:** every 422 at runtime is `{"detail": "<string>"}` (`app/main.py:123-130`). The published document has three problems:
     - It still uses FastAPI's default 422 schema, where `detail` is an array.
     - It lists no 401, 404 or 409 responses.
     - It marks `month` as optional and nullable (lines 393–407), but §4 requires `month=YYYY-MM`.
   - **page:** not affected. It reads `detail` as a string and falls back to `statusText` (`data.js:46`).
   - **side_to_change:** backend. The routes need `responses=` declarations, and then `docs/openapi.json` has to be exported again. That file is under `docs/`, so a human regenerates it.
   - **severity:** minor
   - **problem:** The published spec gives a 422 body shape that matches neither the contract nor the real responses, and it leaves out the contract's error codes.

4. **The backend serves `/docs`, `/redoc` and `/openapi.json`, which the contract does not list**
   - **file:** `app/main.py`
   - **line:** 109 (`FastAPI(...)` keeps the default `docs_url`, `redoc_url` and `openapi_url`). Lines 269–280 override `app.openapi`.
   - **endpoint:** `GET /docs`, `GET /redoc`, `GET /openapi.json`
   - **aspect:** path
   - **contract:** the last §4 row says "Any other path or method → 404 'Not found'". These paths are not listed. §7 only says the models are published in the OpenAPI document.
   - **backend:** returns 200 on all three paths.
   - **page:** does not call them.
   - **side_to_change:** contract or backend, for the team to decide. Either list these routes in §4, or turn them off (`docs_url=None, redoc_url=None, openapi_url=None`) and export the document some other way.
   - **severity:** minor (informational gap)
   - **problem:** The backend has routes the contract does not list, so it does not return 404 for every unlisted path.

5. **Unclear "through `/app/`" wording for production calls**
   - **file:** `web/src/api/data.js`
   - **line:** 10, 35
   - **endpoint:** all eight
   - **aspect:** path
   - **contract:** the §4 "Page calls" note says the page uses the eight routes "through `/app/` in production and the Vite dev proxy in development".
   - **backend:** the API routes are at the root. Only the static page is mounted at `/app` (`app/main.py:267`).
   - **page:** `BASE = ''`, so it calls the routes at the root. This works with the backend as built.
   - **side_to_change:** contract (clarify the wording). The team must edit `docs/backend-design.md` first.
   - **severity:** minor. This may be a false positive: if "through `/app/`" means "from the page served at `/app/`", nothing differs.
   - **problem:** Read word for word, the contract puts the API under `/app/`, but neither the backend nor the page does that.

**Verdict: pass.** None of the findings breaks a story flow, an acceptance criterion (AC) or an invariant (INV). All eight §4 routes match on method, path, request fields, the response fields the page reads, and error shape.
