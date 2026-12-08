"""PostgreSQL storage (docs/design/S-1.md section 5, D12, D16)."""

from datetime import date, datetime, timedelta
import re
from pathlib import Path

from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from app import settings

_SCHEMA_NAME = re.compile(r"[a-z_][a-z0-9_]*")



def _schema() -> str:
    name = settings.DATABASE_SCHEMA
    if not _SCHEMA_NAME.fullmatch(name):
        raise ValueError(f"invalid DATABASE_SCHEMA: {name!r}")
    return name


def connect() -> psycopg.Connection:
    """A new connection whose rows are dicts. Use it in a `with` block: it commits on success,
    rolls back on an exception, and closes (D16)."""
    return psycopg.connect(
        settings.DATABASE_URL,
        options=f"-c search_path={_schema()}",
        row_factory=dict_row,
    )


def connect_read_committed() -> psycopg.Connection:
    """connect() with READ COMMITTED set before the first query (AGENT-03 F-01, AC-22).

    The unit-row-locking transactions re-read payments after FOR UPDATE; at READ COMMITTED
    that read sees rows another transaction committed while this one waited for the lock.
    """
    conn = connect()
    conn.isolation_level = psycopg.IsolationLevel.READ_COMMITTED
    return conn


# S-6 D32 (FA-2): the fixed key of the session advisory lock taken by a run started through
# POST /payment-runs (D36). Advisory locks are per database, so every schema shares it.
RUN_LOCK_KEY = 690_036_032


@contextmanager
def payment_run_lock():
    """Try the run lock on a connection of its own and yield True if it was taken, False if
    another session holds it (S-6 D32, INV-15). The lock is released, and the connection closed,
    when the block ends, including when it raises (D31). Exceptions are not swallowed."""
    conn = psycopg.connect(settings.DATABASE_URL, autocommit=True)
    taken = False
    try:
        taken = bool(conn.execute("SELECT pg_try_advisory_lock(%s)",
                                  (RUN_LOCK_KEY,)).fetchone()[0])
        yield taken
    finally:
        try:
            if taken:
                conn.execute("SELECT pg_advisory_unlock(%s)", (RUN_LOCK_KEY,))
        finally:
            conn.close()


# ADR 0010: one schema source shared with Liquibase. This is a repository path,
# not a new runtime configuration setting. Tests may substitute a temporary master.
_CHANGELOG_MASTER = Path(__file__).resolve().parents[1] / "db/changelog/db.changelog-master.yaml"


def _changelog_sql() -> list[str]:
    """Read the deliberately limited ADR 0010 compatibility format, without PyYAML.

    Master: databaseChangeLog, then ordered include/file/relativeToChangelogFile:true
    triples, with exactly the indentation used in the committed master. Paths are
    unquoted relative .sql paths inside the master's directory. Blank lines and YAML
    comments are allowed. No includeAll, properties, contexts or other YAML features.

    SQL: formatted-sql header, author:id changesets (no attributes), forward SQL,
    then one or more single-line rollback directives per changeset. Other '--'
    directives/comments are rejected, so Liquibase behavior is never silently skipped.
    All files are validated before opening the initialization transaction. This does
    not provide Liquibase tracking, checksums, locks or rollback execution.
    """
    master = Path(_CHANGELOG_MASTER)
    lines = [line for line in master.read_text(encoding="utf-8").splitlines()
             if line.strip() and not line.lstrip().startswith("#")]
    if not lines or lines[0] != "databaseChangeLog:" or (len(lines) - 1) % 3:
        raise ValueError(f"Unsupported changelog master: {master}")
    if len(lines) == 1:
        raise ValueError(f"Empty changelog master: {master}")
    files = []
    for i in range(1, len(lines), 3):
        match = re.fullmatch(r"      file: ([A-Za-z0-9_./-]+\.sql)", lines[i + 1])
        if (lines[i] != "  - include:" or not match
                or lines[i + 2] != "      relativeToChangelogFile: true"):
            raise ValueError(f"Unsupported changelog include: {master}")
        relative = Path(match.group(1))
        path = (master.parent / relative).resolve()
        if relative.is_absolute() or not path.is_relative_to(master.parent.resolve()):
            raise ValueError(f"Changelog include escapes its directory: {relative}")
        if path in files:
            raise ValueError(f"Duplicate changelog include: {relative}")
        files.append(path)

    statements = []
    for path in files:
        sql_lines = path.read_text(encoding="utf-8").splitlines()
        if not sql_lines or sql_lines[0] != "--liquibase formatted sql":
            raise ValueError(f"Missing formatted-SQL header: {path}")
        seen = set()
        change = None
        forward = []
        rollback = False

        def finish():
            text = "\n".join(forward).strip()
            if change is None or not text or not rollback or not text.endswith(";"):
                raise ValueError(f"Incomplete changeset in {path}: {change}")
            statements.append(text)

        for line in sql_lines[1:]:
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("--changeset"):
                match = re.fullmatch(r"--changeset ([A-Za-z0-9_.-]+:[A-Za-z0-9_.-]+)", stripped)
                if not match or match.group(1) in seen:
                    raise ValueError(f"Malformed or unsupported changeset in {path}: {stripped}")
                if change is not None:
                    finish()
                change = match.group(1)
                seen.add(change)
                forward = []
                rollback = False
            elif stripped.startswith("--rollback "):
                if change is None or not forward or not stripped.endswith(";"):
                    raise ValueError(f"Malformed rollback directive in {path}")
                rollback = True
            elif stripped.startswith("--") or change is None or rollback:
                raise ValueError(f"Unsupported changeset content in {path}: {stripped}")
            else:
                forward.append(line)
        finish()
    return statements


