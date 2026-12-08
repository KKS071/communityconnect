# Amendment to docs/backend-design.md for S-2 and S-3 (DRAFT)

**Status:** DRAFT prepared by Claude Code for team review (production v1, 2026-12-08). The architecture lead (Sandeep Garg) owns `docs/backend-design.md`. Under the API contract rule (AGENTS.md), these rows are merged together with `docs/design/S-2.md` and `docs/design/S-3.md`, and before any test or code that depends on them. Every new rule cites its S-2 or S-3 decision; the decisions marked Proposed there stay Proposed here. "Enforced at" is **planned** for every new row.

**Effect on existing tests (read before merging):**
- No existing field, message or route changes. `RequestIn`, `RequestOut`, `ScheduleOut` and `PaymentOut` keep their exact fields, which the locked `tests/api/test_spec_layer_api.py` pins (S-2 D10, D12; S-3 D4).
- `tests/test_export_openapi.py::test_task12_build_has_exactly_the_contract_paths_and_methods` pins the route set (`CONTRACT_PATHS`, "eight routes on seven path keys"). It is outside the lock scope, but it must be updated, as a contract change, in its own commit after this amendment. `docs/openapi.json` is re-exported after the last contract change (§7).

## §1 Data model: rows to add

Add after the `requests` rows:

| Table | Field | Type | Required | Unique / key | Constraint and meaning |
|---|---|---|---|---|---|
| requests | related_request_id | BIGINT | no | | FK requests; `<> id`. Set only by a follow-up (S-2 D10); same community and submitter (API). Added by `ALTER TABLE requests ADD COLUMN IF NOT EXISTS` (S-2 D13) |
| request_status_changes | id | BIGINT | yes | PK | Increasing |
| | request_id | BIGINT | yes | INDEX (request_id, id) | FK requests |
| | from_status | TEXT | yes | | `Open`, `In progress` or `Resolved` |
| | to_status | TEXT | yes | | `Open`, `In progress` or `Resolved`; CHECK `to_status <> from_status` |
| | changed_by | BIGINT | no | | FK users. The caller; null only for `seed.set_request_status` (S-2 D11). Never returned (S-2 D7) |
| | changed_at | TEXT | yes | | UTC, from `app/clock.py::now()` (S-2 D6) |

`request_status_changes` is append-only: the code never updates or deletes a row (INV-20). A database trigger that refuses UPDATE and DELETE is **Proposed (agent), owner Sandeep Garg**, as the first piece of NFR-5.

## §2 Invariants: rows to add

| ID | Rule | Source | Enforced at |
|---|---|---|---|
| INV-18 | Only a manager of the request's community lists the community's manager requests or changes a request's status; everyone else, the submitter included, gets 404 | S-2 R1, AC-10, AC-43 | `access.require_manager` on the request's `community_id`, inside an ordered dependency (task S2-1). Planned |
| INV-19 | Status moves only `Open` → `In progress` → `Resolved` (manager) and `Resolved` → `Open` (submitter, within the window); any other move gets 409 and changes nothing. Changes to one request are serialized | S-2 R2, D3, D4, AC-8 | Transition check after `SELECT … FOR UPDATE` on the request row, READ COMMITTED (task S2-2). Planned |
| INV-20 | Each accepted change writes exactly one `request_status_changes` row and calls the S-12 hook `events.request_status_changed` once, in the same transaction; a refused change does neither; rows are never updated or deleted; a request with rows has the status of its latest row | S-2 R3, R5, D6, D8 | One transaction in the status and reopen routes; DB CHECKs on the table; optional trigger (§1). Planned |
| INV-21 | Only the submitter, still a resident of the community, reopens or follows up a request, and reopens only while `now − resolved_at < REOPEN_WINDOW_DAYS` days | S-2 R4, D9, D10, D11, AC-9, AC-41 | `access.require_resident` on the request's community plus a submitter check (as INV-1); window check under the row lock (task S2-2). Planned |
| INV-22 | The manager request list and every `ManagerRequestOut` contain only requests of the path community, each with that community's stored name | S-2 D5; S-3 R2, AC-11, AC-44 | Query `WHERE r.community_id = %s` joined to `communities` (task S2-1). Planned |
| INV-23 | A follow-up links only to a `Resolved` request of the same caller, community and unit, and the link never changes | S-2 D10, AC-42 | Follow-up route under INV-21 access; INSERT only (task S2-3). Planned |
| INV-24 | `GET /me/communities` lists exactly the caller's own memberships | S-3 R1, AC-12 | One query `WHERE m.user_id = %s` in `app/access.py` (task S3-1). Planned |

