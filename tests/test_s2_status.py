"""S-2 tests: a manager updates a request's status (production v1).

Sources (expected values come only from these, never from app/ code):
- docs/design/S-2.md (accepted, commit 0284227): section 4 interface and models, section 5 data,
  section 6 rules R1 to R5, section 7 edge cases, section 8 decisions D1 to D13, section 9
  planned test names.
- docs/backend-design.md: section 2 INV-18 to INV-23, the S-2 rows of section 4, the S-2 notes of
  section 5 (check order), section 3 (error shape).
- docs/requirements/backlog.md: AC-7 to AC-10 and AC-39 to AC-43.
- docs/design/S-1.md D1, D5, D7, D14, D15, D21 for the caller, time format, body and path rules
  the S-2 routes reuse (S-2 section 4).

Sample data is the `world` fixture of tests/conftest.py: R1 (unit 12) and R3 (unit 20) live in
Mountain Ridge (MR), R2 in Pine Hollow (PH), R4 in Elm Court (EC); M1 manages MR and PH, M2
manages only EC; B1 is a board member of MR; ADMIN is an admin of MR; NOBODY has no membership.

Time: changed_at comes from app/clock.py::now() (S-2 D6, S-6 D24), so the tests replace
clock.now with a frozen, movable clock. The reopen window is read from
settings.REOPEN_WINDOW_DAYS when used (S-2 D9); its value is never written here.
created_at for the AC-39 ordering is set directly in the test database (test data setup, as in
tests/helpers.py), because S-1 does not say where a request's created_at comes from.
"""

import threading
import time
from datetime import datetime, timedelta, timezone

import psycopg
import pytest
from fastapi.testclient import TestClient

from app import settings
from tests.helpers import count_requests, set_status

NOT_FOUND = {"detail": "Not found"}                       # S-1 R2, D3; INV-2
UNKNOWN_USER = {"detail": "Unknown user"}                 # S-1 D1
INVALID_BODY = {"detail": "Invalid request body"}         # S-1 D7, D15; backend-design S-2 rows
UNKNOWN_STATUS = {"detail": "Unknown status"}             # S-2 section 4, D2
METHOD_NOT_ALLOWED = {"detail": "Method Not Allowed"}     # S-1 D21; backend-design section 3
MUST_MOVE_FIRST = {"detail": "Status must move to In progress first"}   # AC-8, D3
UNCHANGED = {"detail": "Status is unchanged"}             # D3
CANNOT_MOVE_BACK = {"detail": "Status cannot move back"}  # D3
ONLY_RESOLVED_REOPEN = {"detail": "Only a resolved request can be reopened"}   # D3
WINDOW_PASSED = {"detail": "Reopen window has passed"}    # D3, AC-41
ONLY_RESOLVED_FOLLOW_UP = {"detail": "Only a resolved request can have a follow-up"}  # D10

# S-2 section 4 and backend-design section 4 response models.
MANAGER_REQUEST_OUT_FIELDS = {
    "id", "community_id", "community_name", "unit_id", "unit_label", "category",
    "description", "status", "created_at", "status_changed_at", "related_request_id",
}
STATUS_CHANGE_OUT_FIELDS = {"id", "from_status", "to_status", "changed_by_role", "changed_at"}
REQUEST_OUT_FIELDS = {  # S-1 section 4, unchanged (S-2 D12)
    "id", "community_id", "unit_id", "category", "description", "status", "created_at",
}

T0 = datetime(2026, 12, 2, 9, 30, 0, tzinfo=timezone.utc)

OUTSIDERS_OF_MR_REQUEST = ["R3", "R2", "R4", "M2", "B1", "ADMIN", "NOBODY"]

RACE_WAIT_S = 5.0     # longest wait for the racing requests to block on the held row
JOIN_TIMEOUT_S = 30.0


# --------------------------------------------------------------------------- helpers


def _fmt(dt):
    """S-1 D5: UTC as YYYY-MM-DDTHH:MM:SSZ."""
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class _Clock:
    """A frozen clock the test moves by setting `current`."""

    def __init__(self, current):
        self.current = current

    def __call__(self):
        return self.current


@pytest.fixture
def frozen(monkeypatch):
    """Replace app.clock.now (S-2 D6, S-6 D24) with a movable clock at T0."""
    from app import clock

    fake = _Clock(T0)
    monkeypatch.setattr(clock, "now", fake)
    return fake


def _window():
    """S-2 D9: the window is the named setting, read when used."""
    return timedelta(days=settings.REOPEN_WINDOW_DAYS)


def _db():
    return psycopg.connect(settings.DATABASE_URL,
                           options=f"-c search_path={settings.DATABASE_SCHEMA}")


def _db_status(request_id):
    with _db() as conn:
        return conn.execute("SELECT status FROM requests WHERE id = %s",
                            (request_id,)).fetchone()[0]


def _change_rows(request_id=None):
    """request_status_changes rows (S-2 section 5), oldest first."""
    sql = ("SELECT id, request_id, from_status, to_status, changed_by, changed_at "
           "FROM request_status_changes")
    params = ()
    if request_id is not None:
        sql += " WHERE request_id = %s"
        params = (request_id,)
    sql += " ORDER BY id"
    with _db() as conn:
        cur = conn.execute(sql, params)
        names = [c.name for c in cur.description]
        return [dict(zip(names, row)) for row in cur.fetchall()]


def _count_changes():
    with _db() as conn:
        return conn.execute("SELECT COUNT(*) FROM request_status_changes").fetchone()[0]


def _set_created_at(request_id, created_at):
    with _db() as conn:
        cur = conn.execute("UPDATE requests SET created_at = %s WHERE id = %s",
                           (created_at, request_id))
        assert cur.rowcount == 1


def _drop_membership(world, user, community):
    """The caller no longer holds a role in the community (R4, D7: 'still a resident')."""
    with _db() as conn:
        cur = conn.execute("DELETE FROM memberships WHERE user_id = %s AND community_id = %s",
                           (world.users[user], world.communities[community]))
        assert cur.rowcount == 1


def _snapshot():
    """R5: the number of requests and of status-change rows."""
    return count_requests(), _count_changes()


def _new(world, user="R1", community="MR", description="Kitchen sink leaks"):
    resp = world.submit(user, community, description=description)
    assert resp.status_code == 201, resp.text
    assert resp.json()["status"] == "Open"  # S-1 R4
    return resp.json()["id"]


def _set(world, request_id, status, user="M1"):
    return world.post(f"/requests/{request_id}/status", user, json={"status": status})


def _move(world, request_id, *statuses, user="M1"):
    for status in statuses:
        resp = _set(world, request_id, status, user=user)
        assert resp.status_code == 200, resp.text


def _resolve(world, request_id):
    """Open -> In progress -> Resolved through the API (R2), at the current clock."""
    _move(world, request_id, "In progress", "Resolved")


def _reopen(world, request_id, user="R1", **kw):
    return world.post(f"/requests/{request_id}/reopen", user, **kw)


def _follow_up(world, request_id, user="R1", body=None):
    if body is None:
        body = {"category": settings.REQUEST_CATEGORIES[0], "description": "Sink leaks again"}
    return world.post(f"/requests/{request_id}/follow-ups", user, json=body)


def _history(world, request_id, user="R1"):
    return world.get(f"/requests/{request_id}/status-changes", user)


def _manager_list(world, community, user="M1"):
    return world.get(f"/communities/{world.communities[community]}/manager/requests", user)


