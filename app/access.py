"""Membership and role checks. The only module that reads `memberships` (AGENTS.md)."""

import psycopg


class NotFound(Exception):
    """Every hidden or missing record (S-1 R2, D3). Turned into 404 {"detail": "Not found"}."""


def require_member(conn: psycopg.Connection, user_id: int, community_id: int) -> dict:
    row = conn.execute(
        "SELECT * FROM memberships WHERE user_id = %s AND community_id = %s", (user_id, community_id)
    ).fetchone()
    if row is None:
        raise NotFound()
    return row


def require_resident(conn: psycopg.Connection, user_id: int, community_id: int) -> dict:
    """Return the caller's resident membership (with its unit_id), or raise NotFound (R3, D10)."""
    row = require_member(conn, user_id, community_id)
    if row["role"] != "resident":
        raise NotFound()
    return row


def require_payment_viewer(conn: psycopg.Connection, user_id: int,
                           community_id: int) -> int | None:
    """Decide who may list a community's payments (S-6 D8, D23; AGENT-03 F-05).

    Return the caller's unit_id for a resident (their own unit only), or None for a manager
    (every unit in the community; the caller's query must still filter by community_id).
    Raise NotFound for everyone else: admins, non-members and, until OQ4 is answered, board
    members. This keeps main.py's pre-F-05 resident/manager rule and does not decide OQ4,
    with one change: a resident membership with no unit (seed.py rejects it, the schema
    allows it) now gets NotFound instead of an empty list, so None never reaches a resident.
    """
    row = require_member(conn, user_id, community_id)
    if row["role"] == "resident" and row["unit_id"] is not None:
        return row["unit_id"]
    if row["role"] == "manager":
        return None
    raise NotFound()


def require_manager(conn: psycopg.Connection, user_id: int, community_id: int) -> dict:
    """Return the caller's manager membership in the community, or raise NotFound
    (S-6 D37 step 3, INV-17). Residents, board members, admins and non-members all get the same
    NotFound as a missing community (D8, OQ4; S-1 R2)."""
    row = require_member(conn, user_id, community_id)
    if row["role"] != "manager":
        raise NotFound()
    return row


def require_any_manager(conn: psycopg.Connection, user_id: int) -> None:
    """Raise NotFound unless the caller is a manager in at least one community
    (S-6 D36 step 2; CD-001 CD-1 option A)."""
    row = conn.execute(
        "SELECT 1 FROM memberships WHERE user_id = %s AND role = 'manager' LIMIT 1", (user_id,)
    ).fetchone()
    if row is None:
        raise NotFound()


def require_request_viewer(conn: psycopg.Connection, user_id: int, request: dict) -> None:
    """Raise NotFound unless the caller manages the request's community or submitted it and is
    still a resident there (S-2 D7). Hidden answers like missing (S-1 R2)."""
    try:
        require_manager(conn, user_id, request["community_id"])
        return
    except NotFound:
        pass
    require_resident(conn, user_id, request["community_id"])
    if request["submitted_by"] != user_id:
        raise NotFound()


def require_submitter(conn: psycopg.Connection, user_id: int, request: dict) -> None:
    """Raise NotFound unless the caller submitted the request and is still a resident of its
    community (S-2 R4, D10, INV-21)."""
    require_resident(conn, user_id, request["community_id"])
    if request["submitted_by"] != user_id:
        raise NotFound()


def require_unit_in_community(conn: psycopg.Connection, unit_id: int, community_id: int) -> None:
    """Raise NotFound unless the unit exists and belongs to the community (S-6 D37 step 4,
    INV-17). A unit of another community answers like a missing one (S-1 R2)."""
    row = conn.execute(
        "SELECT 1 FROM units WHERE id = %s AND community_id = %s", (unit_id, community_id)
    ).fetchone()
    if row is None:
        raise NotFound()


# ---------------------------------------------------------------- S-19 estate and demo scope

def require_admin_anywhere(conn: psycopg.Connection, user_id: int) -> list[int]:
    """Return only the caller's admin-role community IDs, or the standard hidden 404."""
    rows = conn.execute(
        "SELECT community_id FROM memberships WHERE user_id = %s AND role = %s "
        "ORDER BY community_id", (user_id, "admin"),
    ).fetchall()
    if not rows:
        raise NotFound()
    return [row["community_id"] for row in rows]


def estate_resident_counts(conn: psycopg.Connection, community_ids: list[int]) -> tuple[dict, int]:
    """Membership reads stay here; caller supplies the scope from require_admin_anywhere.

    Use the caller's existing snapshot connection for both queries. The estate total is
    distinct across communities, so it cannot be derived by adding community counts.
    """
    rows = conn.execute(
        "SELECT community_id, COUNT(DISTINCT user_id) AS resident_count FROM memberships "
        "WHERE community_id = ANY(%s) AND role = %s GROUP BY community_id",
        (community_ids, "resident"),
    ).fetchall()
    total = conn.execute(
        "SELECT COUNT(DISTINCT user_id) AS resident_count FROM memberships "
        "WHERE community_id = ANY(%s) AND role = %s", (community_ids, "resident"),
    ).fetchone()["resident_count"]
    return {row["community_id"]: row["resident_count"] for row in rows}, total


def lock_demo_memberships(conn: psycopg.Connection) -> None:
    """Serialize opt-in demo provisioning before any layout reads (S-19 D20)."""
    conn.execute("LOCK TABLE memberships IN SHARE ROW EXCLUSIVE MODE")


def require_standard_demo_memberships(conn: psycopg.Connection, has_admin: bool) -> None:
    """Reject unsupported demo roles/units instead of overwriting them (S-19 D19-D21)."""
    expected = [
        (1, 1, "resident", 1), (2, 2, "resident", 4), (3, 1, "resident", 2),
        (4, 3, "resident", 5), (5, 1, "resident", 3),
        (6, 1, "manager", None), (6, 2, "manager", None),
        (7, 3, "manager", None), (8, 1, "board_member", None),
    ]
    if has_admin:
        expected += [(9, 1, "admin", None), (9, 2, "admin", None)]
    rows = conn.execute(
        "SELECT user_id, community_id, role, unit_id FROM memberships "
        "ORDER BY user_id, community_id",
    ).fetchall()
    actual = [(r["user_id"], r["community_id"], r["role"], r["unit_id"]) for r in rows]
    if actual != expected:
        raise ValueError("Unsupported demo layout")
