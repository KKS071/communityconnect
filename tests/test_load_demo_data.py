"""Tests for scripts/load_demo_data.py, the demo-data loader (backend-plan task 9, FM-7-1).

Sources: docs/plans/backend-plan.md task 9 ("refuses a schema that isn't empty; seeds through
app/seed.py; prints the users table"); docs/requirements/backlog.md sample data and AC-6,
AC-18, AC-19, AC-22; S-1 D13 and D17 (FA-4); S-6 D10, D12, D14, D30, D34 and OQ4 (§8).
The loader interface and the demo content are the ones agreed for task 9. Expected values come
from those documents only, never from app/ or scripts/ code.

Every check goes through the API (a fresh TestClient and X-User-Id headers); no table is read
directly. Community ids are not returned by load(), so they are found through the API: the only
community where a user is a resident answers 200 on GET /communities/{id}/requests (S-1 D3).
"""

import importlib.util
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "load_demo_data.py"

NAMES = {"R1", "R2", "R3", "R4", "R5", "M1", "M2", "B1"}  # agreed load() keys
SAMPLE_MONTH = "2026-12"  # sample month only; the loader creates no payments
MR_DUES_CENTS = 18500  # agreed demo data: Mountain Ridge dues (S-6 D14, D30)
PROBE_IDS = range(1, 51)  # community ids probed through the API in a fresh schema


