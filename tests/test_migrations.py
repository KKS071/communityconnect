"""T1 / ADR 0010: shared migrations, S-1 D16 and D18.

Written from the accepted design before migration implementation. Expected
application columns come from backend contract section 1.
"""
from pathlib import Path

import pytest


EXPECTED_COLUMNS = {
    "communities": {"id": "bigint", "name": "text", "dues_amount_cents": "bigint"},
    "units": {"id": "bigint", "community_id": "bigint", "label": "text"},
    "users": {"id": "bigint"},
    "memberships": {
        "user_id": "bigint", "community_id": "bigint",
        "role": "text", "unit_id": "bigint",
    },
    "requests": {
        "id": "bigint", "community_id": "bigint", "unit_id": "bigint",
        "submitted_by": "bigint", "category": "text", "description": "text",
        "status": "text", "created_at": "text", "related_request_id": "bigint",
    },
    "request_status_changes": {
        "id": "bigint", "request_id": "bigint", "from_status": "text",
        "to_status": "text", "changed_by": "bigint", "changed_at": "text",
    },
    "schedules": {
        "id": "bigint", "unit_id": "bigint", "method": "text",
        "day_of_month": "integer", "token": "text",
        "active": "boolean", "created_at": "text",
    },
    "payments": {
        "id": "bigint", "unit_id": "bigint", "billing_month": "text",
        "amount_cents": "bigint", "method": "text", "status": "text",
        "attempt": "integer", "idempotency_key": "text",
        "processor_id": "text", "created_at": "text", "failed_on": "text",
    },
}


def _master(tmp_path, files):
    path = tmp_path / "db.changelog-master.yaml"
    lines = ["databaseChangeLog:"]
    for filename, contents in files:
        lines += [
            "  - include:",
            f"      file: {filename}",
            "      relativeToChangelogFile: true",
        ]
        if contents is not None:
            (tmp_path / filename).write_text(contents)
    path.write_text("\n".join(lines) + "\n")
    return path


def test_t1_expected_application_tables_columns_and_types(db_schema):
    from app import db

    db.init_db()
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT c.table_name, c.column_name, c.data_type "
            "FROM information_schema.columns c "
            "JOIN information_schema.tables t ON t.table_schema = c.table_schema "
            "AND t.table_name = c.table_name "
            "WHERE c.table_schema = %s AND t.table_type = 'BASE TABLE'",
            (db_schema,),
        ).fetchall()
    actual = {}
    for row in rows:
        actual.setdefault(row["table_name"], {})[row["column_name"]] = row["data_type"]
    assert actual == EXPECTED_COLUMNS


def test_t1_reinitialization_preserves_rows_and_identity(db_schema):
    from app import db

    db.init_db()
    with db.connect() as conn:
        first = conn.execute(
            "INSERT INTO communities (name) VALUES (%s) RETURNING id",
            ("T1 retained",),
        ).fetchone()["id"]
    db.init_db()
    with db.connect() as conn:
        assert conn.execute("SELECT id, name FROM communities").fetchall() == [
            {"id": first, "name": "T1 retained"},
        ]
        second = conn.execute(
            "INSERT INTO communities (name) VALUES (%s) RETURNING id",
            ("T1 next",),
        ).fetchone()["id"]
    assert second > first


def test_t1_schema_selection_is_resolved_at_call_time(db_schema, monkeypatch):
    from app import db, settings
    from psycopg import sql

    other = db_schema + "_other"
    db.init_db()
    with db.connect() as conn:
        conn.execute(
            "INSERT INTO communities (name) VALUES (%s)", ("First schema",),
        )
    try:
        monkeypatch.setattr(settings, "DATABASE_SCHEMA", other)
        db.init_db()
        with db.connect() as conn:
            assert conn.execute(
                "SELECT count(*) AS n FROM communities"
            ).fetchone()["n"] == 0
            conn.execute(
                "INSERT INTO communities (name) VALUES (%s)", ("Second schema",),
            )
        monkeypatch.setattr(settings, "DATABASE_SCHEMA", db_schema)
        with db.connect() as conn:
            assert conn.execute("SELECT name FROM communities").fetchall() == [
                {"name": "First schema"},
            ]
    finally:
        monkeypatch.setattr(settings, "DATABASE_SCHEMA", db_schema)
        with db.connect() as conn:
            conn.execute(
                sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(
                    sql.Identifier(other)
                )
            )


