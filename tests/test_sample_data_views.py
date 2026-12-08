"""T2 inspection views: tests written from docs/sample-data.md before SQL."""
import json

import psycopg
from psycopg import sql
import pytest


VIEW_COLUMNS = {
    "v_people_and_roles": [
        ("user_id", "bigint"), ("community_id", "bigint"),
        ("community_name", "text"), ("role", "text"),
        ("unit_id", "bigint"), ("unit_label", "text"),
    ],
    "v_requests_by_community": [
        ("request_id", "bigint"), ("community_id", "bigint"),
        ("community_name", "text"), ("unit_id", "bigint"),
        ("unit_label", "text"), ("category", "text"), ("status", "text"),
        ("created_at", "text"), ("last_changed_at", "text"),
    ],
    "v_payments_by_month": [
        ("payment_id", "bigint"), ("community_id", "bigint"),
        ("community_name", "text"), ("unit_id", "bigint"),
        ("unit_label", "text"), ("billing_month", "text"),
        ("method", "text"), ("status", "text"),
        ("amount_cents", "bigint"), ("attempt", "integer"),
    ],
}


@pytest.fixture
def view_data(db_schema):
    """Dedicated SQL fixtures from the documented table/view contract."""
    from app import db

    db.init_db()
    with db.connect() as conn:
        def insert(statement, args=()):
            return conn.execute(statement, args).fetchone()["id"]

        alpha = insert(
            "INSERT INTO communities (name) VALUES (%s) RETURNING id", ("Alpha",),
        )
        beta = insert(
            "INSERT INTO communities (name) VALUES (%s) RETURNING id", ("Beta",),
        )
        ua = insert(
            "INSERT INTO units (community_id, label) VALUES (%s, %s) RETURNING id",
            (alpha, "A1"),
        )
        ub = insert(
            "INSERT INTO units (community_id, label) VALUES (%s, %s) RETURNING id",
            (beta, "B2"),
        )
        people = {
            name: insert("INSERT INTO users DEFAULT VALUES RETURNING id")
            for name in ("resident_a", "resident_b", "manager", "board", "unassigned")
        }
        for user, community, role, unit in [
            (people["resident_a"], alpha, "resident", ua),
            (people["resident_b"], beta, "resident", ub),
            (people["manager"], alpha, "manager", None),
            (people["manager"], beta, "manager", None),
            (people["board"], alpha, "board_member", None),
        ]:
            conn.execute(
                "INSERT INTO memberships (user_id, community_id, role, unit_id) "
                "VALUES (%s, %s, %s, %s)", (user, community, role, unit),
            )
        requests = []
        for community, unit, user, status, created in [
            (alpha, ua, people["resident_a"], "Resolved", "2026-12-01T10:00:00Z"),
            (beta, ub, people["resident_b"], "Open", "2026-12-02T11:00:00Z"),
        ]:
            requests.append(insert(
                "INSERT INTO requests "
                "(community_id, unit_id, submitted_by, category, description, status, created_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id",
                (community, unit, user, "Plumbing", "T2 fixture", status, created),
            ))
        # IDs establish history order; timestamps deliberately run backward.
        for old, new, changed in [
            ("Open", "In progress", "2026-12-10T10:00:00Z"),
            ("In progress", "Resolved", "2026-12-09T10:00:00Z"),
        ]:
            conn.execute(
                "INSERT INTO request_status_changes "
                "(request_id, from_status, to_status, changed_by, changed_at) "
                "VALUES (%s, %s, %s, %s, %s)",
                (requests[0], old, new, people["manager"], changed),
            )
        payments = []
        for unit, month, method, status, amount, attempt in [
            (ua, "2026-12", "debit", "Failed", 10000, 1),
            (ua, "2026-12", "debit", "Paid", 18500, 2),
            (ub, "2026-12", "ach", "Pending", 20000, 1),
            (ub, "2026-11", "manual", "Paid", 7000, 1),
        ]:
            payments.append(insert(
                "INSERT INTO payments "
                "(unit_id, billing_month, amount_cents, method, status, attempt, "
                "idempotency_key, processor_id, created_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id",
                (unit, month, amount, method, status, attempt,
                 f"T2-secret-key-{len(payments)}", "T2-secret-processor",
                 "2026-12-01T00:00:00Z"),
            ))
        conn.execute(
            "INSERT INTO schedules (unit_id, method, day_of_month, token, created_at) "
            "VALUES (%s, %s, %s, %s, %s)",
            (ua, "debit", 5, "T2-secret-token", "2026-12-01T00:00:00Z"),
        )
    return dict(
        alpha=alpha, beta=beta, ua=ua, ub=ub, people=people,
        requests=requests, payments=payments,
    )


@pytest.mark.parametrize("view", list(VIEW_COLUMNS))
def test_t2_exact_view_columns_types_and_no_sensitive_columns(db_schema, view):
    from app import db

    db.init_db()
    with db.connect() as conn:
        columns = conn.execute(
            "SELECT column_name, data_type FROM information_schema.columns "
            "WHERE table_schema = %s AND table_name = %s ORDER BY ordinal_position",
            (db_schema, view),
        ).fetchall()
        metadata = conn.execute(
            "SELECT is_updatable, is_insertable_into FROM information_schema.views "
            "WHERE table_schema = %s AND table_name = %s", (db_schema, view),
        ).fetchone()
    assert [(r["column_name"], r["data_type"]) for r in columns] == VIEW_COLUMNS[view]
    assert metadata == {"is_updatable": "NO", "is_insertable_into": "NO"}


@pytest.mark.parametrize("view", list(VIEW_COLUMNS))
def test_t2_empty_views_exist_and_return_no_rows(db_schema, view):
    from app import db

    db.init_db()
    with db.connect() as conn:
        assert conn.execute(
            sql.SQL("SELECT * FROM {}").format(sql.Identifier(view))
        ).fetchall() == []