def init_db() -> None:
    """Initialize the selected schema from shared changelog SQL (S-1 D16, ADR 0010)."""
    statements = _changelog_sql()
    with connect() as conn:
        conn.execute(f'CREATE SCHEMA IF NOT EXISTS "{_schema()}"')
        for statement in statements:
            conn.execute(statement)


# ------------------------------------------------------------------------ S-2 requests (status)

_MANAGER_REQUEST = """
    SELECT r.id, r.community_id, c.name AS community_name, r.unit_id, u.label AS unit_label,
           r.category, r.description, r.status, r.created_at, r.related_request_id,
           COALESCE((SELECT s.changed_at FROM request_status_changes s
                     WHERE s.request_id = r.id ORDER BY s.id DESC LIMIT 1),
                    r.created_at) AS status_changed_at
    FROM requests r
    JOIN communities c ON c.id = r.community_id
    JOIN units u ON u.id = r.unit_id
"""


def manager_requests(conn: psycopg.Connection, community_id: int) -> list[dict]:
    """Every request of the community, Open then In progress then Resolved, each oldest first
    (S-2 D5, INV-22)."""
    return conn.execute(
        _MANAGER_REQUEST + " WHERE r.community_id = %s ORDER BY CASE r.status"
        " WHEN 'Open' THEN 0 WHEN 'In progress' THEN 1 ELSE 2 END, r.created_at, r.id",
        (community_id,),
    ).fetchall()


def manager_request(conn: psycopg.Connection, request_id: int) -> dict | None:
    return conn.execute(_MANAGER_REQUEST + " WHERE r.id = %s", (request_id,)).fetchone()


def lock_request(conn: psycopg.Connection, request_id: int) -> dict | None:
    """Read the request and lock its row until the transaction ends (S-2 D4, INV-19)."""
    return conn.execute("SELECT * FROM requests WHERE id = %s FOR UPDATE",
                        (request_id,)).fetchone()


def change_request_status(conn: psycopg.Connection, request_id: int, from_status: str,
                          to_status: str, changed_by: int | None, changed_at: str) -> dict:
    """Update the status and insert exactly one history row, in the caller's transaction
    (S-2 R3, INV-20). Returns the new history row."""
    conn.execute("UPDATE requests SET status = %s WHERE id = %s", (to_status, request_id))
    return conn.execute(
        "INSERT INTO request_status_changes (request_id, from_status, to_status, changed_by,"
        " changed_at) VALUES (%s, %s, %s, %s, %s) RETURNING *",
        (request_id, from_status, to_status, changed_by, changed_at),
    ).fetchone()


def last_resolved_at(conn: psycopg.Connection, request_id: int) -> str | None:
    """The time of the latest change to Resolved, or None (S-2 R4, D11)."""
    row = conn.execute(
        "SELECT changed_at FROM request_status_changes WHERE request_id = %s"
        " AND to_status = 'Resolved' ORDER BY id DESC LIMIT 1", (request_id,)).fetchone()
    return row["changed_at"] if row else None


def status_changes(conn: psycopg.Connection, request_id: int) -> list[dict]:
    """The request's history, oldest first, with the changer's role in the request's community
    (manager or resident), or None (S-2 D7). Never the user id."""
    return conn.execute(
        "SELECT s.id, s.from_status, s.to_status, s.changed_at,"
        " CASE WHEN m.role IN ('manager', 'resident') THEN m.role END AS changed_by_role"
        " FROM request_status_changes s JOIN requests r ON r.id = s.request_id"
        " LEFT JOIN memberships m ON m.user_id = s.changed_by AND m.community_id = r.community_id"
        " WHERE s.request_id = %s ORDER BY s.id", (request_id,)).fetchall()