def test_t1_repository_master_and_formatted_sql_exist():
    root = Path(__file__).resolve().parents[1]
    master = root / "db/changelog/db.changelog-master.yaml"
    baseline = root / "db/changelog/sql/001-baseline.sql"
    assert master.is_file()
    assert "sql/001-baseline.sql" in master.read_text()
    content = baseline.read_text()
    assert content.startswith("--liquibase formatted sql")
    assert "--changeset " in content
    assert "--rollback " in content


def test_t1_master_order_forward_changesets_and_no_rollback(
    db_schema, tmp_path, monkeypatch,
):
    from app import db

    master = _master(tmp_path, [
        (
            "z-first.sql",
            "--liquibase formatted sql\n"
            "--changeset tests:first\n"
            "CREATE TABLE migration_probe (value INTEGER);\n"
            "--rollback DROP TABLE migration_probe;\n"
            "--changeset tests:second\n"
            "INSERT INTO migration_probe VALUES (1);\n"
            "--rollback DELETE FROM migration_probe;\n",
        ),
        (
            "a-second.sql",
            "--liquibase formatted sql\n"
            "--changeset tests:third\n"
            "UPDATE migration_probe SET value = value + 1;\n"
            "--rollback DROP TABLE migration_probe;\n",
        ),
    ])
    monkeypatch.setattr(db, "_CHANGELOG_MASTER", master)
    db.init_db()
    with db.connect() as conn:
        assert conn.execute(
            "SELECT value FROM migration_probe"
        ).fetchall() == [{"value": 2}]
        assert conn.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = %s", (db_schema,),
        ).fetchall() == [{"table_name": "migration_probe"}]


def test_t1_missing_include_fails(db_schema, tmp_path, monkeypatch):
    from app import db

    monkeypatch.setattr(
        db, "_CHANGELOG_MASTER",
        _master(tmp_path, [("missing.sql", None)]),
    )
    with pytest.raises(FileNotFoundError):
        db.init_db()


@pytest.mark.parametrize("content", [
    "CREATE TABLE migration_probe (value INTEGER);\n",
    "--liquibase formatted sql\nCREATE TABLE migration_probe (value INTEGER);\n",
    "--liquibase formatted sql\n"
    "--changeset not-an-author-id-pair\nSELECT 1;\n",
    "--liquibase formatted sql\n"
    "--changeset tests:unsupported runAlways:true\nSELECT 1;\n",
    "--liquibase formatted sql\n"
    "--changeset tests:unsupported\n"
    "--preconditions onFail:HALT\nSELECT 1;\n",
])
def test_t1_malformed_or_unsupported_sql_fails(
    db_schema, tmp_path, monkeypatch, content,
):
    from app import db

    monkeypatch.setattr(
        db, "_CHANGELOG_MASTER",
        _master(tmp_path, [("bad.sql", content)]),
    )
    with pytest.raises(ValueError):
        db.init_db()


@pytest.mark.parametrize("content", [
    "databaseChangeLog:\n  - includeAll:\n      path: sql\n",
    "not-valid-master\n",
    "databaseChangeLog:\n  - include:\n"
    "      file: foo.sql\n      relativeToChangelogFile: false\n",
])
def test_t1_unsupported_master_fails(
    db_schema, tmp_path, monkeypatch, content,
):
    from app import db

    master = tmp_path / "db.changelog-master.yaml"
    master.write_text(content)
    monkeypatch.setattr(db, "_CHANGELOG_MASTER", master)
    with pytest.raises(ValueError):
        db.init_db()
