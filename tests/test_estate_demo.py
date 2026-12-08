"""S-19 D18–D21 and AC-66: opt-in standard-demo admin provisioning."""
import importlib.util
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import psycopg
import pytest
from fastapi.testclient import TestClient

from tests.helpers import _connect

UNSAFE = "Demo admin provisioning requires demo mode and fake processor"
UNSUPPORTED = "Unsupported demo layout"
BASE_MEMBERSHIPS = [
    (1, 1, "resident", 1), (2, 2, "resident", 4), (3, 1, "resident", 2),
    (4, 3, "resident", 5), (5, 1, "resident", 3), (6, 1, "manager", None),
    (6, 2, "manager", None), (7, 3, "manager", None), (8, 1, "board_member", None),
]


def sql(statement, params=()):
    with _connect() as conn:
        return conn.execute(statement, params).fetchall()


def users_and_memberships():
    return (
        sql("SELECT id FROM users ORDER BY id"),
        sql("""SELECT user_id,community_id,role,unit_id
               FROM memberships ORDER BY user_id,community_id"""),
    )


@pytest.fixture
def demo(db_schema, monkeypatch):
    from app import settings
    from app.main import create_app

    monkeypatch.setattr(settings, "DEMO_MODE", True)
    monkeypatch.setattr(settings, "PROCESSOR", "fake")
    TestClient(create_app())
    with _connect() as conn:
        for name in ("Mountain Ridge", "Pine Hollow", "Elm Court"):
            conn.execute("INSERT INTO communities(name) VALUES (%s)", (name,))
        for community, label in ((1, "12"), (1, "20"), (1, "14"), (2, "3"), (3, "5")):
            conn.execute("INSERT INTO units(community_id,label) VALUES (%s,%s)", (community, label))
        for _ in range(8):
            conn.execute("INSERT INTO users DEFAULT VALUES")
        for membership in BASE_MEMBERSHIPS:
            conn.execute(
                """INSERT INTO memberships(user_id,community_id,role,unit_id)
                   VALUES (%s,%s,%s,%s)""", membership)


def cli():
    path = Path(__file__).resolve().parents[1] / "scripts" / "add_demo_admin.py"
    spec = importlib.util.spec_from_file_location("estate_demo_admin_cli", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("demo_mode,processor", [(False, "fake"), (True, "real"), (False, "real")])
def test_ac66_unsafe_settings_refused_before_initialization(db_schema, monkeypatch, demo_mode, processor):
    from app import seed, settings

    monkeypatch.setattr(settings, "DEMO_MODE", demo_mode)
    monkeypatch.setattr(settings, "PROCESSOR", processor)
    with pytest.raises(ValueError) as error:
        seed.provision_demo_admin()
    assert str(error.value) == UNSAFE
    with psycopg.connect(settings.DATABASE_URL) as conn:
        assert conn.execute("SELECT to_regnamespace(%s)", (settings.DATABASE_SCHEMA,)).fetchone()[0] is None


def test_ac66_standard_demo_preserved_idempotent_and_concurrent(demo):
    from app import seed

    sql("""INSERT INTO requests
           (community_id,unit_id,submitted_by,category,description,status,created_at)
           VALUES (1,1,1,'Fixture','Retain me','Resolved','2026-01-01T00:00:00Z') RETURNING id""")
    sql("""INSERT INTO schedules(unit_id,method,day_of_month,token,active,created_at)
           VALUES (1,'debit',5,'private-token',true,'2026-01-01T00:00:00Z') RETURNING id""")
    sql("""INSERT INTO payments
           (unit_id,billing_month,amount_cents,method,status,attempt,idempotency_key,created_at)
           VALUES (1,'2026-01',100,'manual','Paid',1,'retain-payment','2026-01-01T00:00:00Z') RETURNING id""")
    before_rows = {
        table: sql(psycopg.sql.SQL("SELECT * FROM {} ORDER BY id").format(psycopg.sql.Identifier(table)))
        for table in ("communities", "units", "requests", "schedules", "payments")
    }
    base_users, base_memberships = users_and_memberships()
    assert base_users == [(i,) for i in range(1, 9)]
    assert base_memberships == BASE_MEMBERSHIPS
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(lambda _: seed.provision_demo_admin(), range(2))) == [9, 9]
    assert seed.provision_demo_admin() == 9
    users, memberships = users_and_memberships()
    assert users == [(i,) for i in range(1, 10)]
    assert memberships == BASE_MEMBERSHIPS + [(9, 1, "admin", None), (9, 2, "admin", None)]
    for table, rows in before_rows.items():
        query = psycopg.sql.SQL("SELECT * FROM {} ORDER BY id").format(psycopg.sql.Identifier(table))
        assert sql(query) == rows


@pytest.mark.parametrize("mutation", [
    "UPDATE communities SET name='Renamed' WHERE id=1",
    "UPDATE units SET label='Other' WHERE id=1",
    "UPDATE memberships SET role='manager',unit_id=NULL WHERE user_id=1",
    "DELETE FROM memberships WHERE user_id=8",
    "INSERT INTO users DEFAULT VALUES",
    "SELECT setval(pg_get_serial_sequence('users','id'),7,true)",
    "SELECT setval(pg_get_serial_sequence('users','id'),8,false)",
    "SELECT setval(pg_get_serial_sequence('users','id'),10,true)",
])
def test_ac66_unsupported_layout_refused_without_inserts(demo, mutation):
    from app import seed

    with _connect() as conn:
        conn.execute(mutation)
    before = users_and_memberships()
    with pytest.raises(ValueError) as error:
        seed.provision_demo_admin()
    assert str(error.value) == UNSUPPORTED
    assert users_and_memberships() == before


def test_ac66_existing_admin_requires_exact_memberships_and_sequence(demo):
    from app import seed

    assert seed.provision_demo_admin() == 9
    sql("""INSERT INTO memberships(user_id,community_id,role)
           VALUES (9,3,'admin') RETURNING user_id""")
    before = users_and_memberships()
    with pytest.raises(ValueError) as error:
        seed.provision_demo_admin()
    assert str(error.value) == UNSUPPORTED
    assert users_and_memberships() == before


def test_ac66_cli_success_outputs_identity_and_scoped_communities(demo, capsys):
    assert cli().main([]) == 0
    captured = capsys.readouterr()
    assert "ADMIN user_id=9" in captured.out.splitlines()
    assert "Mountain Ridge" in captured.out
    assert "Pine Hollow" in captured.out
    assert "Elm Court" not in captured.out
    assert captured.err == ""


@pytest.mark.parametrize("unsafe", [False, True])
def test_ac66_cli_errors_use_stderr_and_exit_one(demo, monkeypatch, capsys, unsafe):
    from app import settings

    if unsafe:
        monkeypatch.setattr(settings, "DEMO_MODE", False)
    else:
        sql("DELETE FROM memberships WHERE user_id=8 RETURNING user_id")
    before = users_and_memberships()
    assert cli().main([]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert (UNSAFE if unsafe else UNSUPPORTED) in captured.err
    assert users_and_memberships() == before