def due_schedules() -> list[dict]:
    """Active schedules with configured dues, in deterministic order."""
    with connect() as conn:
        return conn.execute(
            "SELECT s.unit_id, s.method, s.day_of_month, s.token, s.created_at, "
            "c.dues_amount_cents FROM schedules s "
            "JOIN units u ON u.id = s.unit_id "
            "JOIN communities c ON c.id = u.community_id "
            "WHERE s.active = TRUE AND c.dues_amount_cents IS NOT NULL "
            "ORDER BY s.unit_id"
        ).fetchall()


def latest_payment(unit_id: int, billing_month: str) -> dict | None:
    with connect() as conn:
        return conn.execute(
            "SELECT status, attempt, failed_on FROM payments WHERE unit_id = %s "
            "AND billing_month = %s ORDER BY attempt DESC, id DESC LIMIT 1", (unit_id, billing_month)
        ).fetchone()


def create_pending_payment(unit_id: int, billing_month: str, amount_cents: int,
                           method: str, key: str, created_at: str) -> int:
    with connect() as conn:
        row = conn.execute(
            "INSERT INTO payments (unit_id, billing_month, amount_cents, method, "
            "status, attempt, idempotency_key, processor_id, created_at) "
            "VALUES (%s, %s, %s, %s, 'Pending', 1, %s, NULL, %s) RETURNING id",
            (unit_id, billing_month, amount_cents, method, key, created_at),
        ).fetchone()
        return row["id"]


def claim_pending_payment(unit_id: int, billing_month: str, amount_cents: int,
                          method: str, key: str, created_at: str, attempt: int = 1,
                          today: date | None = None, retry_delay_days: int | None = None,
                          max_attempts: int | None = None) -> tuple[int | None, str | None]:
    """Insert a scheduled attempt as Pending only while the month allows it (D4, D17, D25).

    Locks the unit row, as create_manual_payment does, so a scheduled attempt and a manual
    payment for the same unit are serialized and each sees the other's committed row
    (AGENT-03 F-01; READ COMMITTED is set before the first query). Under the lock: any Paid
    payment gives (None, 'Paid') and any Pending payment gives (None, 'Exists'). Attempt 1
    needs no payment for the month. A retry, attempt N > 1, needs _retry_allowed (D17, D35).
    Otherwise (None, 'Exists'). The transaction commits before returning; the processor is
    called afterwards, outside it. Return (payment_id, None) when the attempt was inserted.
    """
    if attempt > 1 and None in (today, retry_delay_days, max_attempts):
        raise ValueError("A retry claim needs today, retry_delay_days and max_attempts")
    with connect_read_committed() as conn:
        unit = conn.execute(
            "SELECT id FROM units WHERE id = %s FOR UPDATE", (unit_id,)
        ).fetchone()
        if unit is None:
            raise ValueError("Unknown unit")
        states = conn.execute(
            "SELECT status, attempt, failed_on FROM payments "
            "WHERE unit_id = %s AND billing_month = %s ORDER BY attempt DESC, id DESC",
            (unit_id, billing_month),
        ).fetchall()
        if any(p["status"] == "Paid" for p in states):
            return None, "Paid"
        if any(p["status"] == "Pending" for p in states):
            return None, "Exists"
        if attempt == 1:
            if states:
                return None, "Exists"
        elif not _retry_allowed(states, attempt, today, retry_delay_days, max_attempts):
            return None, "Exists"
        row = conn.execute(
            "INSERT INTO payments (unit_id, billing_month, amount_cents, method, "
            "status, attempt, idempotency_key, processor_id, created_at) "
            "VALUES (%s, %s, %s, %s, 'Pending', %s, %s, NULL, %s) RETURNING id",
            (unit_id, billing_month, amount_cents, method, attempt, key, created_at),
        ).fetchone()
        return row["id"], None