def _resident_status(world, request_id, user="R1"):
    resp = world.get(f"/requests/{request_id}", user)
    assert resp.status_code == 200, resp.text
    return resp.json()["status"]


def _add_manager(world, name, community="MR"):
    from app import seed

    world.users[name] = seed.create_user()
    seed.add_membership(world.users[name], world.communities[community], "manager")


def _unknown_user_id(world):
    return str(max(world.users.values()) + 1000)


def _missing_request_id(world):
    rid = _new(world, description="Highest id in this schema")
    return rid + 1_000_000


# --------------------------------------------------------------------------- section 9: ACs


def test_ac7_manager_sets_in_progress_shown_to_resident(world, frozen):
    # AC-7: R1's Open Mountain Ridge request; M1 sets In progress; R1's list shows In progress.
    rid = _new(world)
    resp = _set(world, rid, "In progress")
    assert resp.status_code == 200
    assert resp.json()["id"] == rid
    assert resp.json()["status"] == "In progress"

    listed = world.list_requests("R1", "MR")
    assert listed.status_code == 200
    rows = [r for r in listed.json() if r["id"] == rid]
    assert len(rows) == 1
    assert rows[0]["status"] == "In progress"
    assert _resident_status(world, rid) == "In progress"


def test_ac8_open_to_resolved_refused_stays_open(world, frozen):
    # AC-8: M1 sets an Open request straight to Resolved -> "Status must move to In progress
    # first", and the request stays Open. R5: nothing else changes.
    rid = _new(world)
    before = _snapshot()
    resp = _set(world, rid, "Resolved")
    assert resp.status_code == 409
    assert resp.json() == MUST_MOVE_FIRST
    assert _resident_status(world, rid) == "Open"
    assert _db_status(rid) == "Open"
    assert _snapshot() == before


def test_ac9_resident_reopens_within_window(world, frozen):
    # AC-9: Resolved less than REOPEN_WINDOW_DAYS ago; R1 reopens; the request shows Open.
    rid = _new(world)
    _resolve(world, rid)
    frozen.current = T0 + _window() / 2
    resp = _reopen(world, rid)
    assert resp.status_code == 200
    body = resp.json()
    assert set(body) == REQUEST_OUT_FIELDS  # S-2 section 4: reopen returns S-1's RequestOut
    assert body["id"] == rid
    assert body["status"] == "Open"
    assert _resident_status(world, rid) == "Open"


def test_ac10_other_community_manager_gets_not_found(world, frozen):
    # AC-10: M2 manages only Elm Court; M2 changes R1's Mountain Ridge request -> "Not found",
    # and the status is unchanged.
    rid = _new(world)
    before = _snapshot()
    resp = _set(world, rid, "In progress", user="M2")
    assert resp.status_code == 404
    assert resp.json() == NOT_FOUND
    assert _resident_status(world, rid) == "Open"
    assert _snapshot() == before


def test_ac39_manager_list_oldest_open_first(world):
    # AC-39: MR has an Open request from December 1, an Open one from December 3 and an
    # In progress one from November 20; PH has an Open one from November 1. M1's MR list shows
    # Dec 1, then Dec 3, then the In progress one, and not the PH request.
    dec3 = _new(world, "R1", description="Porch light is out")
    dec1 = _new(world, "R3", description="Gate does not close")
    nov20 = _new(world, "R1", description="Kitchen sink leaks")
    ph = _new(world, "R2", "PH", description="Pool filter is noisy")
    _set_created_at(dec3, "2026-12-03T10:00:00Z")
    _set_created_at(dec1, "2026-12-01T10:00:00Z")
    _set_created_at(nov20, "2026-11-20T10:00:00Z")
    _set_created_at(ph, "2026-11-01T10:00:00Z")
    set_status(nov20, "In progress")

    resp = _manager_list(world, "MR")
    assert resp.status_code == 200
    assert [r["id"] for r in resp.json()] == [dec1, dec3, nov20]
    assert ph not in [r["id"] for r in resp.json()]


def test_ac40_status_change_recorded_with_time(world, frozen):
    # AC-40: R1's request is Open; M1 sets In progress; the history shows one change from Open
    # to In progress, made by a manager, with the time of the change (clock.now, D6).
    rid = _new(world)
    assert _set(world, rid, "In progress").status_code == 200

    resp = _history(world, rid, "R1")
    assert resp.status_code == 200
    history = resp.json()
    assert len(history) == 1
    assert set(history[0]) == STATUS_CHANGE_OUT_FIELDS
    assert history[0]["from_status"] == "Open"
    assert history[0]["to_status"] == "In progress"
    assert history[0]["changed_by_role"] == "manager"
    assert history[0]["changed_at"] == _fmt(T0)

    rows = _change_rows(rid)
    assert len(rows) == 1
    assert rows[0]["from_status"] == "Open"
    assert rows[0]["to_status"] == "In progress"
    assert rows[0]["changed_by"] == world.users["M1"]  # section 5: the caller's user id
    assert rows[0]["changed_at"] == _fmt(T0)
    assert history[0]["id"] == rows[0]["id"]


def test_ac41_reopen_after_window_refused(world, frozen):
    # AC-41: Resolved REOPEN_WINDOW_DAYS or more ago; R1 reopens -> "Reopen window has passed",
    # and the request stays Resolved. R5: nothing else changes.
    rid = _new(world)
    _resolve(world, rid)
    for later in (_window(), _window() + timedelta(days=1)):
        frozen.current = T0 + later
        before = _snapshot()
        resp = _reopen(world, rid)
        assert resp.status_code == 409
        assert resp.json() == WINDOW_PASSED
        assert _resident_status(world, rid) == "Resolved"
        assert _snapshot() == before


def test_ac42_new_request_links_to_resolved_one(world, frozen):
    # AC-42: Resolved REOPEN_WINDOW_DAYS or more ago; R1 reports it again as a follow-up; R1's
    # list shows a new Open request, and M1's MR list shows it linked to the old one (D10).
    old = _new(world)
    _resolve(world, old)
    frozen.current = T0 + _window()
    resp = _follow_up(world, old)
    assert resp.status_code == 201
    new = resp.json()
    assert set(new) == REQUEST_OUT_FIELDS  # D10, D12: S-1's RequestOut, unchanged
    assert new["id"] != old
    assert new["status"] == "Open"
    assert new["community_id"] == world.communities["MR"]
    assert new["unit_id"] == world.units["MR-12"]

    mine = world.list_requests("R1", "MR")
    assert mine.status_code == 200
    rows = [r for r in mine.json() if r["id"] == new["id"]]
    assert len(rows) == 1
    assert rows[0]["status"] == "Open"

    managed = _manager_list(world, "MR")
    assert managed.status_code == 200
    by_id = {r["id"]: r for r in managed.json()}
    assert by_id[new["id"]]["related_request_id"] == old
    assert by_id[new["id"]]["status"] == "Open"
    assert by_id[old]["related_request_id"] is None
    assert by_id[old]["status"] == "Resolved"


def test_ac43_resident_cannot_change_status(world, frozen):
    # AC-43: R1's request is Open; R1 sets it to Resolved -> "Not found"; it stays Open.
    rid = _new(world)
    before = _snapshot()
    for target in ("Resolved", "In progress"):
        resp = _set(world, rid, target, user="R1")
        assert resp.status_code == 404
        assert resp.json() == NOT_FOUND
    assert _resident_status(world, rid) == "Open"
    assert _snapshot() == before