def test_t2_people_memberships_null_units_and_unassigned_user(view_data):
    from app import db

    d = view_data
    p = d["people"]
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT * FROM v_people_and_roles ORDER BY user_id, community_id"
        ).fetchall()
    assert rows == [
        dict(user_id=p["resident_a"], community_id=d["alpha"],
             community_name="Alpha", role="resident", unit_id=d["ua"], unit_label="A1"),
        dict(user_id=p["resident_b"], community_id=d["beta"],
             community_name="Beta", role="resident", unit_id=d["ub"], unit_label="B2"),
        dict(user_id=p["manager"], community_id=d["alpha"],
             community_name="Alpha", role="manager", unit_id=None, unit_label=None),
        dict(user_id=p["manager"], community_id=d["beta"],
             community_name="Beta", role="manager", unit_id=None, unit_label=None),
        dict(user_id=p["board"], community_id=d["alpha"],
             community_name="Alpha", role="board_member", unit_id=None, unit_label=None),
        dict(user_id=p["unassigned"], community_id=None,
             community_name=None, role=None, unit_id=None, unit_label=None),
    ]


def test_t2_requests_use_latest_history_id_with_creation_fallback(view_data):
    from app import db

    d = view_data
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT * FROM v_requests_by_community ORDER BY request_id"
        ).fetchall()
    assert rows == [
        dict(request_id=d["requests"][0], community_id=d["alpha"],
             community_name="Alpha", unit_id=d["ua"], unit_label="A1",
             category="Plumbing", status="Resolved", created_at="2026-12-01T10:00:00Z",
             last_changed_at="2026-12-09T10:00:00Z"),
        dict(request_id=d["requests"][1], community_id=d["beta"],
             community_name="Beta", unit_id=d["ub"], unit_label="B2",
             category="Plumbing", status="Open", created_at="2026-12-02T11:00:00Z",
             last_changed_at="2026-12-02T11:00:00Z"),
    ]


def test_t2_payments_preserve_attempts_status_amounts_and_paid_only_totals(view_data):
    from app import db

    d = view_data
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT * FROM v_payments_by_month ORDER BY payment_id"
        ).fetchall()
        totals = conn.execute(
            "SELECT community_id, community_name, billing_month, "
            "SUM(amount_cents) AS paid_cents FROM v_payments_by_month "
            "WHERE status = %s GROUP BY community_id, community_name, billing_month "
            "ORDER BY community_id, billing_month", ("Paid",),
        ).fetchall()
    assert rows == [
        dict(payment_id=d["payments"][0], community_id=d["alpha"],
             community_name="Alpha", unit_id=d["ua"], unit_label="A1",
             billing_month="2026-12", method="debit", status="Failed",
             amount_cents=10000, attempt=1),
        dict(payment_id=d["payments"][1], community_id=d["alpha"],
             community_name="Alpha", unit_id=d["ua"], unit_label="A1",
             billing_month="2026-12", method="debit", status="Paid",
             amount_cents=18500, attempt=2),
        dict(payment_id=d["payments"][2], community_id=d["beta"],
             community_name="Beta", unit_id=d["ub"], unit_label="B2",
             billing_month="2026-12", method="ach", status="Pending",
             amount_cents=20000, attempt=1),
        dict(payment_id=d["payments"][3], community_id=d["beta"],
             community_name="Beta", unit_id=d["ub"], unit_label="B2",
             billing_month="2026-11", method="manual", status="Paid",
             amount_cents=7000, attempt=1),
    ]
    assert totals == [
        dict(community_id=d["alpha"], community_name="Alpha",
             billing_month="2026-12", paid_cents=18500),
        dict(community_id=d["beta"], community_name="Beta",
             billing_month="2026-11", paid_cents=7000),
    ]


def test_t2_no_secret_fixture_values_in_any_view(view_data):
    from app import db

    with db.connect() as conn:
        for view in VIEW_COLUMNS:
            rows = conn.execute(
                sql.SQL("SELECT * FROM {}").format(sql.Identifier(view))
            ).fetchall()
            assert "T2-secret" not in json.dumps(rows)


@pytest.mark.parametrize("view", list(VIEW_COLUMNS))
@pytest.mark.parametrize("operation", ["insert", "update", "delete"])
def test_t2_views_reject_all_write_operations(view_data, view, operation):
    from app import db

    first_column = VIEW_COLUMNS[view][0][0]
    if operation == "insert":
        query = sql.SQL("INSERT INTO {} DEFAULT VALUES").format(sql.Identifier(view))
    elif operation == "update":
        query = sql.SQL("UPDATE {} SET {} = {}").format(
            sql.Identifier(view), sql.Identifier(first_column),
            sql.Identifier(first_column),
        )
    else:
        query = sql.SQL("DELETE FROM {}").format(sql.Identifier(view))
    with pytest.raises(psycopg.errors.ObjectNotInPrerequisiteState):
        with db.connect() as conn:
            conn.execute(query)


def test_t2_reinitialization_preserves_view_results_and_base_rows(view_data):
    from app import db

    def snapshot():
        with db.connect() as conn:
            return {
                view: conn.execute(
                    sql.SQL("SELECT * FROM {} ORDER BY 1, 2").format(sql.Identifier(view))
                ).fetchall()
                for view in VIEW_COLUMNS
            }

    before = snapshot()
    db.init_db()
    db.init_db()
    assert snapshot() == before
    with db.connect() as conn:
        assert conn.execute("SELECT count(*) AS n FROM payments").fetchone()["n"] == 4
        assert conn.execute(
            "SELECT count(*) AS n FROM request_status_changes"
        ).fetchone()["n"] == 2