def _retry_allowed(states: list[dict], attempt: int, today: date, retry_delay_days: int,
                   max_attempts: int) -> bool:
    """D17 eligibility for retry attempt `attempt`, checked under the unit lock (D35).

    `states` are the month's payments, latest attempt first. The latest must be attempt - 1
    and Failed with a failed_on date at least retry_delay_days before today, and attempt
    must not exceed max_attempts. A Failed row without failed_on is never retried.
    """
    if not states or attempt > max_attempts:
        return False
    latest = states[0]
    if latest["status"] != "Failed" or latest["attempt"] != attempt - 1:
        return False
    if latest["failed_on"] is None:
        return False
    return date.fromisoformat(latest["failed_on"]) + timedelta(days=retry_delay_days) <= today


def finish_payment(payment_id: int, status: str, processor_id: str,
                   failed_on: str | None = None) -> bool:
    """Complete a Pending payment as Paid or Failed (D4, D17; AGENT-03 F-11).

    Only a Pending row changes, so a completed payment is never overwritten. failed_on is
    the `today` (YYYY-MM-DD) of the run in which the attempt became Failed; it is stored
    only for Failed. The run always passes it; it defaults to None only for older callers
    such as test helpers. Return True if the row changed.
    """
    with connect() as conn:
        cur = conn.execute(
            "UPDATE payments SET status = %s, processor_id = %s, failed_on = %s "
            "WHERE id = %s AND status = 'Pending'",
            (status, processor_id, failed_on if status == "Failed" else None, payment_id),
        )
        return cur.rowcount == 1


def payment_status(payment_id: int) -> str | None:
    """The stored status of one payment, or None if it does not exist (AGENT-03 F-11)."""
    with connect() as conn:
        row = conn.execute(
            "SELECT status FROM payments WHERE id = %s", (payment_id,)
        ).fetchone()
        return None if row is None else row["status"]



def pending_payments() -> list[dict]:
    """All Pending payments, including original amount, key and schedule token."""
    with connect() as conn:
        return conn.execute(
            "SELECT p.id, p.unit_id, p.billing_month, p.amount_cents, p.method, "
            "p.idempotency_key, s.token "
            "FROM payments p JOIN schedules s ON s.unit_id = p.unit_id "
            "WHERE p.status = 'Pending' ORDER BY p.id"
        ).fetchall()


def has_paid_payment(unit_id: int, billing_month: str) -> bool:
    """Protect a Paid month when an older Pending row exists (D26/OQ5)."""
    with connect() as conn:
        return conn.execute(
            "SELECT 1 FROM payments WHERE unit_id = %s AND billing_month = %s "
            "AND status = 'Paid' LIMIT 1",
            (unit_id, billing_month),
        ).fetchone() is not None


def create_manual_payment(unit_id: int, billing_month: str, created_at: str) -> tuple[dict | None, str | None]:
    """Atomically check payment state and insert manual Paid payment (D13/D27).

    Return (payment, None), or (None, 'Paid'/'Pending') for conflicts, or (None, 'NoDues')
    when the unit's community has no dues_amount_cents (S-6 D27 FA-2: the caller raises
    DuesNotConfigured; db.py cannot import payments.py, which imports this module).
    Lock the unit row to serialize manual entries for the same unit. A single
    payment runner remains the design's operational assumption (D32).
    """
    with connect_read_committed() as conn:  # READ COMMITTED before the first query (F-01)
        unit = conn.execute(
            "SELECT c.dues_amount_cents FROM units u "
            "JOIN communities c ON c.id = u.community_id "
            "WHERE u.id = %s FOR UPDATE OF u", (unit_id,),
        ).fetchone()
        if unit is None:
            raise ValueError("Unknown unit")
        if unit["dues_amount_cents"] is None:
            return None, "NoDues"

        states = conn.execute(
            "SELECT status FROM payments WHERE unit_id = %s AND billing_month = %s",
            (unit_id, billing_month),
        ).fetchall()
        if any(p["status"] == "Paid" for p in states):
            return None, "Paid"
        if any(p["status"] == "Pending" for p in states):
            return None, "Pending"

        key = f"{unit_id}:{billing_month}:manual"
        row = conn.execute(
            "INSERT INTO payments (unit_id, billing_month, amount_cents, method, "
            "status, attempt, idempotency_key, processor_id, created_at) "
            "VALUES (%s, %s, %s, 'manual', 'Paid', 1, %s, NULL, %s) "
            "RETURNING *",
            (unit_id, billing_month, unit["dues_amount_cents"], key, created_at),
        ).fetchone()
        return row, None


# ---------------------------------------------------------------- S-19 read-only estate metrics

def _estate_age_buckets(bounds) -> list[dict]:
    lower = 0
    result = []
    for upper in (*bounds, None):
        result.append({"min_days": lower, "max_days_exclusive": upper, "count": 0})
        lower = upper
    return result