# --------------------------------------------------------------------------- INV-18 / R1


@pytest.mark.parametrize("user", ["R1"] + OUTSIDERS_OF_MR_REQUEST)
def test_inv18_r1_only_community_manager_changes_status(world, frozen, user):
    # INV-18, R1: everyone but a manager of the request's community, the submitter included,
    # gets 404 "Not found" exactly as for a missing request, and nothing changes (R5).
    rid = _new(world)
    missing = _set(world, _missing_request_id(world), "In progress", user="M1")
    assert missing.status_code == 404
    before = _snapshot()
    resp = _set(world, rid, "In progress", user=user)
    assert resp.status_code == 404
    assert resp.json() == missing.json() == NOT_FOUND
    assert _db_status(rid) == "Open"
    assert _snapshot() == before


@pytest.mark.parametrize("user", ["R1", "R3", "R2", "R4", "M2", "B1", "ADMIN", "NOBODY"])
def test_inv18_r1_manager_list_not_found_for_non_managers(world, user):
    # INV-18, R1, OQ4: residents, board members, admins, other managers and users with no
    # membership get 404 on Mountain Ridge's manager list.
    _new(world)
    resp = _manager_list(world, "MR", user=user)
    assert resp.status_code == 404
    assert resp.json() == NOT_FOUND


def test_inv18_r1_manager_list_not_found_where_caller_does_not_manage(world):
    # INV-18, R1: M1 manages MR and PH but not EC; M2 manages EC only.
    resp = _manager_list(world, "EC", user="M1")
    assert resp.status_code == 404
    assert resp.json() == NOT_FOUND
    assert _manager_list(world, "MR", user="M2").status_code == 404
    assert _manager_list(world, "EC", user="M2").status_code == 200


def test_inv18_r1_manager_cannot_reopen(world, frozen):
    # INV-18 with INV-21, D3, OQ1: a manager never moves a request back; reopen is the
    # submitter's only. M1 gets 404 on reopen and the request stays Resolved.
    rid = _new(world)
    _resolve(world, rid)
    before = _snapshot()
    resp = _reopen(world, rid, user="M1")
    assert resp.status_code == 404
    assert resp.json() == NOT_FOUND
    assert _db_status(rid) == "Resolved"
    assert _snapshot() == before


def test_inv18_section7_manager_of_two_communities_changes_each(world, frozen):
    # Section 7: M1 manages MR and PH and changes a request of each; the response names each
    # request's own community (INV-22).
    mr = _new(world, "R1", "MR")
    ph = _new(world, "R2", "PH")
    r_mr = _set(world, mr, "In progress")
    r_ph = _set(world, ph, "In progress")
    assert r_mr.status_code == 200 and r_ph.status_code == 200
    assert r_mr.json()["community_id"] == world.communities["MR"]
    assert r_mr.json()["community_name"] == "Mountain Ridge"
    assert r_ph.json()["community_id"] == world.communities["PH"]
    assert r_ph.json()["community_name"] == "Pine Hollow"
    assert r_ph.json()["unit_label"] == "3"


def test_inv18_section7_ec_manager_using_mr_request_id(world, frozen):
    # Section 7 / AC-10: M2 uses a Mountain Ridge request id on every S-2 request route.
    rid = _new(world)
    _resolve(world, rid)
    before = _snapshot()
    assert _set(world, rid, "In progress", user="M2").json() == NOT_FOUND
    assert _history(world, rid, user="M2").json() == NOT_FOUND
    assert _reopen(world, rid, user="M2").json() == NOT_FOUND
    assert _follow_up(world, rid, user="M2").json() == NOT_FOUND
    assert _db_status(rid) == "Resolved"
    assert _snapshot() == before


# --------------------------------------------------------------------------- D2 check order


def test_d2_missing_caller_is_401_before_404(world, frozen):
    # D2, S-1 D1: the caller is checked first, even for a missing request.
    rid = _new(world)
    missing = rid + 1_000_000
    for method, path in [
        ("POST", f"/requests/{missing}/status"),
        ("POST", f"/requests/{missing}/reopen"),
        ("GET", f"/requests/{missing}/status-changes"),
        ("POST", f"/requests/{missing}/follow-ups"),
        ("GET", "/communities/999999999/manager/requests"),
    ]:
        resp = world.client.request(method, path, json={"status": "In progress"})
        assert resp.status_code == 401, path
        assert resp.json() == UNKNOWN_USER, path


def test_d2_unknown_user_id_is_401(world, frozen):
    # D2, S-1 D1: an X-User-Id that names no user gets 401 "Unknown user".
    rid = _new(world)
    headers = {"X-User-Id": _unknown_user_id(world)}
    resp = world.client.post(f"/requests/{rid}/status", headers=headers,
                             json={"status": "In progress"})
    assert resp.status_code == 401
    assert resp.json() == UNKNOWN_USER
    resp = world.client.get(f"/communities/{world.communities['MR']}/manager/requests",
                            headers=headers)
    assert resp.status_code == 401
    assert resp.json() == UNKNOWN_USER
    assert _db_status(rid) == "Open"


@pytest.mark.parametrize("bad_id", ["0", "abc", "01", "-1", "1.0", "9223372036854775808"])
def test_d2_bad_path_ids_are_not_found(world, frozen, bad_id):
    # D2, S-1 D14, backend-design section 4: a path id must match ^[1-9][0-9]*$ and be at most
    # 9223372036854775807, otherwise 404 "Not found".
    for method, path in [
        ("POST", f"/requests/{bad_id}/status"),
        ("POST", f"/requests/{bad_id}/reopen"),
        ("GET", f"/requests/{bad_id}/status-changes"),
        ("POST", f"/requests/{bad_id}/follow-ups"),
        ("GET", f"/communities/{bad_id}/manager/requests"),
    ]:
        resp = world.client.request(method, path, headers=world.h("M1"),
                                    json={"status": "In progress"})
        assert resp.status_code == 404, path
        assert resp.json() == NOT_FOUND, path


def test_d2_missing_but_valid_ids_are_not_found(world, frozen):
    # D2, INV-2: the largest valid id that names no record gets the same 404.
    biggest = "9223372036854775807"
    for method, path in [
        ("POST", f"/requests/{biggest}/status"),
        ("POST", f"/requests/{biggest}/reopen"),
        ("GET", f"/requests/{biggest}/status-changes"),
        ("POST", f"/requests/{biggest}/follow-ups"),
        ("GET", f"/communities/{biggest}/manager/requests"),
    ]:
        resp = world.client.request(method, path, headers=world.h("M1"),
                                    json={"status": "In progress"})
        assert resp.status_code == 404, path
        assert resp.json() == NOT_FOUND, path


@pytest.mark.parametrize("method, suffix", [
    ("GET", "/status"), ("PUT", "/status"),
    ("GET", "/reopen"),
    ("POST", "/status-changes"),
    ("GET", "/follow-ups"),
])
def test_d2_unsupported_method_is_405(world, frozen, method, suffix):
    # Backend-design section 4 last row, S-1 D21: a method the route lacks gets 405.
    rid = _new(world)
    resp = world.client.request(method, f"/requests/{rid}{suffix}", headers=world.h("M1"))
    assert resp.status_code == 405
    assert resp.json() == METHOD_NOT_ALLOWED
    assert _db_status(rid) == "Open"


