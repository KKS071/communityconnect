"""Property-based API test (final milestone, handout 6b, AGENT-75). Not an acceptance test.

Hypothesis generates a random sequence of valid and invalid API requests: schedule creation,
POST /payment-runs (demo mode), manual payments and payment-list reads. After EVERY request
the test checks, through the API only:

- the status is never 500, and every 4xx body is exactly {"detail": <str>} (backend-design §3);
- where docs/backend-design.md §4/§5 and S-6 D36/D37 settle the exact answer for that request,
  the exact status and message;
- through GET /communities/{MR}/payments?month=2026-12 as the manager M1:
  INV-9 at most one Paid payment per unit_id;
  INV-14 every amount_cents > 0 (and equal to the dues, S-6 D30) and billing_month == "2026-12";
  INV-13 a completed (Paid or Failed) payment, once seen, never changes or disappears.

Expected values come from docs/backend-design.md §2-§5 and docs/design/S-6.md (D16, D18, D25,
D27, D30, D35, D36, D37, OQ4, OQ5), never from app/ code.

Hypothesis cannot use the function-scoped db_schema/world fixtures once per example, so (as in
tests/test_s6_properties.py) each example builds its own schema and sample data with
app/seed.py and drops it afterwards. Clock, processor and settings (including DEMO_MODE) are
saved and restored after every example. Charges use FakeProcessor only (S-6 D29); no network
calls. No function-scoped fixture is used, so no health check is suppressed.
"""

import uuid
from contextlib import contextmanager
from datetime import date, datetime, timezone

import hypothesis
import pytest
from fastapi.testclient import TestClient
from hypothesis import given, strategies as st

from tests.acceptance.s6_support import DECLINED_TOKEN, DUES_CENTS, GOOD_TOKEN, MONTH
from tests.conftest import TEST_DATABASE_URL, World

CLOCK_NOW = datetime(2026, 11, 20, 12, 0, tzinfo=timezone.utc)  # as in the s6 fixture
METHODS = ("ach", "debit", "credit")  # S-6 D1, INV-7
UNITS = {"R1": "MR-12", "R3": "MR-20"}  # backlog sample data

PROPERTY_SETTINGS = hypothesis.settings(
    max_examples=25,
    deadline=None,       # each example creates a PostgreSQL schema
    derandomize=True,    # the same examples on every run
    database=None,       # no .hypothesis/ example database written to the repository
)


