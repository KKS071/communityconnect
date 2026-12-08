"""S-19 D1–D11, section 4; AC-60–64; backend INV-77–82.

Expected values derive from the committed contract, never application source.
Raw SQL creates contract-valid fixtures without exercising aggregate implementation.
"""
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from psycopg import sql as pg_sql

from tests.helpers import _connect

PATH = "/admin/estate-summary"
NOW = datetime(2026, 12, 8, 12, 0, 0, 987654, tzinfo=timezone.utc)


def sql(statement, params=()):
    with _connect() as conn:
        return conn.execute(statement, params).fetchall()


def summary(world, client=None, query=""):
    response = (client or world.client).get(PATH + query, headers=world.h("ADMIN"))
    assert response.status_code == 200, response.text
    return response.json()


def payment(unit, month, amount, method="debit", status="Paid"):
    sql(
        """INSERT INTO payments
           (unit_id, billing_month, amount_cents, method, status, attempt,
            idempotency_key, processor_id, created_at)
           VALUES (%s,%s,%s,%s,%s,1,%s,%s,%s) RETURNING id""",
        (unit, month, amount, method, status,
         f"fixture:{unit}:{month}:{status}",
         None if method == "manual" else "private-processor",
         "2026-12-01T00:00:00Z"),
    )


def request(world, status, age, community="MR", unit="MR-12"):
    created = NOW.replace(microsecond=0) - timedelta(days=age)
    return sql(
        """INSERT INTO requests
           (community_id,unit_id,submitted_by,category,description,status,created_at)
           VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
        (world.communities[community], world.units[unit], world.users["R1"],
         "Fixture", "private request description", status,
         created.strftime("%Y-%m-%dT%H:%M:%SZ")),
    )[0][0]


@pytest.fixture
def estate(world, monkeypatch):
    from app import clock, settings

    monkeypatch.setattr(clock, "now", lambda: NOW)
    monkeypatch.setattr(settings, "ESTATE_REQUEST_AGE_BUCKET_DAYS", (7, 30))
    sql("DELETE FROM units WHERE id=%s RETURNING id", (world.units["MR-14"],))
    sql(
        """UPDATE memberships SET user_id=%s
           WHERE user_id=%s AND community_id=%s RETURNING user_id""",
        (world.users["R1"], world.users["R2"], world.communities["PH"]),
    )
    sql(
        """INSERT INTO memberships (user_id,community_id,role)
           VALUES (%s,%s,'admin'),(%s,%s,'manager') RETURNING user_id""",
        (world.users["ADMIN"], world.communities["PH"],
         world.users["ADMIN"], world.communities["EC"]),
    )
    return world


@pytest.mark.parametrize("headers", [
    {}, {"X-User-Id": "bad"}, {"X-User-Id": "999999999"},
    [("X-User-Id", "1"), ("X-User-Id", "2")],
])
def test_ac60_invalid_callers_retain_exact_401(world, headers):
    response = world.client.get(PATH, headers=headers)
    assert response.status_code == 401
    assert response.json() == {"detail": "Unknown user"}


@pytest.mark.parametrize("user", ["R1", "M1", "B1", "NOBODY"])
def test_ac60_authenticated_nonadmins_get_exact_404(world, user):
    response = world.get(PATH, user)
    assert response.status_code == 404
    assert response.json() == {"detail": "Not found"}


def test_ac60_ac61_mixed_roles_scope_distinct_counts_and_empty_rows(estate):
    w = estate
    empty = sql("INSERT INTO communities(name) VALUES (%s) RETURNING id",
                ("Empty estate community",))[0][0]
    sql("""INSERT INTO memberships(user_id,community_id,role)
           VALUES (%s,%s,'admin') RETURNING user_id""", (w.users["ADMIN"], empty))
    request(w, "Open", 0, "EC", "EC-5")
    payment(w.units["EC-5"], "2025-12", 99999)
    body = summary(w, query=f"?community_id={w.communities['EC']}&user_id=1")
    rows = body["communities"]
    assert [r["community_id"] for r in rows] == [w.communities["MR"], w.communities["PH"], empty]
    assert [r["community_name"] for r in rows] == ["Mountain Ridge", "Pine Hollow", "Empty estate community"]
    assert [(r["unit_count"], r["resident_count"]) for r in rows] == [(2, 2), (1, 1), (0, 0)]
    assert body["totals"]["community_count"] == 3
    assert body["totals"]["unit_count"] == 3
    assert body["totals"]["resident_count"] == 2
    assert body["totals"]["requests_by_status"] == {"open": 0, "in_progress": 0, "resolved": 0}
    assert body["totals"]["paid_cents"] == 0
    assert body["paid_by_month"] == []
    for row in rows:
        assert row["paid_cents"] == 0
        assert row["paid_by_month"] == []
        assert row["requests_by_status"] == {"open": 0, "in_progress": 0, "resolved": 0}
        assert row["requests_by_age"] == [
            {"min_days": 0, "max_days_exclusive": 7, "count": 0},
            {"min_days": 7, "max_days_exclusive": 30, "count": 0},
            {"min_days": 30, "max_days_exclusive": None, "count": 0},
        ]


def test_ac62_boundaries_future_resolved_and_runtime_setting(estate, monkeypatch):
    from app import settings

    for status, age in [
        ("Open", 0), ("Open", 6), ("Open", 7), ("In progress", 29),
        ("In progress", 30), ("In progress", -1), ("Resolved", 100),
    ]:
        request(estate, status, age)
    body = summary(estate)
    assert body["as_of"] == "2026-12-08T12:00:00Z"
    assert body["totals"]["requests_by_status"] == {"open": 3, "in_progress": 3, "resolved": 1}
    assert body["totals"]["requests_by_age"] == [
        {"min_days": 0, "max_days_exclusive": 7, "count": 3},
        {"min_days": 7, "max_days_exclusive": 30, "count": 2},
        {"min_days": 30, "max_days_exclusive": None, "count": 1},
    ]
    assert body["communities"][0]["requests_by_age"] == body["totals"]["requests_by_age"]
    monkeypatch.setattr(settings, "ESTATE_REQUEST_AGE_BUCKET_DAYS", (1, 8))
    assert summary(estate)["totals"]["requests_by_age"] == [
        {"min_days": 0, "max_days_exclusive": 1, "count": 2},
        {"min_days": 1, "max_days_exclusive": 8, "count": 2},
        {"min_days": 8, "max_days_exclusive": None, "count": 2},
    ]


@pytest.mark.parametrize("bounds", [(), (0,), (-1,), (7, 7), (30, 7), (7.5,), (True,)])
def test_ac62_invalid_bucket_configuration_is_internal_error(estate, monkeypatch, bounds):
    from app import settings
    from app.main import create_app

    monkeypatch.setattr(settings, "ESTATE_REQUEST_AGE_BUCKET_DAYS", bounds)
    client = TestClient(create_app(), raise_server_exceptions=False)
    response = client.get(PATH, headers=estate.h("ADMIN"))
    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}


def test_ac63_paid_methods_billing_axis_and_join_fanout(estate):
    w = estate
    payment(w.units["MR-12"], "2026-01", 10000)
    payment(w.units["MR-12"], "2026-03", 20000, "manual")
    payment(w.units["PH-3"], "2026-03", 5000, "ach")
    payment(w.units["MR-20"], "2025-01", 70000, status="Pending")
    payment(w.units["MR-20"], "2027-01", 80000, status="Failed")
    payment(w.units["EC-5"], "2025-12", 99999)
    for age in (0, 7, 30):
        request(w, "Open", age)
    body = summary(w)
    assert body["totals"]["paid_cents"] == 35000
    assert body["totals"]["unit_count"] == 3
    assert body["totals"]["resident_count"] == 2
    assert body["totals"]["requests_by_status"]["open"] == 3
    assert body["paid_by_month"] == [
        {"billing_month": "2026-01", "amount_cents": 10000},
        {"billing_month": "2026-02", "amount_cents": 0},
        {"billing_month": "2026-03", "amount_cents": 25000},
    ]
    a, b = body["communities"]
    assert (a["paid_cents"], b["paid_cents"]) == (30000, 5000)
    assert a["paid_by_month"] == [
        {"billing_month": "2026-01", "amount_cents": 10000},
        {"billing_month": "2026-02", "amount_cents": 0},
        {"billing_month": "2026-03", "amount_cents": 20000},
    ]
    assert b["paid_by_month"] == [
        {"billing_month": "2026-01", "amount_cents": 0},
        {"billing_month": "2026-02", "amount_cents": 0},
        {"billing_month": "2026-03", "amount_cents": 5000},
    ]


def test_ac63_stored_year_zero_and_future_months_are_supported(estate):
    payment(estate.units["MR-12"], "0000-12", 100)
    payment(estate.units["PH-3"], "0001-02", 200)
    assert summary(estate)["paid_by_month"] == [
        {"billing_month": "0000-12", "amount_cents": 100},
        {"billing_month": "0001-01", "amount_cents": 0},
        {"billing_month": "0001-02", "amount_cents": 200},
    ]
    sql("DELETE FROM payments RETURNING id")
    payment(estate.units["MR-12"], "2099-01", 300, "manual")
    assert summary(estate)["paid_by_month"] == [{"billing_month": "2099-01", "amount_cents": 300}]


def _snapshot():
    tables = ("communities", "units", "users", "memberships", "requests",
              "request_status_changes", "schedules", "payments")
    with _connect() as conn:
        result = {}
        for table in tables:
            keys = ("user_id", "community_id") if table == "memberships" else ("id",)
            query = pg_sql.SQL("SELECT * FROM {} ORDER BY {}").format(
                pg_sql.Identifier(table),
                pg_sql.SQL(", ").join(pg_sql.Identifier(key) for key in keys),
            )
            result[table] = conn.execute(query).fetchall()
        return result


def _exact_fields(body):
    assert set(body) == {"as_of", "totals", "communities", "paid_by_month"}
    assert set(body["totals"]) == {
        "community_count", "unit_count", "resident_count", "requests_by_status",
        "requests_by_age", "paid_cents",
    }
    for row in body["communities"]:
        assert set(row) == {
            "community_id", "community_name", "unit_count", "resident_count",
            "requests_by_status", "requests_by_age", "paid_cents", "paid_by_month",
        }
    for item in [body["totals"], *body["communities"]]:
        assert set(item["requests_by_status"]) == {"open", "in_progress", "resolved"}
        for bucket in item["requests_by_age"]:
            assert set(bucket) == {"min_days", "max_days_exclusive", "count"}
        assert all(type(v) is int and v >= 0 for v in item["requests_by_status"].values())
    for series in [body["paid_by_month"], *(c["paid_by_month"] for c in body["communities"])]:
        for item in series:
            assert set(item) == {"billing_month", "amount_cents"}
            assert type(item["amount_cents"]) is int


def test_ac64_refresh_restart_exact_safe_fields_and_no_persisted_writes(estate, monkeypatch):
    from app import clock
    from app.main import create_app

    calls = []

    def now():
        calls.append(True)
        return NOW

    monkeypatch.setattr(clock, "now", now)
    request(estate, "Open", 7)
    payment(estate.units["MR-12"], "2026-01", 100)
    before = _snapshot()
    first = summary(estate)
    assert len(calls) == 1
    assert _snapshot() == before
    _exact_fields(first)
    assert "private" not in str(first)
    sql("UPDATE requests SET status='Resolved' RETURNING id")
    payment(estate.units["PH-3"], "2026-02", 200, "manual")
    second = summary(estate)
    assert second["totals"]["requests_by_status"] == {"open": 0, "in_progress": 0, "resolved": 1}
    assert second["totals"]["paid_cents"] == 300
    assert second["totals"]["requests_by_age"] == [
        {"min_days": 0, "max_days_exclusive": 7, "count": 0},
        {"min_days": 7, "max_days_exclusive": 30, "count": 0},
        {"min_days": 30, "max_days_exclusive": None, "count": 0},
    ]
    persisted = _snapshot()
    restarted = summary(estate, client=TestClient(create_app()))
    assert restarted == second
    assert _snapshot() == persisted
    _exact_fields(restarted)