def test_d2_manager_list_post_is_405(world):
    # S-1 D21: the manager list is GET only.
    resp = world.client.post(f"/communities/{world.communities['MR']}/manager/requests",
                             headers=world.h("M1"), json={})
    assert resp.status_code == 405
    assert resp.json() == METHOD_NOT_ALLOWED


def test_d2_role_checked_before_body(world, frozen):
    # D2, backend-design section 5: step 3 (404) comes before step 4/5 (422).
    rid = _new(world)
    for user in ["R1", "M2", "NOBODY"]:
        for body in [{}, {"status": "bogus"}, {"status": None}]:
            resp = world.post(f"/requests/{rid}/status", user, json=body)
            assert resp.status_code == 404, (user, body)
            assert resp.json() == NOT_FOUND
    assert _db_status(rid) == "Open"


def test_d2_unknown_status_checked_before_state(world, frozen):
    # D2: 422 "Unknown status" comes before any 409, so a wrong-case value on any status is 422.
    rid = _new(world)
    assert _set(world, rid, "open").json() == UNKNOWN_STATUS
    _move(world, rid, "In progress")
    assert _set(world, rid, "in progress").json() == UNKNOWN_STATUS
    _move(world, rid, "Resolved")
    resp = _set(world, rid, "resolved")
    assert resp.status_code == 422
    assert resp.json() == UNKNOWN_STATUS
    assert _db_status(rid) == "Resolved"


# --------------------------------------------------------------------------- section 7 bodies


@pytest.mark.parametrize("value", [
    "in progress", "IN PROGRESS", "In Progress", "open", "OPEN", "resolved",
    " Open", "Resolved ", "In  progress", "", "Closed", "Pending",
])
def test_section7_d2_wrong_case_or_unknown_status_is_422(world, frozen, value):
    # Section 7, D2: status must be exactly Open, In progress or Resolved (case-sensitive),
    # otherwise 422 "Unknown status"; R5: nothing changes.
    rid = _new(world)
    before = _snapshot()
    resp = _set(world, rid, value)
    assert resp.status_code == 422
    assert resp.json() == UNKNOWN_STATUS
    assert _db_status(rid) == "Open"
    assert _snapshot() == before


@pytest.mark.parametrize("kwargs", [
    {"json": {}},
    {"json": {"status": None}},
    {"json": {"status": 1}},
    {"json": {"status": True}},
    {"json": {"status": ["In progress"]}},
    {"json": {"status": {"value": "In progress"}}},
    {"json": {"state": "In progress"}},
    {"json": ["In progress"]},
    {"json": "In progress"},
    {"content": b""},
    {"content": b"null"},
    {"content": b"{"},
    {"content": b"status=In progress"},
], ids=lambda kw: repr(kw)[:40])
def test_section7_d2_null_non_string_missing_status_is_invalid_body(world, frozen, kwargs):
    # Section 7, D2, backend-design S-2 rows: not a JSON object, or status missing or not a
    # string -> 422 "Invalid request body" (strict types, S-1 D15); R5: nothing changes.
    rid = _new(world)
    before = _snapshot()
    resp = world.client.post(f"/requests/{rid}/status", headers=world.h("M1"), **kwargs)
    assert resp.status_code == 422
    assert resp.json() == INVALID_BODY
    assert _db_status(rid) == "Open"
    assert _snapshot() == before


def test_section7_status_extra_fields_ignored(world, frozen):
    # Backend-design section 4: StatusIn is strict with extra = ignore.
    rid = _new(world)
    resp = world.post(f"/requests/{rid}/status", "M1",
                      json={"status": "In progress", "note": "ignored", "changed_by": 1})
    assert resp.status_code == 200
    assert resp.json()["status"] == "In progress"
    assert _change_rows(rid)[0]["changed_by"] == world.users["M1"]


# --------------------------------------------------------------------------- INV-19 / R2 / D3


@pytest.mark.parametrize("start, target, expected", [
    (("",), "Open", UNCHANGED),
    (("",), "Resolved", MUST_MOVE_FIRST),
    (("In progress",), "In progress", UNCHANGED),
    (("In progress",), "Open", CANNOT_MOVE_BACK),
    (("In progress", "Resolved"), "Resolved", UNCHANGED),
    (("In progress", "Resolved"), "Open", CANNOT_MOVE_BACK),
    (("In progress", "Resolved"), "In progress", CANNOT_MOVE_BACK),
])
def test_inv19_r2_d3_illegal_moves_refused_and_change_nothing(world, frozen, start, target,
                                                             expected):
    # INV-19, R2, D3 (unchanged, backward moves, skipping a step), R5: 409 with the D3 message,
    # and the status, request count, change rows and history stay as they were.
    rid = _new(world)
    _move(world, rid, *[s for s in start if s])
    status_before = _db_status(rid)
    rows_before = _change_rows(rid)
    before = _snapshot()
    frozen.current = T0 + timedelta(hours=1)
    resp = _set(world, rid, target)
    assert resp.status_code == 409
    assert resp.json() == expected
    assert _db_status(rid) == status_before
    assert _change_rows(rid) == rows_before
    assert _snapshot() == before


def test_inv19_d3_unchanged_is_checked_before_must_move_first(world, frozen):
    # D3 state order: target equal to the current status is "Status is unchanged" first.
    # Resolved -> Resolved is unchanged, not "cannot move back".
    rid = _new(world)
    _resolve(world, rid)
    assert _set(world, rid, "Resolved").json() == UNCHANGED


def test_inv19_r2_legal_manager_moves_accepted_in_order(world, frozen):
    # INV-19, R2: Open -> In progress -> Resolved is accepted, each response is the new status.
    rid = _new(world)
    first = _set(world, rid, "In progress")
    assert first.status_code == 200 and first.json()["status"] == "In progress"
    second = _set(world, rid, "Resolved")
    assert second.status_code == 200 and second.json()["status"] == "Resolved"
    assert _resident_status(world, rid) == "Resolved"


@pytest.mark.parametrize("start", [(), ("In progress",)])
def test_inv19_r2_reopen_refused_unless_resolved(world, frozen, start):
    # INV-19, R2, D3: only a Resolved request can be reopened; R5: nothing changes.
    rid = _new(world)
    _move(world, rid, *start)
    status_before = _db_status(rid)
    before = _snapshot()
    resp = _reopen(world, rid)
    assert resp.status_code == 409
    assert resp.json() == ONLY_RESOLVED_REOPEN
    assert _db_status(rid) == status_before
    assert _snapshot() == before


def test_inv19_r2_reopened_request_moves_forward_again(world, frozen):
    # R2, section 7: a request reopened and resolved several times follows the same moves.
    rid = _new(world)
    for step in range(3):
        frozen.current = T0 + timedelta(days=step)
        _resolve(world, rid)
        assert _reopen(world, rid).status_code == 200
        assert _db_status(rid) == "Open"
    assert [(r["from_status"], r["to_status"]) for r in _change_rows(rid)] == [
        ("Open", "In progress"), ("In progress", "Resolved"), ("Resolved", "Open"),
    ] * 3


# --------------------------------------------------------------------------- INV-20 / R3 / R5