Each new INV gets at least one test that tries to break it (handout 2c), including a two-connection test for INV-19.

## §4 API contract: rows to add

| Method and path | Request body | Success | Errors (status, message, when) | ACs |
|---|---|---|---|---|
| `GET /me/communities` | — | `200 list[MembershipOut]`, by community_name, then community_id | 401 | AC-12 |
| `GET /communities/{community_id}/manager/requests` | — | `200 list[ManagerRequestOut]`: `Open`, `In progress`, `Resolved`; each by created_at, then id, ascending | 401; 404 (bad id, or not a manager there; includes residents, board members and admins) | AC-11, AC-39, AC-44 |
| `POST /requests/{request_id}/status` | `{"status": str}` | `200 ManagerRequestOut` | 401. 404: bad id, missing, or caller not a manager of its community. 422 "Invalid request body": not a JSON object, or `status` missing or not a string. 422 "Unknown status": not exactly `Open`, `In progress` or `Resolved`. 409 "Status is unchanged". 409 "Status must move to In progress first": `Open` → `Resolved`. 409 "Status cannot move back" | AC-7, AC-8, AC-10, AC-40, AC-43 |
| `POST /requests/{request_id}/reopen` | — (ignored) | `200 RequestOut` | 401. 404: bad id, missing, or caller not its submitter and a resident there (managers included). 409 "Only a resolved request can be reopened". 409 "Reopen window has passed" | AC-9, AC-41 |
| `POST /requests/{request_id}/follow-ups` | `{"category": str, "description": str}` (`RequestIn`) | `201 RequestOut` (the new request) | 401. 404 as reopen. 422: S-1's four messages. 409 "Only a resolved request can have a follow-up" | AC-42 |
| `GET /requests/{request_id}/status-changes` | — | `200 list[StatusChangeOut]`, oldest first | 401; 404 (not the submitter-resident and not a manager of its community) | AC-40 |

**Response models to add:**
- `MembershipOut` = `{community_id, community_name, role, unit_id, unit_label}` (`unit_id`, `unit_label` null without a unit)
- `ManagerRequestOut` = `{id, community_id, community_name, unit_id, unit_label, category, description, status, created_at, status_changed_at, related_request_id}`
- `StatusChangeOut` = `{id, from_status, to_status, changed_by_role, changed_at}`; `changed_by_role` is `manager`, `resident` or null

**Request model to add:** `StatusIn` = `{status: str}`, strict, `extra = ignore` (§7). The follow-up route reuses `RequestIn` unchanged.

**Page calls:** replace "uses only the eight routes above" with "uses only the fourteen routes above". The page's community names, roles and units come from `GET /me/communities`, not `web/src/demo.js` (S-3 D3).

## §5 Check order: notes to add

- The four `/requests/{request_id}/…` routes resolve the community from the request row at step 3: the request must exist and the caller must hold the required role in its community, otherwise 404. A missing request and a hidden one give the same 404 (INV-2).
- Step 3 for `status`: `manager` of the request's community. For `reopen` and `follow-ups`: the submitter, with the `resident` role there. For `status-changes`: either.
- Step 6 (409) for `status` and `reopen` runs under the request-row lock, in this order: `status`: unchanged, must move to In progress first, cannot move back. `reopen`: not resolved, window passed.
- `GET /me/communities` has only step 1 (401).
- Bodies are validated inside a dependency that depends on the access dependency, as for the existing routes (ADR 0004).

## §6 Runtime settings: row to add

| Setting | Environment variable | Default | Purpose |
|---|---|---|---|
| REOPEN_WINDOW_DAYS | — (named setting, not environment) | `7` | Days after the latest resolve during which the submitter may reopen (S-2 D9). **Proposed (from review DD-5), owner Kundan Singh**; our proposal's value, not interview evidence (Q-6) |

Add REOPEN_WINDOW_DAYS to the list of named settings that are "never hard-coded elsewhere".
