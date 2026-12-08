"""Create communities, units, users and memberships (S-1 D13, D17). No endpoints use this.

Each function enforces the section 5 rules and raises ValueError on a violation."""

import psycopg
from psycopg import sql

from app import access, clock, db, settings

ROLES = ("resident", "board_member", "manager", "admin")


def _insert(sql: str, params: tuple) -> int | None:
    db.init_db()
    try:
        with db.connect() as conn:
            cur = conn.execute(sql, params)
            row = cur.fetchone() if cur.description else None  # memberships return nothing
            return row["id"] if row else None
    except psycopg.Error as exc:  # unique, foreign-key and check violations
        raise ValueError(str(exc)) from exc


def create_community(name: str) -> int:
    if not isinstance(name, str) or not 1 <= len(name) <= 100:
        raise ValueError("name must be 1 to 100 characters")
    return _insert("INSERT INTO communities (name) VALUES (%s) RETURNING id", (name,))


def create_unit(community_id: int, label: str) -> int:
    if not isinstance(label, str) or not 1 <= len(label) <= 20:
        raise ValueError("label must be 1 to 20 characters")
    return _insert(
        "INSERT INTO units (community_id, label) VALUES (%s, %s) RETURNING id", (community_id, label)
    )


def create_user() -> int:
    return _insert("INSERT INTO users DEFAULT VALUES RETURNING id", ())


def add_membership(user_id: int, community_id: int, role: str, unit_id: int | None = None) -> None:
    if role not in ROLES:
        raise ValueError(f"role must be one of {ROLES}")
    if role == "resident":
        if unit_id is None:
            raise ValueError("a resident needs a unit")
        db.init_db()
        with db.connect() as conn:
            row = conn.execute("SELECT community_id FROM units WHERE id = %s", (unit_id,)).fetchone()
        if row is None or row["community_id"] != community_id:
            raise ValueError("the unit must be in the same community")
    _insert(
        "INSERT INTO memberships (user_id, community_id, role, unit_id) VALUES (%s, %s, %s, %s)",
        (user_id, community_id, role, unit_id),
    )


def set_dues(community_id: int, dues_amount_cents: int) -> None:
    """Set positive monthly dues in integer cents (S-6 D14, D30)."""
    if type(dues_amount_cents) is not int or dues_amount_cents <= 0:
        raise ValueError("dues_amount_cents must be a positive integer")
    db.init_db()
    with db.connect() as conn:
        row = conn.execute(
            "UPDATE communities SET dues_amount_cents = %s WHERE id = %s RETURNING id",
            (dues_amount_cents, community_id),
        ).fetchone()
        if row is None:
            raise ValueError("unknown community")


REQUEST_STATUSES = ("Open", "In progress", "Resolved")  # S-1 section 5


def set_request_status(request_id: int, status: str) -> None:
    """Set a request's status for the demonstration of AC-6 (S-1 D13, D17 FA-4). The API exposes
    no status change (S-2). Raise ValueError for an unknown request id or a status other than
    Open, In progress or Resolved (exact, case-sensitive)."""
    if status not in REQUEST_STATUSES:
        raise ValueError("status must be Open, In progress or Resolved")
    if type(request_id) is not int:
        raise ValueError("unknown request")
    db.init_db()
    with db.connect() as conn:
        row = conn.execute("SELECT status FROM requests WHERE id = %s FOR UPDATE",
                           (request_id,)).fetchone()
        if row is None:
            raise ValueError("unknown request")
        if row["status"] != status:
            # S-2 D11: the demonstration data gets a history row too, with no user (changed_by
            # NULL), so a Resolved request made here can be reopened within the window.
            db.change_request_status(conn, request_id, row["status"], status, None,
                                     clock.now().strftime("%Y-%m-%dT%H:%M:%SZ"))


def schema_is_empty() -> bool:
    """True if the schema has no community yet, so demo data can be loaded (backend plan task 9).
    Creates the tables first if they are missing."""
    db.init_db()
    with db.connect() as conn:
        return conn.execute("SELECT 1 FROM communities LIMIT 1").fetchone() is None


# ---------------------------------------------------------------- S-19 optional standard demo

def provision_demo_admin() -> int:
    """Opt in to ADMIN9 for the unmodified base-demo identities (S-19 D18-D21).

    Operational rows may change; identities/layout must not. Locks precede all layout
    reads, so concurrent calls validate the freshly committed state at READ COMMITTED.
    """
    if not settings.DEMO_MODE or settings.PROCESSOR != "fake":
        raise ValueError("Demo admin provisioning requires demo mode and fake processor")
    try:
        with db.connect() as conn:
            conn.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
            conn.execute("LOCK TABLE users, communities, units IN SHARE ROW EXCLUSIVE MODE")
            access.lock_demo_memberships(conn)
            communities = conn.execute("SELECT id, name FROM communities ORDER BY id").fetchall()
            units = conn.execute("SELECT id, community_id, label FROM units ORDER BY id").fetchall()
            users = [r["id"] for r in conn.execute("SELECT id FROM users ORDER BY id").fetchall()]
            if ([(r["id"], r["name"]) for r in communities] != [
                    (1, "Mountain Ridge"), (2, "Pine Hollow"), (3, "Elm Court")]
                    or [(r["id"], r["community_id"], r["label"]) for r in units] != [
                        (1, 1, "12"), (2, 1, "20"), (3, 1, "14"), (4, 2, "3"), (5, 3, "5")]
                    or users not in (list(range(1, 9)), list(range(1, 10)))):
                raise ValueError("Unsupported demo layout")
            has_admin = len(users) == 9
            access.require_standard_demo_memberships(conn, has_admin)
            sequence = conn.execute(sql.SQL("SELECT last_value, is_called FROM {}").format(
                sql.Identifier(settings.DATABASE_SCHEMA, "users_id_seq"))).fetchone()
            if (not sequence["is_called"] or (sequence["last_value"] < 9 if has_admin
                                             else sequence["last_value"] != 8)):
                raise ValueError("Unsupported demo layout")
            if not has_admin:
                user_id = conn.execute("INSERT INTO users DEFAULT VALUES RETURNING id").fetchone()["id"]
                if user_id != 9:
                    raise ValueError("Unsupported demo layout")
                conn.execute(
                    "INSERT INTO memberships (user_id, community_id, role) "
                    "VALUES (%s, %s, %s), (%s, %s, %s)", (9, 1, "admin", 9, 2, "admin"),
                )
            return 9
    except psycopg.Error as exc:
        raise ValueError("Unsupported demo layout") from exc