def test_inv20_r3_each_accepted_change_writes_exactly_one_row(world, frozen):
    # INV-20, R3: every accepted change (manager moves and the submitter's reopen) inserts
    # exactly one row with from = before and to = after; the request's status equals its
    # latest row's to_status after each change.
    rid = _new(world)
    other = _new(world, description="Other request stays without rows")
    steps = [("M1", "In progress"), ("M1", "Resolved"), ("R1", "reopen"),
             ("M1", "In progress")]
    expected = []
    previous = "Open"
    for i, (user, action) in enumerate(steps):
        frozen.current = T0 + timedelta(minutes=i)
        if action == "reopen":
            resp = _reopen(world, rid, user=user)
            new_status = "Open"
        else:
            resp = _set(world, rid, action, user=user)
            new_status = action
        assert resp.status_code == 200, resp.text
        expected.append((previous, new_status, world.users[user], _fmt(frozen.current)))
        previous = new_status
        rows = _change_rows(rid)
        assert [(r["from_status"], r["to_status"], r["changed_by"], r["changed_at"])
                for r in rows] == expected
        assert _db_status(rid) == rows[-1]["to_status"]
    assert _change_rows(other) == []


def test_inv20_d6_submitting_writes_no_row(world, frozen):
    # D6: submitting a request (S-1) writes no row; a follow-up is a submission too (D10).
    before_rows = _count_changes()
    rid = _new(world)
    assert _count_changes() == before_rows
    hist = _history(world, rid)
    assert hist.status_code == 200
    assert hist.json() == []


def test_inv20_rows_are_never_updated_or_deleted(world, frozen):
    # INV-20, section 5: rows are only inserted; earlier rows stay exactly as written.
    rid = _new(world)
    _move(world, rid, "In progress")
    first_rows = _change_rows(rid)
    frozen.current = T0 + timedelta(hours=2)
    _move(world, rid, "Resolved")
    frozen.current = T0 + timedelta(hours=3)
    assert _reopen(world, rid).status_code == 200
    _set(world, rid, "Resolved")  # refused: must move to In progress first
    rows = _change_rows(rid)
    assert len(rows) == 3
    assert rows[:1] == first_rows
    assert rows[0]["id"] < rows[1]["id"] < rows[2]["id"]  # section 5: ids increase


def test_inv20_r5_refused_posts_change_nothing(world, frozen):
    # R5: after any refused POST (status, reopen or follow-up), the request's status, the number
    # of requests and the number of status-change rows are unchanged.
    rid = _new(world)
    before = _snapshot()
    refused = [
        _set(world, rid, "Resolved"),                    # 409
        _set(world, rid, "Open"),                        # 409
        _set(world, rid, "bogus"),                       # 422
        _set(world, rid, "In progress", user="R1"),      # 404
        _reopen(world, rid),                             # 409
        _follow_up(world, rid),                          # 409
        _follow_up(world, rid, body={}),                 # 422
        _follow_up(world, rid, user="R3"),               # 404
    ]
    assert [r.status_code for r in refused] == [409, 409, 422, 404, 409, 409, 422, 404]
    assert _db_status(rid) == "Open"
    assert _snapshot() == before


def test_inv20_d8_event_hook_called_once_per_accepted_change(world, frozen, monkeypatch):
    # INV-20, D8: app/events.py::request_status_changed(conn, change) is called once per accepted
    # change (status and reopen), with the new row plus the request's community_id and unit_id;
    # a refused change does not call it.
    calls = []
    monkeypatch.setattr("app.events.request_status_changed",
                        lambda conn, change: calls.append((conn, dict(change))))
    rid = _new(world)

    _set(world, rid, "Resolved")                           # refused
    assert calls == []
    _move(world, rid, "In progress")
    assert len(calls) == 1
    conn, change = calls[0]
    assert conn is not None
    row = _change_rows(rid)[0]
    for key, value in row.items():
        assert change[key] == value, key
    assert change["community_id"] == world.communities["MR"]
    assert change["unit_id"] == world.units["MR-12"]
    assert change["changed_by"] == world.users["M1"]

    _move(world, rid, "Resolved")
    _reopen(world, rid, user="M1")                         # refused (404)
    assert len(calls) == 2
    assert _reopen(world, rid).status_code == 200
    assert len(calls) == 3
    assert calls[2][1]["from_status"] == "Resolved"
    assert calls[2][1]["to_status"] == "Open"
    assert calls[2][1]["changed_by"] == world.users["R1"]


def test_inv20_d8_hook_failure_rolls_back_the_change(world, frozen, monkeypatch):
    # INV-20, D8: the hook runs on the same connection before commit, so if it fails the status
    # update and the change row do not commit (backend-design section 3: 500).
    def boom(conn, change):
        raise RuntimeError("hook failed")

    monkeypatch.setattr("app.events.request_status_changed", boom)
    rid = _new(world)
    before = _snapshot()
    client = TestClient(world.client.app, raise_server_exceptions=False)
    resp = client.post(f"/requests/{rid}/status", headers=world.h("M1"),
                       json={"status": "In progress"})
    assert resp.status_code == 500
    assert resp.json() == {"detail": "Internal server error"}
    assert _db_status(rid) == "Open"
    assert _snapshot() == before


def test_inv20_follow_up_writes_no_change_row_and_old_keeps_status(world, frozen):
    # INV-20, D6, D10: a follow-up creates a new request, adds no change row, and leaves the
    # old request's status and rows as they were.
    old = _new(world)
    _resolve(world, old)
    rows_before = _count_changes()
    old_rows = _change_rows(old)
    assert _follow_up(world, old).status_code == 201
    assert _count_changes() == rows_before
    assert _change_rows(old) == old_rows
    assert _db_status(old) == "Resolved"


# --------------------------------------------------------------------------- INV-21 / R4 / D9-D11


def test_inv21_r4_section7_reopen_at_exact_window_boundary(world, frozen):
    # R4, section 7: reopen succeeds only while now - resolved_at < REOPEN_WINDOW_DAYS days.
    # Exactly at the boundary is refused; one second before it is allowed.
    at_edge = _new(world, description="Reopened exactly at the window")
    before_edge = _new(world, description="Reopened one second earlier")
    _resolve(world, at_edge)
    _resolve(world, before_edge)

    frozen.current = T0 + _window()
    resp = _reopen(world, at_edge)
    assert resp.status_code == 409
    assert resp.json() == WINDOW_PASSED
    assert _db_status(at_edge) == "Resolved"

    frozen.current = T0 + _window() - timedelta(seconds=1)
    resp = _reopen(world, before_edge)
    assert resp.status_code == 200
    assert resp.json()["status"] == "Open"


def test_inv21_r4_window_runs_from_latest_resolve(world, frozen):
    # R4: resolved_at is the changed_at of the latest change to Resolved (section 7: a request
    # reopened and resolved several times).
    rid = _new(world)
    _resolve(world, rid)
    frozen.current = T0 + timedelta(seconds=1)
    assert _reopen(world, rid).status_code == 200
    latest = T0 + _window() + timedelta(days=1)
    frozen.current = latest
    _resolve(world, rid)

    frozen.current = latest + _window() - timedelta(seconds=1)  # far past the first resolve
    resp = _reopen(world, rid)
    assert resp.status_code == 200
    assert resp.json()["status"] == "Open"