def _estate_month_axis(months) -> list[str]:
    """Use integer months: the existing billing-month contract permits year 0000."""
    if not months:
        return []
    def index(month):
        year, number = map(int, month.split("-"))
        return year * 12 + number - 1
    return [f"{month // 12:04d}-{month % 12 + 1:02d}"
            for month in range(index(min(months)), index(max(months)) + 1)]


def estate_summary(conn: psycopg.Connection, community_ids: list[int],
                   resident_counts: dict, resident_total: int, as_of: datetime) -> dict:
    """Build only aggregate fields in an authorized, caller-owned read-only snapshot.

    Membership reads belong to access.py. Independent aggregates avoid join fan-out.
    Neither stored summary state nor browser caches participate in these metrics.
    """
    bounds = settings.ESTATE_REQUEST_AGE_BUCKET_DAYS
    if (not isinstance(bounds, (tuple, list)) or not bounds
            or any(type(value) is not int or value <= 0 for value in bounds)
            or any(left >= right for left, right in zip(bounds, bounds[1:]))):
        raise ValueError("Invalid estate request age boundaries")
    communities = conn.execute(
        "SELECT id, name FROM communities WHERE id = ANY(%s) ORDER BY id",
        (community_ids,),
    ).fetchall()
    units = conn.execute(
        "SELECT community_id, COUNT(*) AS unit_count FROM units "
        "WHERE community_id = ANY(%s) GROUP BY community_id", (community_ids,),
    ).fetchall()
    unit_counts = {row["community_id"]: row["unit_count"] for row in units}
    summaries = {
        row["id"]: {
            "community_id": row["id"], "community_name": row["name"],
            "unit_count": unit_counts.get(row["id"], 0),
            "resident_count": resident_counts.get(row["id"], 0),
            "requests_by_status": {"open": 0, "in_progress": 0, "resolved": 0},
            "requests_by_age": _estate_age_buckets(bounds),
            "paid_cents": 0, "paid_by_month": [],
        } for row in communities
    }
    requests = conn.execute(
        "SELECT community_id, status, created_at FROM requests "
        "WHERE community_id = ANY(%s)", (community_ids,),
    ).fetchall()
    status_keys = {"Open": "open", "In progress": "in_progress", "Resolved": "resolved"}
    for request in requests:
        row = summaries[request["community_id"]]
        row["requests_by_status"][status_keys[request["status"]]] += 1
        if request["status"] != "Resolved":
            created = datetime.fromisoformat(request["created_at"].replace("Z", "+00:00"))
            age = max(0, (as_of - created).days)
            group = next((i for i, upper in enumerate(bounds) if age < upper), len(bounds))
            row["requests_by_age"][group]["count"] += 1
    payments = conn.execute(
        "SELECT u.community_id, p.billing_month, SUM(p.amount_cents) AS amount_cents "
        "FROM payments p JOIN units u ON u.id = p.unit_id "
        "WHERE u.community_id = ANY(%s) AND p.status = %s "
        "GROUP BY u.community_id, p.billing_month ORDER BY u.community_id, p.billing_month",
        (community_ids, "Paid"),
    ).fetchall()
    paid = {cid: {} for cid in summaries}
    overall = {}
    for payment in payments:
        cid, month, amount = payment["community_id"], payment["billing_month"], int(payment["amount_cents"])
        paid[cid][month] = amount
        overall[month] = overall.get(month, 0) + amount
        summaries[cid]["paid_cents"] += amount
    axis = _estate_month_axis(overall)
    for cid, row in summaries.items():
        row["paid_by_month"] = [{"billing_month": month, "amount_cents": paid[cid].get(month, 0)}
                                for month in axis]
    totals = {
        "community_count": len(summaries),
        "unit_count": sum(row["unit_count"] for row in summaries.values()),
        "resident_count": resident_total,
        "requests_by_status": {key: sum(row["requests_by_status"][key] for row in summaries.values())
                               for key in status_keys.values()},
        "requests_by_age": _estate_age_buckets(bounds),
        "paid_cents": sum(row["paid_cents"] for row in summaries.values()),
    }
    for i, bucket in enumerate(totals["requests_by_age"]):
        bucket["count"] = sum(row["requests_by_age"][i]["count"] for row in summaries.values())
    return {
        "as_of": as_of.strftime("%Y-%m-%dT%H:%M:%SZ"), "totals": totals,
        "communities": list(summaries.values()),
        "paid_by_month": [{"billing_month": month, "amount_cents": overall.get(month, 0)}
                          for month in axis],
    }
