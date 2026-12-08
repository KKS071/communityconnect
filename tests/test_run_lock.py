"""Unit tests for the payment-run advisory lock (final-milestone task 6).

Sources (expected values come only from these, never from app/ code):
- docs/design/S-6.md D32 (FA-2): a run started through D36 first takes a PostgreSQL session
  advisory lock with a fixed key (pg_try_advisory_lock). If another session holds it, the
  request returns 409 and nothing runs. The lock is released when the run ends, including
  when it stops with an error (D31).
- docs/design/S-6.md D31: any exception other than ProcessorUnavailable stops the run.
- docs/backend-design.md §2 INV-15: at most one payment run started through the API runs at a
  time; enforced by a PostgreSQL advisory try-lock in db.payment_run_lock().

Interface (agreed in the approved task-6 plan): app.db.RUN_LOCK_KEY is a fixed int key;
app.db.payment_run_lock() is a context manager on its own autocommit connection that yields
True when it took the lock and False when another session holds it, releases the lock it took
on any exit and does not swallow exceptions.

Advisory locks are database-wide, so the schema from db_schema does not matter; the fixture
gives a reachable DATABASE_URL. Every observer connection unlocks what it took, in finally.
"""

import psycopg
import pytest

from app import db, settings

INT64_MIN = -(2**63)
INT64_MAX = 2**63 - 1


def _observer():
    return psycopg.connect(settings.DATABASE_URL, autocommit=True)


def _observer_try_lock(conn):
    return conn.execute("SELECT pg_try_advisory_lock(%s)", (db.RUN_LOCK_KEY,)).fetchone()[0]


def _observer_unlock(conn):
    return conn.execute("SELECT pg_advisory_unlock(%s)", (db.RUN_LOCK_KEY,)).fetchone()[0]


def _observer_can_take_lock():
    """True if a separate session can take the run lock; always releases what it took."""
    conn = _observer()
    taken = False
    try:
        taken = _observer_try_lock(conn)
        return taken
    finally:
        if taken:
            _observer_unlock(conn)
        conn.close()


def _granted_run_lock_count():
    """Granted advisory locks on RUN_LOCK_KEY in this database.

    PostgreSQL shows a bigint advisory key with its high-order 32 bits in classid, its
    low-order 32 bits in objid, and objsubid = 1 (PostgreSQL docs, pg_locks).
    """
    key = db.RUN_LOCK_KEY & 0xFFFFFFFFFFFFFFFF
    high, low = key >> 32, key & 0xFFFFFFFF
    with _observer() as conn:
        return conn.execute(
            "SELECT count(*) FROM pg_locks WHERE locktype = 'advisory' AND granted"
            " AND database = (SELECT oid FROM pg_database WHERE datname = current_database())"
            " AND classid = %s::bigint::oid AND objid = %s::bigint::oid AND objsubid = 1",
            (high, low),
        ).fetchone()[0]


def test_inv15_d32_run_lock_key_is_fixed_signed_64bit_int():
    """INV-15, S-6 D32: the lock has a fixed key that fits pg's bigint advisory key."""
    assert type(db.RUN_LOCK_KEY) is int
    assert INT64_MIN <= db.RUN_LOCK_KEY <= INT64_MAX


def test_inv15_d32_entering_lock_yields_true(db_schema):
    """INV-15, S-6 D32: with no other run, the run takes the lock."""
    with db.payment_run_lock() as acquired:
        assert acquired is True


def test_inv15_d32_observer_cannot_take_lock_while_held(db_schema):
    """INV-15, S-6 D32: while a run holds the lock, another session cannot take it."""
    with db.payment_run_lock() as acquired:
        assert acquired is True
        assert _observer_can_take_lock() is False


def test_inv15_d32_second_run_refused_and_inner_exit_keeps_outer_lock(db_schema):
    """INV-15, S-6 D32: a second run is refused (409 case); its exit does not free the first."""
    with db.payment_run_lock() as outer:
        assert outer is True
        with db.payment_run_lock() as inner:
            assert inner is False
        assert _observer_can_take_lock() is False
        assert _granted_run_lock_count() == 1


def test_inv15_d32_lock_released_after_normal_exit(db_schema):
    """INV-15, S-6 D32: the lock is released when the run ends."""
    with db.payment_run_lock() as acquired:
        assert acquired is True
    assert _observer_can_take_lock() is True


def test_inv15_d31_d32_lock_released_and_error_propagates_when_run_stops(db_schema):
    """INV-15, S-6 D31/D32: a run that stops with an error propagates it and frees the lock."""
    with pytest.raises(RuntimeError, match="run stopped"):
        with db.payment_run_lock() as acquired:
            assert acquired is True
            raise RuntimeError("run stopped")
    assert _observer_can_take_lock() is True


def test_inv15_d32_pg_locks_has_run_lock_while_held_and_none_after_exit(db_schema):
    """INV-15, S-6 D32: exactly one granted lock on the key while held, none after a normal exit."""
    with db.payment_run_lock() as acquired:
        assert acquired is True
        assert _granted_run_lock_count() == 1
    assert _granted_run_lock_count() == 0


def test_inv15_d31_d32_pg_locks_has_no_run_lock_after_error_exit(db_schema):
    """INV-15, S-6 D31/D32: no granted lock on the key is left after the run stops with an error."""
    with pytest.raises(RuntimeError):
        with db.payment_run_lock():
            raise RuntimeError("run stopped")
    assert _granted_run_lock_count() == 0