def test_inv21_r4_window_reads_setting_when_used(world, frozen, monkeypatch):
    # D9: REOPEN_WINDOW_DAYS is read as settings.REOPEN_WINDOW_DAYS when used.
    rid = _new(world)
    _resolve(world, rid)
    frozen.current = T0 + timedelta(days=2)
    monkeypatch.setattr(settings, "REOPEN_WINDOW_DAYS", 1)
    assert _reopen(world, rid).json() == WINDOW_PASSED
    monkeypatch.setattr(settings, "REOPEN_WINDOW_DAYS", 3)
    resp = _reopen(world, rid)
    assert resp.status_code == 200
    assert resp.json()["status"] == "Open"


@pytest.mark.parametrize("user", ["M1"] + OUTSIDERS_OF_MR_REQUEST)
def test_inv21_r4_only_submitter_reopens(world, frozen, user):
    # INV-21, R4, D3: only the submitter reopens; a neighbor (R3), another community's
    # resident, any manager, board member, admin or non-member gets 404; nothing changes.
    rid = _new(world)
    _resolve(world, rid)
    before = _snapshot()
    resp = _reopen(world, rid, user=user)
    assert resp.status_code == 404
    assert resp.json() == NOT_FOUND
    assert _db_status(rid) == "Resolved"
    assert _snapshot() == before


def test_inv21_r4_submitter_no_longer_resident_cannot_reopen_or_follow_up(world, frozen):
    # INV-21, R4, D10: the submitter must still hold the resident role in the community.
    rid = _new(world)
    _resolve(world, rid)
    _drop_membership(world, "R1", "MR")
    before = _snapshot()
    assert _reopen(world, rid).json() == NOT_FOUND
    assert _follow_up(world, rid).json() == NOT_FOUND
    assert _db_status(rid) == "Resolved"
    assert _snapshot() == before