@contextmanager
def fresh_demo_world():
    """A new schema with Mountain Ridge (units 12 and 20; R1, R3 residents; M1 manager;
    B1 board member), dues set, a fixed clock, a FakeProcessor and DEMO_MODE on.
    Everything is restored or dropped on exit."""
    import psycopg

    from app import clock, processor, seed, settings
    from app.main import create_app

    try:
        admin = psycopg.connect(TEST_DATABASE_URL, autocommit=True, connect_timeout=5)
    except psycopg.OperationalError as exc:
        pytest.fail(f"PostgreSQL test database not reachable at {TEST_DATABASE_URL}: {exc}",
                    pytrace=False)
    schema = f"test_{uuid.uuid4().hex}"
    missing = object()
    saved_settings = {name: getattr(settings, name, missing)
                      for name in ("DATABASE_URL", "DATABASE_SCHEMA", "DEMO_MODE")}
    saved_now = clock.now
    saved_processor = processor.get_processor()
    try:
        settings.DATABASE_URL = TEST_DATABASE_URL
        settings.DATABASE_SCHEMA = schema
        settings.DEMO_MODE = True  # before create_app(): the route exists only in demo mode (D36)
        clock.now = lambda: CLOCK_NOW
        fake = processor.FakeProcessor(declined_tokens=frozenset({DECLINED_TOKEN}))
        processor.set_processor(fake)

        # raise_server_exceptions=False: a server error becomes a 500 response the property
        # can report, instead of an exception raised inside the test client.
        w = World(client=TestClient(create_app(), raise_server_exceptions=False))
        mr = seed.create_community("Mountain Ridge")
        w.communities = {"MR": mr}
        w.units = {"MR-12": seed.create_unit(mr, "12"), "MR-20": seed.create_unit(mr, "20")}
        for name in ["R1", "R3", "M1", "B1"]:
            w.users[name] = seed.create_user()
        seed.add_membership(w.users["R1"], mr, "resident", w.units["MR-12"])
        seed.add_membership(w.users["R3"], mr, "resident", w.units["MR-20"])
        seed.add_membership(w.users["M1"], mr, "manager")
        seed.add_membership(w.users["B1"], mr, "board_member")
        seed.set_dues(mr, DUES_CENTS)
        yield w
    finally:
        for name, value in saved_settings.items():
            if value is missing:
                if hasattr(settings, name):
                    delattr(settings, name)
            else:
                setattr(settings, name, value)
        clock.now = saved_now
        processor.set_processor(saved_processor)
        admin.execute(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE')
        admin.close()


# ---------------------------------------------------------------- strategies (handout 6b)

NON_INT_DAYS = ["5", 5.5, None, True]           # wrong JSON type for day_of_month
INVALID_TODAY = ["2026-12-32", "2026-13-01", "tomorrow", ""]  # strings, not YYYY-MM-DD dates
NON_STRING_TODAY = [20261205, None, ["2026-12-05"]]
NON_STRING_MONTHS = [202612, None, ["2026-12"]]
DEC_DATES = st.integers(min_value=1, max_value=28).map(lambda d: date(2026, 12, d).isoformat())

schedule_action = st.tuples(
    st.just("schedule"),
    st.sampled_from(["R1", "R3"]),
    st.sampled_from(["ach", "debit", "credit", "manual", "x"]),
    st.one_of(st.integers(min_value=-1, max_value=30), st.sampled_from(NON_INT_DAYS)),
    st.sampled_from([GOOD_TOKEN, DECLINED_TOKEN, "", " "]),
)
run_action = st.tuples(
    st.just("run"),
    st.one_of(
        st.just(("absent", None)),
        DEC_DATES.map(lambda d: ("date", d)),
        st.sampled_from(INVALID_TODAY).map(lambda s: ("bad_date", s)),
        st.sampled_from(NON_STRING_TODAY).map(lambda v: ("bad_type", v)),
    ),
)
manual_action = st.tuples(
    st.just("manual"),
    st.sampled_from(["M1", "R1", "B1"]),
    st.sampled_from(["MR-12", "MR-20"]),
    st.sampled_from([MONTH, "2026-13"] + NON_STRING_MONTHS),
)
list_action = st.tuples(st.just("list"), st.sampled_from(["R1", "M1", "B1"]))

ACTIONS = st.lists(st.one_of(schedule_action, run_action, manual_action, list_action),
                   min_size=1, max_size=15)


# ---------------------------------------------------------------- checks

def assert_error_shape(resp):
    # backend-design §3: never a 500; every 4xx body is exactly {"detail": <str>}.
    assert resp.status_code != 500, resp.text
    if 400 <= resp.status_code < 500:
        body = resp.json()
        assert set(body) == {"detail"}, body
        assert isinstance(body["detail"], str) and body["detail"], body


def assert_error(resp, status, message):
    # backend-design §3/§4: exact status and exact, case-sensitive message.
    assert resp.status_code == status, (resp.status_code, resp.text)
    assert resp.json() == {"detail": message}


def payments(w):
    resp = w.get(f"/communities/{w.communities['MR']}/payments?month={MONTH}", "M1")
    assert resp.status_code == 200, resp.text  # D8, D23: the manager sees every unit
    return resp.json()


def check_invariants(w, completed_seen):
    """INV-9, INV-13, INV-14 through the API, after every request."""
    rows = payments(w)
    paid_units = [r["unit_id"] for r in rows if r["status"] == "Paid"]
    assert len(paid_units) == len(set(paid_units)), rows  # INV-9: one Paid per unit and month
    for r in rows:
        assert r["amount_cents"] > 0, r                    # INV-14
        assert r["amount_cents"] == DUES_CENTS, r          # S-6 D30: dues never change here
        assert r["billing_month"] == MONTH, r              # INV-14 (and the month filter)
    by_id = {r["id"]: r for r in rows}
    for pid, old in completed_seen.items():               # INV-13: never overwritten or lost
        assert by_id.get(pid) == old, (old, by_id.get(pid))
    for r in rows:
        if r["status"] in ("Paid", "Failed"):
            completed_seen.setdefault(r["id"], r)
    return rows


def expected_schedule_error(method, day, token, has_schedule):
    """backend-design §4/§5 check order (S-6 D22): type, then value rules in field order
    (method, day_of_month, token), then state. None means 201."""
    if not isinstance(day, int) or isinstance(day, bool):
        return 422, "Invalid request body"
    if method not in METHODS:
        return 422, "Unknown method"
    if not 1 <= day <= 28:
        return 422, "Day must be 1 to 28"
    if not token.strip():
        return 422, "Token is required"
    if has_schedule:
        return 409, "Schedule already exists"
    return None


# ---------------------------------------------------------------- the property

@PROPERTY_SETTINGS
@given(actions=ACTIONS)
def test_property_api_inv9_inv13_inv14_hold_after_every_request(actions):
    # Handout 6b; INV-9, INV-12, INV-13, INV-14, INV-16; S-6 D16, D25, D27, D35, D36, D37.
    with fresh_demo_world() as w:
        mr = w.communities["MR"]
        has_schedule = set()
        completed_seen = {}
        rows = check_invariants(w, completed_seen)
        assert rows == []

        for action in actions:
            kind = action[0]

            if kind == "schedule":  # AC-18, INV-6, INV-7, INV-8
                _, user, method, day, token = action
                resp = w.post(f"/communities/{mr}/payment-schedules", user,
                              json={"method": method, "day_of_month": day, "token": token})
                assert_error_shape(resp)
                expected = expected_schedule_error(method, day, token, user in has_schedule)
                if expected is None:
                    assert resp.status_code == 201, resp.text
                    body = resp.json()
                    assert "token" not in body  # INV-8
                    assert body["unit_id"] == w.units[UNITS[user]]
                    assert body["method"] == method and body["day_of_month"] == day
                    has_schedule.add(user)
                else:
                    assert_error(resp, *expected)

            elif kind == "run":  # D36
                _, (today_kind, today) = action
                body = {} if today_kind == "absent" else {"today": today}
                resp = w.post("/payment-runs", "M1", json=body)
                assert_error_shape(resp)
                if today_kind == "bad_type":
                    assert_error(resp, 422, "Invalid request body")
                elif today_kind == "bad_date":
                    assert_error(resp, 422, "Invalid date")
                else:
                    assert resp.status_code == 200, resp.text  # sequential: no 409 lock
                    result = resp.json()
                    assert set(result) == {"charged", "failed", "skipped"}  # RunResultOut, D16
                    assert all(type(v) is int and v >= 0 for v in result.values()), result

            elif kind == "manual":  # D37, INV-12, INV-17
                _, user, unit, month = action
                before = payments(w)
                resp = w.post(f"/communities/{mr}/units/{w.units[unit]}/manual-payments", user,
                              json={"billing_month": month})
                assert_error_shape(resp)
                unit_rows = [r for r in before if r["unit_id"] == w.units[unit]]
                if user != "M1":
                    assert_error(resp, 404, "Not found")  # D37 step 3: role before body
                elif not isinstance(month, str):
                    assert_error(resp, 422, "Invalid request body")
                elif month != MONTH:
                    assert_error(resp, 422, "Invalid billing month")
                elif any(r["status"] == "Paid" for r in unit_rows):
                    assert_error(resp, 409, "Payment already recorded")  # D27, INV-12
                elif any(r["status"] == "Pending" for r in unit_rows):
                    assert_error(resp, 409, "Scheduled payment is pending")  # OQ5, INV-12
                else:
                    assert resp.status_code == 201, resp.text  # D27: none or only Failed
                    body = resp.json()
                    assert body["unit_id"] == w.units[unit]
                    assert body["billing_month"] == MONTH
                    assert body["status"] == "Paid" and body["method"] == "manual"
                    assert body["attempt"] == 1 and body["amount_cents"] == DUES_CENTS  # D30

            else:  # "list": INV-16, OQ4
                _, user = action
                resp = w.get(f"/communities/{mr}/payments?month={MONTH}", user)
                assert_error_shape(resp)
                if user == "B1":
                    assert_error(resp, 404, "Not found")  # OQ4: board members get 404
                else:
                    assert resp.status_code == 200, resp.text
                    if user == "R1":  # INV-16: only the resident's own unit
                        assert all(r["unit_id"] == w.units["MR-12"] for r in resp.json())

            check_invariants(w, completed_seen)