def _load_module():
    spec = importlib.util.spec_from_file_location("load_demo_data", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def ldd(db_schema):
    """The loader module, with app.settings pointed at a fresh empty schema (db_schema)."""
    return _load_module()


def _client():
    from app.main import create_app

    return TestClient(create_app())


def _h(uid):
    return {"X-User-Id": str(uid)}


def _resident_community(client, uid):
    """The one community id where `uid` can list requests (a resident there, S-1 D3)."""
    found = [cid for cid in PROBE_IDS
             if client.get(f"/communities/{cid}/requests", headers=_h(uid)).status_code == 200]
    assert len(found) == 1, f"user {uid} is a resident of communities {found}"
    return found[0]


def _line_for(out, name):
    lines = [line for line in out.splitlines() if re.search(rf"\b{name}\b", line)]
    assert len(lines) == 1, f"{name}: {lines!r}"
    return lines[0]


# --- load() -------------------------------------------------------------------------------------

def test_load_returns_the_eight_users_with_distinct_ids(ldd):  # task 9 interface
    users = ldd.load()
    assert set(users) == NAMES
    ids = list(users.values())
    assert all(type(i) is int and i > 0 for i in ids)
    assert len(set(ids)) == len(NAMES)


def test_not_empty_is_an_exception(ldd):  # task 9 interface: NotEmpty subclasses Exception
    assert issubclass(ldd.NotEmpty, Exception)


def test_residents_belong_to_the_agreed_communities(ldd):  # backlog sample data; S-1 D3
    users = ldd.load()
    c = _client()
    mr = _resident_community(c, users["R1"])
    assert _resident_community(c, users["R3"]) == mr
    assert _resident_community(c, users["R5"]) == mr
    ph = _resident_community(c, users["R2"])
    ec = _resident_community(c, users["R4"])
    assert len({mr, ph, ec}) == 3
    # Managers and the board member are not residents anywhere (S-1 D3: resident-only list).
    for name in ("M1", "M2", "B1"):
        for cid in (mr, ph, ec):
            resp = c.get(f"/communities/{cid}/requests", headers=_h(users[name]))
            assert resp.status_code == 404
            assert resp.json() == {"detail": "Not found"}


def test_r1_has_one_in_progress_and_one_open_request(ldd):  # AC-6; S-1 D13, D17 (FA-4)
    users = ldd.load()
    c = _client()
    mr = _resident_community(c, users["R1"])
    resp = c.get(f"/communities/{mr}/requests", headers=_h(users["R1"]))
    assert resp.status_code == 200
    reqs = resp.json()
    assert sorted(r["status"] for r in reqs) == ["In progress", "Open"]
    assert all(r["community_id"] == mr for r in reqs)
    assert len({r["unit_id"] for r in reqs}) == 1
    # AC-6: when R1 opens the In progress request, it shows status In progress.
    in_progress = next(r for r in reqs if r["status"] == "In progress")
    one = c.get(f"/requests/{in_progress['id']}", headers=_h(users["R1"]))
    assert one.status_code == 200
    assert one.json()["status"] == "In progress"
    # R3 (same community, another unit) sees no request of R1's (S-1 R2, D3).
    r3 = c.get(f"/communities/{mr}/requests", headers=_h(users["R3"]))
    assert r3.status_code == 200
    assert r3.json() == []


def test_schedules_of_r1_r3_r5(ldd):  # AC-18, AC-19, AC-22 setup; S-6 D10, D12, D34
    users = ldd.load()
    c = _client()
    mr = _resident_community(c, users["R1"])
    got = {}
    for name in ("R1", "R3", "R5"):
        resp = c.get(f"/communities/{mr}/payment-schedules/mine", headers=_h(users[name]))
        assert resp.status_code == 200, name
        body = resp.json()
        assert "token" not in body  # S-6 §5, INV-8
        got[name] = body
    assert (got["R1"]["method"], got["R1"]["day_of_month"], got["R1"]["active"]) == ("debit", 5, True)
    assert (got["R3"]["method"], got["R3"]["day_of_month"], got["R3"]["active"]) == ("debit", 5, True)
    # AC-18: method "ach", day_of_month 5, active true.
    assert (got["R5"]["method"], got["R5"]["day_of_month"], got["R5"]["active"]) == ("ach", 5, True)
    assert len({got[n]["unit_id"] for n in got}) == 3  # one schedule per unit (S-6 D11)
    # R1's schedule is for R1's unit 12, the unit of R1's requests.
    reqs = c.get(f"/communities/{mr}/requests", headers=_h(users["R1"])).json()
    assert {r["unit_id"] for r in reqs} == {got["R1"]["unit_id"]}


def test_r2_and_r4_have_no_schedule(ldd):  # agreed demo data; S-6 D22 (404 with no schedule)
    users = ldd.load()
    c = _client()
    for name in ("R2", "R4"):
        cid = _resident_community(c, users[name])
        resp = c.get(f"/communities/{cid}/payment-schedules/mine", headers=_h(users[name]))
        assert resp.status_code == 404
        assert resp.json() == {"detail": "Not found"}


def test_no_payments_and_payment_list_access(ldd):  # AC-19..AC-22 history; S-6 D8, D9, OQ4
    users = ldd.load()
    c = _client()
    mr = _resident_community(c, users["R1"])
    path = f"/communities/{mr}/payments?month={SAMPLE_MONTH}"
    m1 = c.get(path, headers=_h(users["M1"]))
    assert m1.status_code == 200
    assert m1.json() == []  # the loader creates no payments
    r1 = c.get(path, headers=_h(users["R1"]))
    assert r1.status_code == 200
    assert r1.json() == []
    for name in ("B1", "R2", "M2"):  # OQ4: board member 404; R2 and M2 are not members of MR
        resp = c.get(path, headers=_h(users[name]))
        assert resp.status_code == 404, name
        assert resp.json() == {"detail": "Not found"}


def test_m1_manages_pine_hollow_and_m2_elm_court(ldd):  # backlog sample data; S-6 D8
    users = ldd.load()
    c = _client()
    ph = _resident_community(c, users["R2"])
    ec = _resident_community(c, users["R4"])
    for cid, manager, other in ((ph, "M1", "M2"), (ec, "M2", "M1")):
        path = f"/communities/{cid}/payments?month={SAMPLE_MONTH}"
        ok = c.get(path, headers=_h(users[manager]))
        assert ok.status_code == 200
        assert ok.json() == []
        no = c.get(path, headers=_h(users[other]))
        assert no.status_code == 404
        assert no.json() == {"detail": "Not found"}


def test_mountain_ridge_dues_are_18500_cents(ldd):  # agreed demo data; S-6 D14, D30, D37
    users = ldd.load()
    c = _client()
    mr = _resident_community(c, users["R1"])
    unit = c.get(f"/communities/{mr}/payment-schedules/mine",
                 headers=_h(users["R1"])).json()["unit_id"]
    resp = c.post(f"/communities/{mr}/units/{unit}/manual-payments",
                  headers=_h(users["M1"]), json={"billing_month": SAMPLE_MONTH})
    assert resp.status_code == 201
    assert resp.json()["amount_cents"] == MR_DUES_CENTS


def test_second_load_raises_not_empty_and_adds_nothing(ldd):  # task 9: refuses a non-empty schema
    users = ldd.load()
    with pytest.raises(ldd.NotEmpty):
        ldd.load()
    c = _client()
    mr = _resident_community(c, users["R1"])
    reqs = c.get(f"/communities/{mr}/requests", headers=_h(users["R1"])).json()
    assert sorted(r["status"] for r in reqs) == ["In progress", "Open"]
    assert c.get(f"/communities/{mr}/payments?month={SAMPLE_MONTH}",
                 headers=_h(users["M1"])).json() == []


# --- main() -------------------------------------------------------------------------------------

RESIDENT_LINES = {  # name -> (community, unit label), agreed demo data
    "R1": ("Mountain Ridge", "12"),
    "R3": ("Mountain Ridge", "20"),
    "R5": ("Mountain Ridge", "14"),
    "R2": ("Pine Hollow", "3"),
    "R4": ("Elm Court", "5"),
}


def test_main_prints_the_users_table_and_returns_0(ldd, capsys):  # task 9: prints the users table
    assert ldd.main([]) == 0
    out = capsys.readouterr().out
    lines = {name: _line_for(out, name) for name in NAMES}
    for name, (community, label) in RESIDENT_LINES.items():
        assert community in lines[name], name
        assert re.search(rf"\b{label}\b", lines[name]), name
        assert re.search(r"resident", lines[name], re.IGNORECASE), name
    assert "Mountain Ridge" in lines["M1"] and "Pine Hollow" in lines["M1"]
    assert "Elm Court" in lines["M2"]
    for name in ("M1", "M2"):
        assert re.search(r"manager", lines[name], re.IGNORECASE), name
    assert "Mountain Ridge" in lines["B1"]
    assert re.search(r"board[ _]member", lines["B1"], re.IGNORECASE)


def test_main_prints_working_user_ids(ldd, capsys):  # task 9: the table gives each user id
    assert ldd.main([]) == 0
    out = capsys.readouterr().out
    c = _client()
    # R1's line carries an id that, sent as X-User-Id, lists R1's two requests in Mountain Ridge.
    tokens = [int(t) for t in re.findall(r"\b\d+\b", _line_for(out, "R1"))]
    matches = []
    for uid in tokens:
        for cid in PROBE_IDS:
            resp = c.get(f"/communities/{cid}/requests", headers=_h(uid))
            if resp.status_code == 200:
                if sorted(r["status"] for r in resp.json()) == ["In progress", "Open"]:
                    matches.append(uid)
                break
    assert len(matches) == 1, f"R1 line ids {tokens} -> {matches}"


def test_main_on_loaded_schema_returns_1_and_says_not_empty(ldd, capsys):  # task 9
    ldd.load()
    capsys.readouterr()
    assert ldd.main([]) == 1
    err = capsys.readouterr().err
    assert "not empty" in err