def test_inv21_reopen_ignores_any_body(world, frozen):
    # Section 4: reopen takes no body, and any body is ignored.
    rid = _new(world)
    _resolve(world, rid)
    resp = _reopen(world, rid, json={"status": "In progress"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "Open"
    _resolve(world, rid)
    resp = world.client.post(f"/requests/{rid}/reopen", headers=world.h("R1"), content=b"{")
    assert resp.status_code == 200
    assert resp.json()["status"] == "Open"


def test_inv21_reopen_records_resident_change(world, frozen):
    # INV-20, INV-21, D7: the reopen row is Resolved -> Open, changed_by_role resident, at now.
    rid = _new(world)
    _resolve(world, rid)
    frozen.current = T0 + timedelta(hours=5)
    assert _reopen(world, rid).status_code == 200
    last = _history(world, rid, "M1").json()[-1]
    assert last["from_status"] == "Resolved"
    assert last["to_status"] == "Open"
    assert last["changed_by_role"] == "resident"
    assert last["changed_at"] == _fmt(T0 + timedelta(hours=5))


def test_d11_resolved_without_resolved_row_cannot_be_reopened(world, frozen):
    # D11, section 7: a Resolved request with no change to Resolved (raw test helper) cannot be
    # reopened: 409 "Reopen window has passed"; it stays Resolved and gets no row.
    rid = _new(world)
    set_status(rid, "Resolved")
    before = _snapshot()
    resp = _reopen(world, rid)
    assert resp.status_code == 409
    assert resp.json() == WINDOW_PASSED
    assert _db_status(rid) == "Resolved"
    assert _snapshot() == before


def test_d11_resolved_without_row_still_accepts_follow_up(world, frozen):
    # D10, D11: a follow-up needs only a Resolved old request, not a Resolved row.
    old = _new(world)
    set_status(old, "Resolved")
    resp = _follow_up(world, old)
    assert resp.status_code == 201
    by_id = {r["id"]: r for r in _manager_list(world, "MR").json()}
    assert by_id[resp.json()["id"]]["related_request_id"] == old


def test_d11_seed_set_request_status_inserts_history_row(world, frozen):
    # D11: app/seed.py::set_request_status inserts a change row with changed_by null, in the
    # same transaction; changed_at comes from clock.now (section 5). The history shows
    # changed_by_role null, and the request can then be reopened inside the window (R4).
    from app import seed

    rid = _new(world)
    seed.set_request_status(rid, "Resolved")
    rows = _change_rows(rid)
    assert len(rows) == 1
    assert rows[0]["from_status"] == "Open"
    assert rows[0]["to_status"] == "Resolved"
    assert rows[0]["changed_by"] is None
    assert rows[0]["changed_at"] == _fmt(T0)
    assert _db_status(rid) == "Resolved"

    hist = _history(world, rid, "R1").json()
    assert len(hist) == 1
    assert hist[0]["changed_by_role"] is None

    frozen.current = T0 + _window() - timedelta(seconds=1)
    assert _reopen(world, rid).status_code == 200


def test_d11_seed_set_request_status_refused_inserts_no_row(world, frozen):
    # D11 with S-1 D17: a refused seed call (ValueError) inserts no change row.
    from app import seed

    rid = _new(world)
    with pytest.raises(ValueError):
        seed.set_request_status(rid, "in progress")
    with pytest.raises(ValueError):
        seed.set_request_status(rid + 1_000_000, "Resolved")
    assert _count_changes() == 0
    assert _db_status(rid) == "Open"


# --------------------------------------------------------------------------- INV-23 / D10


def test_inv23_d10_follow_up_inside_window_allowed(world, frozen):
    # D10, section 7: a follow-up is also allowed inside the window.
    old = _new(world)
    _resolve(world, old)
    frozen.current = T0 + timedelta(hours=1)
    resp = _follow_up(world, old)
    assert resp.status_code == 201
    assert resp.json()["status"] == "Open"
    assert _db_status(old) == "Resolved"


@pytest.mark.parametrize("start", [(), ("In progress",)])
def test_inv23_d10_follow_up_from_unresolved_refused(world, frozen, start):
    # INV-23, D10, section 7 (the caller's own Open request): 409 "Only a resolved request can
    # have a follow-up"; R5: nothing changes.
    rid = _new(world)
    _move(world, rid, *start)
    before = _snapshot()
    resp = _follow_up(world, rid)
    assert resp.status_code == 409
    assert resp.json() == ONLY_RESOLVED_FOLLOW_UP
    assert _snapshot() == before


@pytest.mark.parametrize("user", ["M1"] + OUTSIDERS_OF_MR_REQUEST)
def test_inv23_section7_neighbor_or_other_community_follow_up_not_found(world, frozen, user):
    # INV-23, INV-21, D10, section 7: a follow-up from a neighbor's (R3) or another community's
    # request, or by anyone but the submitter, gets 404 as reopen; no request is added.
    old = _new(world)
    _resolve(world, old)
    before = _snapshot()
    resp = _follow_up(world, old, user=user)
    assert resp.status_code == 404
    assert resp.json() == NOT_FOUND
    assert _snapshot() == before


def test_inv23_section7_follow_up_of_own_other_community_request_id(world, frozen):
    # Section 7: R2 (Pine Hollow) uses R2's own resolved request, R1 uses R2's id: 404 for R1.
    ph_old = _new(world, "R2", "PH")
    _resolve(world, ph_old)
    before = _snapshot()
    assert _follow_up(world, ph_old, user="R1").json() == NOT_FOUND
    assert _snapshot() == before
    resp = _follow_up(world, ph_old, user="R2")
    assert resp.status_code == 201
    assert resp.json()["community_id"] == world.communities["PH"]
    assert resp.json()["unit_id"] == world.units["PH-3"]


def test_inv23_section7_follow_up_from_missing_id_not_found(world, frozen):
    # Section 7: a follow-up from a missing id gets 404, the same body.
    missing = _missing_request_id(world)
    before = _snapshot()
    resp = _follow_up(world, missing)
    assert resp.status_code == 404
    assert resp.json() == NOT_FOUND
    assert _snapshot() == before


@pytest.mark.parametrize("body, expected", [
    ({}, INVALID_BODY),
    ({"category": "Plumbing"}, INVALID_BODY),
    ({"category": 1, "description": "Sink leaks again"}, INVALID_BODY),
    ({"category": "Plumbing", "description": None}, INVALID_BODY),
    ({"category": "Plumbing", "description": "   "}, {"detail": "Description is required"}),
    ({"category": "Not a category", "description": "Sink leaks again"},
     {"detail": "Unknown category"}),
])
def test_inv23_d10_follow_up_body_uses_s1_messages(world, frozen, body, expected):
    # D10: the follow-up body and its messages are S-1's (RequestIn, S-1 D6, D7, D15).
    old = _new(world)
    _resolve(world, old)
    before = _snapshot()
    resp = _follow_up(world, old, body=body)
    assert resp.status_code == 422
    assert resp.json() == expected
    assert _snapshot() == before


def test_inv23_d10_follow_up_description_too_long(world, frozen):
    # D10, S-1 D15: a description over MAX_DESCRIPTION_CHARS gets "Description is too long".
    old = _new(world)
    _resolve(world, old)
    before = _snapshot()
    body = {"category": settings.REQUEST_CATEGORIES[0],
            "description": "x" * (settings.MAX_DESCRIPTION_CHARS + 1)}
    resp = _follow_up(world, old, body=body)
    assert resp.status_code == 422
    assert resp.json() == {"detail": "Description is too long"}
    assert _snapshot() == before


def test_inv23_d2_follow_up_body_checked_before_state(world, frozen):
    # Backend-design section 5: 422 (steps 4-5) before 409 (step 6) on an Open old request,
    # and 404 (step 3) before 422 for a neighbor.
    rid = _new(world)
    assert _follow_up(world, rid, body={}).json() == INVALID_BODY
    assert _follow_up(world, rid, user="R3", body={}).json() == NOT_FOUND


def test_inv23_d10_follow_up_stores_trimmed_description_and_category(world, frozen):
    # D10, S-1 section 5: the new request takes the body's category and trimmed description.
    old = _new(world)
    _resolve(world, old)
    category = settings.REQUEST_CATEGORIES[-1]
    resp = _follow_up(world, old, body={"category": category,
                                        "description": "  Sink leaks again  "})
    assert resp.status_code == 201
    assert resp.json()["category"] == category
    assert resp.json()["description"] == "Sink leaks again"


def test_inv23_link_never_changes(world, frozen):
    # INV-23, section 5: related_request_id is set only at creation and never changed, through
    # later moves of the new request and a reopen of the old one.
    old = _new(world)
    _resolve(world, old)
    new = _follow_up(world, old).json()["id"]
    _move(world, new, "In progress")
    assert _reopen(world, old).status_code == 200
    resp = _set(world, new, "Resolved")
    assert resp.status_code == 200
    assert resp.json()["related_request_id"] == old
    by_id = {r["id"]: r for r in _manager_list(world, "MR").json()}
    assert by_id[new]["related_request_id"] == old
    assert by_id[old]["related_request_id"] is None
    assert new != old


def test_inv23_d12_resident_request_out_has_no_link_field(world, frozen):
    # D12: S-1's RequestOut and endpoints are unchanged; the link is shown only to managers.
    old = _new(world)
    _resolve(world, old)
    new = _follow_up(world, old).json()["id"]
    detail = world.get(f"/requests/{new}", "R1")
    assert detail.status_code == 200
    assert set(detail.json()) == REQUEST_OUT_FIELDS
    for row in world.list_requests("R1", "MR").json():
        assert set(row) == REQUEST_OUT_FIELDS


# --------------------------------------------------------------------------- D7 history access


@pytest.mark.parametrize("user", ["R1", "M1"])
def test_d7_status_changes_visible_to_submitter_and_manager(world, frozen, user):
    # D7: the submitter (a resident there) and the community's managers read the history,
    # oldest first.
    rid = _new(world)
    _move(world, rid, "In progress")
    frozen.current = T0 + timedelta(hours=1)
    _move(world, rid, "Resolved")
    resp = _history(world, rid, user)
    assert resp.status_code == 200
    assert [(c["from_status"], c["to_status"], c["changed_at"]) for c in resp.json()] == [
        ("Open", "In progress", _fmt(T0)),
        ("In progress", "Resolved", _fmt(T0 + timedelta(hours=1))),
    ]
    assert [c["id"] for c in resp.json()] == [r["id"] for r in _change_rows(rid)]


@pytest.mark.parametrize("user", OUTSIDERS_OF_MR_REQUEST)
def test_d7_inv2_status_changes_not_found_for_others(world, frozen, user):
    # D7, INV-2: everyone else gets 404, the same body as a missing request.
    rid = _new(world)
    _move(world, rid, "In progress")
    missing = _history(world, _missing_request_id(world), "M1")
    resp = _history(world, rid, user)
    assert resp.status_code == 404
    assert resp.json() == missing.json() == NOT_FOUND


def test_d7_status_changes_not_found_once_submitter_leaves(world, frozen):
    # D7: the submitter reads the history only while a resident of the community.
    rid = _new(world)
    _move(world, rid, "In progress")
    _drop_membership(world, "R1", "MR")
    resp = _history(world, rid, "R1")
    assert resp.status_code == 404
    assert resp.json() == NOT_FOUND


def test_d7_status_change_out_has_role_and_no_user_id(world, frozen):
    # D7, NFR-8, section 4: StatusChangeOut is exactly {id, from_status, to_status,
    # changed_by_role, changed_at}; changed_by_role is manager, resident or null; no user id.
    from app import seed

    seeded = _new(world, description="Seeded status")
    seed.set_request_status(seeded, "In progress")
    rid = _new(world)
    _resolve(world, rid)
    assert _reopen(world, rid).status_code == 200

    hist = _history(world, rid, "R1").json()
    assert [c["changed_by_role"] for c in hist] == ["manager", "manager", "resident"]
    assert [c["changed_by_role"] for c in _history(world, seeded, "M1").json()] == [None]
    for change in hist:
        assert set(change) == STATUS_CHANGE_OUT_FIELDS
        assert "changed_by" not in change
        assert "user_id" not in change


# --------------------------------------------------------------------------- INV-22 / D5 list


def test_inv22_manager_request_out_fields(world, frozen):
    # INV-22, section 4: ManagerRequestOut has exactly its eleven fields, with the community's
    # stored name and the unit's label; status_changed_at is created_at when there is no change.
    rid = _new(world, description="Kitchen sink leaks")
    created = world.get(f"/requests/{rid}", "R1").json()
    r3 = _new(world, "R3", description="Gate does not close")

    resp = _manager_list(world, "MR")
    assert resp.status_code == 200
    by_id = {r["id"]: r for r in resp.json()}
    row = by_id[rid]
    assert set(row) == MANAGER_REQUEST_OUT_FIELDS
    assert row == {
        "id": rid,
        "community_id": world.communities["MR"],
        "community_name": "Mountain Ridge",
        "unit_id": world.units["MR-12"],
        "unit_label": "12",
        "category": settings.REQUEST_CATEGORIES[0],
        "description": "Kitchen sink leaks",
        "status": "Open",
        "created_at": created["created_at"],
        "status_changed_at": created["created_at"],
        "related_request_id": None,
    }
    assert by_id[r3]["unit_label"] == "20"
    assert by_id[r3]["unit_id"] == world.units["MR-20"]


def test_inv22_status_response_is_manager_request_out(world, frozen):
    # Section 4: POST status returns ManagerRequestOut; status_changed_at is the latest change's
    # changed_at (clock.now, D6).
    rid = _new(world)
    created = world.get(f"/requests/{rid}", "R1").json()["created_at"]
    frozen.current = T0 + timedelta(minutes=7)
    resp = _set(world, rid, "In progress")
    assert resp.status_code == 200
    body = resp.json()
    assert set(body) == MANAGER_REQUEST_OUT_FIELDS
    assert body["id"] == rid
    assert body["community_name"] == "Mountain Ridge"
    assert body["unit_label"] == "12"
    assert body["status"] == "In progress"
    assert body["created_at"] == created
    assert body["status_changed_at"] == _fmt(T0 + timedelta(minutes=7))
    assert body["related_request_id"] is None

    listed = {r["id"]: r for r in _manager_list(world, "MR").json()}
    assert listed[rid] == body


def test_inv22_d5_list_has_only_path_community(world):
    # INV-22, D5: units of other communities the caller manages are never included.
    mr = _new(world, "R1", "MR")
    ph = _new(world, "R2", "PH")
    ec = _new(world, "R4", "EC")
    mr_list = _manager_list(world, "MR").json()
    ph_list = _manager_list(world, "PH").json()
    assert [r["id"] for r in mr_list] == [mr]
    assert [r["id"] for r in ph_list] == [ph]
    assert {r["community_name"] for r in ph_list} == {"Pine Hollow"}
    assert {r["community_id"] for r in ph_list} == {world.communities["PH"]}
    assert ec not in [r["id"] for r in mr_list + ph_list]


def test_inv22_d5_empty_community_list_is_empty(world):
    # D5: a community with no requests lists nothing.
    resp = _manager_list(world, "PH")
    assert resp.status_code == 200
    assert resp.json() == []


def test_ac39_d5_status_groups_then_created_at_then_id(world):
    # AC-39, D5: ordered by status (Open, In progress, Resolved), then created_at ascending,
    # then id ascending.
    ids = [_new(world, description=f"Request {i}") for i in range(7)]
    a, b, c, d, e, f, g = ids
    created = {
        a: "2026-11-05T08:00:00Z",   # Resolved, older
        b: "2026-11-01T08:00:00Z",   # In progress
        c: "2026-12-02T08:00:00Z",   # Open, same created_at as d; c has the lower id
        d: "2026-12-02T08:00:00Z",   # Open
        e: "2026-10-01T08:00:00Z",   # Resolved, oldest
        f: "2026-11-30T08:00:00Z",   # Open, oldest Open
        g: "2026-10-15T08:00:00Z",   # In progress, older
    }
    for rid, ts in created.items():
        _set_created_at(rid, ts)
    for rid, status in [(a, "Resolved"), (b, "In progress"), (e, "Resolved"),
                        (g, "In progress")]:
        set_status(rid, status)

    resp = _manager_list(world, "MR")
    assert resp.status_code == 200
    assert [r["id"] for r in resp.json()] == [f, c, d, g, b, e, a]


# --------------------------------------------------------------------------- D4 concurrency


def _race(world, request_id, calls):
    """Run each call in its own thread while another connection holds the request row with
    SELECT ... FOR UPDATE, wait until they are blocked (or have ended), then release the row.

    D4: the status and reopen routes lock the request row and check under that lock, so the
    second call sees the first call's status. A route that reads without the lock passes its
    state check while the row is held and then writes a second change."""
    results = [None] * len(calls)

    def runner(i, call):
        try:
            results[i] = call()
        except BaseException as exc:  # reported below, never swallowed
            results[i] = exc

    holder = _db()
    monitor = psycopg.connect(settings.DATABASE_URL, autocommit=True)
    threads = [threading.Thread(target=runner, args=(i, call), daemon=True)
               for i, call in enumerate(calls)]
    try:
        holder.execute("SELECT id FROM requests WHERE id = %s FOR UPDATE", (request_id,))
        holder_pid = holder.execute("SELECT pg_backend_pid()").fetchone()[0]
        for t in threads:
            t.start()
        deadline = time.monotonic() + RACE_WAIT_S
        while time.monotonic() < deadline:
            if not any(t.is_alive() for t in threads):
                break
            waiting = monitor.execute(
                "SELECT count(*) FROM pg_stat_activity WHERE datname = current_database()"
                " AND wait_event_type = 'Lock' AND pid <> %s", (holder_pid,)).fetchone()[0]
            if waiting >= len(calls):
                break
            time.sleep(0.05)
    finally:
        holder.rollback()
        holder.close()
        for t in threads:
            t.join(JOIN_TIMEOUT_S)
        monitor.close()
    assert not any(t.is_alive() for t in threads), "a racing request did not end"
    for r in results:
        if isinstance(r, BaseException):
            raise r
    return results


@pytest.mark.parametrize("start, target", [((), "In progress"), (("In progress",), "Resolved")])
def test_inv19_d4_two_managers_same_change_exactly_one_row(world, frozen, start, target):
    # D4, INV-19, INV-20, section 7: two managers of the same community change one request at
    # the same moment. Exactly one change passes; the other sees the new status and gets 409
    # "Status is unchanged"; exactly one change row results.
    _add_manager(world, "M3", "MR")
    rid = _new(world)
    _move(world, rid, *start)
    rows_before = len(_change_rows(rid))

    results = _race(world, rid, [
        lambda: _set(world, rid, target, user="M1"),
        lambda: _set(world, rid, target, user="M3"),
    ])
    codes = sorted(r.status_code for r in results)
    assert codes == [200, 409], [r.text for r in results]
    refused = [r for r in results if r.status_code == 409][0]
    assert refused.json() == UNCHANGED
    rows = _change_rows(rid)
    assert len(rows) == rows_before + 1
    assert rows[-1]["to_status"] == target
    assert _db_status(rid) == target


def test_inv19_d4_section7_resolve_races_reopen(world, frozen):
    # D4, R3, section 7: a manager resolves while the resident reopens. Either order is valid,
    # but each accepted change has exactly one row and the status equals the latest row's
    # to_status.
    rid = _new(world)
    _move(world, rid, "In progress")
    rows_before = len(_change_rows(rid))

    resolve, reopen = _race(world, rid, [
        lambda: _set(world, rid, "Resolved", user="M1"),
        lambda: _reopen(world, rid, user="R1"),
    ])
    assert resolve.status_code == 200, resolve.text
    rows = _change_rows(rid)
    if reopen.status_code == 200:
        assert [(r["from_status"], r["to_status"]) for r in rows[rows_before:]] == [
            ("In progress", "Resolved"), ("Resolved", "Open")]
        assert _db_status(rid) == "Open"
    else:
        assert reopen.status_code == 409
        assert reopen.json() == ONLY_RESOLVED_REOPEN
        assert [(r["from_status"], r["to_status"]) for r in rows[rows_before:]] == [
            ("In progress", "Resolved")]
        assert _db_status(rid) == "Resolved"
    assert _db_status(rid) == rows[-1]["to_status"]
