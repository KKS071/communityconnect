"""Fixtures and helpers for the API acceptance tests in tests/api/ (FINAL-07, handout 4b).

Contract: docs/backend-design.md (sections 2 to 7), docs/design/S-1.md, docs/design/S-6.md
(D27, D31, D32, D36 to D38, section 8 OQ1 to OQ5) and the ACs in docs/requirements/backlog.md.
Every check in tests/api/ goes through HTTP; data is created with app/seed.py (S-1 D13, D17),
as tests/conftest.py does. tests/conftest.py is in the locked scope and is not changed: the
fixtures here build on its `world` fixture.

`api_world`:
- Mountain Ridge has dues set (S-6 D14, D30); Pine Hollow and Elm Court have none, so Elm Court
  (managed only by M2) is the "Dues are not set" case (S-6 D37).
- The clock reads 2026-11-20 12:00 UTC, as in tests/acceptance/s6_support.py, so a day-5
  schedule created now is first due on 2026-12-05 (S-6 D18, D25) and every created_at is
  2026-11-20T12:00:00Z (S-6 D5, D24).
- A FakeProcessor that declines pm_card_chargeDeclined is installed and the previous processor
  is restored afterwards (S-6 D29, D38; AGENT-03 F-16).
- settings.DEMO_MODE is on (S-6 D36, D38). The route exists only when DEMO_MODE is on, so the
  TestClient is rebuilt with create_app() after DEMO_MODE is set.

`api_world_demo_off` is the same with DEMO_MODE off.
"""

import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from app.processor import FakeProcessor

MONTH = "2026-12"                  # billing month of the S-6 sample runs (s6_support.MONTH)
DUE_DAY = 5                        # AC-18 to AC-22: "day 5"
RUN_DAY = "2026-12-05"             # the due day in MONTH
DUES_CENTS = 18500                 # S-6 section 8 "Named settings": demo data for Mountain Ridge
CLOCK_NOW = datetime(2026, 11, 20, 12, 0, tzinfo=timezone.utc)
CREATED_AT = "2026-11-20T12:00:00Z"  # S-1 D5 format of CLOCK_NOW (S-6 D5, D24)
GOOD_TOKEN = "pm_card_visa"        # opaque test token (S-6 D12)
DECLINED_TOKEN = "pm_card_chargeDeclined"  # FAKE_DECLINED_TOKENS default (backend-design section 6)
GATE_TIMEOUT_S = 10
GATE_POLL_S = 0.05                 # run_in_progress polling interval (FINAL-07 review)

# Response models, backend-design section 4.
REQUEST_OUT_FIELDS = {"id", "community_id", "unit_id", "category", "description", "status",
                      "created_at"}
SCHEDULE_OUT_FIELDS = {"id", "unit_id", "method", "day_of_month", "active"}
PAYMENT_OUT_FIELDS = {"id", "unit_id", "billing_month", "amount_cents", "method", "status",
                      "attempt", "created_at"}
RUN_RESULT_FIELDS = {"charged", "failed", "skipped"}

CREATED_AT_RE = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z"  # S-1 D5


def day(n):
    """The date of day n in MONTH, as the `today` string of POST /payment-runs (S-6 D36)."""
    return f"{MONTH}-{n:02d}"


# ---------------------------------------------------------------- processors (S-6 D29, D31, D32)

class CrashAfterCharge(FakeProcessor):
    """Charges like FakeProcessor, then raises once, after the processor has charged and before
    the Payment is saved: the AC-20 interruption (S-6 section 7, D31). Any exception other than
    ProcessorUnavailable stops the run, so POST /payment-runs returns 500 (D36 step 6)."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.crash_next = True

    def charge(self, *args, **kwargs):
        result = super().charge(*args, **kwargs)
        if self.crash_next:
            self.crash_next = False
            raise RuntimeError("simulated crash after the processor charged (S-6 D31)")
        return result


class GatedProcessor(FakeProcessor):
    """Blocks inside charge() until released, so a run started through the API is still in
    progress, holding the run lock, when a second run is requested (S-6 D32, D36 step 4).
    The test does not need the advisory-lock key, which the contract does not publish."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.entered = threading.Event()
        self.release = threading.Event()

    def charge(self, *args, **kwargs):
        self.entered.set()
        self.release.wait(GATE_TIMEOUT_S)
        return super().charge(*args, **kwargs)


def install_processor(w, proc):
    """Replace the processor for the rest of the test; the fixture restores the original."""
    from app import processor

    processor.set_processor(proc)
    w.fake = proc
    return proc


# ---------------------------------------------------------------- fixtures

def _setup(world, monkeypatch, demo_mode):
    from app import clock, processor, seed, settings
    from app.main import create_app

    seed.set_dues(world.communities["MR"], DUES_CENTS)
    monkeypatch.setattr(clock, "now", lambda: CLOCK_NOW)
    # DEMO_MODE is added in Phase 5 (S-6 D38); raising=False lets the fixture set it before then.
    monkeypatch.setattr(settings, "DEMO_MODE", demo_mode, raising=False)
    world.client = TestClient(create_app())  # built after DEMO_MODE is set (S-6 D36)
    previous = processor.get_processor()
    install_processor(world, processor.FakeProcessor(declined_tokens=frozenset({DECLINED_TOKEN})))
    return previous


@pytest.fixture
def api_world(world, monkeypatch):
    from app import processor

    previous = _setup(world, monkeypatch, demo_mode=True)
    try:
        yield world
    finally:
        processor.set_processor(previous)


@pytest.fixture
def api_world_demo_off(world, monkeypatch):
    from app import processor

    previous = _setup(world, monkeypatch, demo_mode=False)
    try:
        yield world
    finally:
        processor.set_processor(previous)


def lenient_client():
    """A client that returns a 500 response instead of re-raising the server exception, so the
    500 body can be checked (backend-design section 3, S-6 D36 step 6). Call it after the
    fixture has set DEMO_MODE."""
    from app.main import create_app

    return TestClient(create_app(), raise_server_exceptions=False)


# ---------------------------------------------------------------- helpers

def assert_error(resp, status, detail):
    """backend-design section 3: exact status, body exactly {"detail": detail}, JSON, and no
    Location header on an error (S-1 D21)."""
    assert resp.status_code == status, (resp.status_code, resp.text)
    assert resp.json() == {"detail": detail}
    assert resp.headers["content-type"].startswith("application/json")
    assert "location" not in resp.headers


def unknown_user_headers(w):
    """A well-formed X-User-Id that names no user (S-1 D1)."""
    return {"X-User-Id": str(max(w.users.values()) + 1000)}


def missing_id(w):
    """A well-formed path id that names no community, unit or request in a fresh schema."""
    return max(list(w.users.values()) + list(w.communities.values())
               + list(w.units.values())) + 100000


def raw_post(w, path, headers, content, content_type="application/json"):
    """POST a raw body (malformed JSON, text/plain), S-1 D15."""
    return w.client.post(path, headers={**headers, "Content-Type": content_type}, content=content)


def requests_path(w, community="MR"):
    return f"/communities/{w.communities[community]}/requests"


def schedules_path(w, community="MR"):
    return f"/communities/{w.communities[community]}/payment-schedules"


def payments_path(w, community="MR", month=MONTH):
    return f"/communities/{w.communities[community]}/payments?month={month}"


def manual_path(w, community="MR", unit="MR-12"):
    return f"/communities/{w.communities[community]}/units/{w.units[unit]}/manual-payments"


def schedule(w, user="R1", method="debit", day_of_month=DUE_DAY, token=GOOD_TOKEN,
             community="MR"):
    resp = w.post(schedules_path(w, community), user,
                  json={"method": method, "day_of_month": day_of_month, "token": token})
    assert resp.status_code == 201, resp.text
    return resp.json()


def run(w, today=RUN_DAY, user="M1", client=None):
    """POST /payment-runs (S-6 D36). `today=None` sends an empty JSON object."""
    body = {} if today is None else {"today": today}
    c = client or w.client
    return c.post("/payment-runs", headers=w.h(user), json=body)


def run_ok(w, today=RUN_DAY, user="M1", client=None):
    resp = run(w, today, user, client)
    assert resp.status_code == 200, resp.text
    return resp.json()


def history(w, user="R1", month=MONTH, community="MR"):
    """'Payment history' of AC-19 to AC-22: GET .../payments?month= (S-6 D10)."""
    resp = w.get(payments_path(w, community, month), user)
    assert resp.status_code == 200, resp.text
    return resp.json()


def manual(w, unit="MR-12", month=MONTH, user="M1", community="MR"):
    return w.post(manual_path(w, community, unit), user, json={"billing_month": month})


def expected_payment(w, *, unit="MR-12", method="debit", status="Paid", attempt=1,
                     month=MONTH, amount=DUES_CENTS, id_=None):
    """A PaymentOut without its id, for exact comparison (backend-design section 4)."""
    out = {"unit_id": w.units[unit], "billing_month": month, "amount_cents": amount,
           "method": method, "status": status, "attempt": attempt, "created_at": CREATED_AT}
    if id_ is not None:
        out["id"] = id_
    return out


def without_id(payments):
    for p in payments:
        assert set(p) == PAYMENT_OUT_FIELDS
        assert isinstance(p["id"], int) and p["id"] >= 1
    return [{k: v for k, v in p.items() if k != "id"} for p in payments]


def _first_run_outcome(result):
    """The first run's response (status and body) or exception, for a failure message."""
    if "resp" in result:
        return f"status {result['resp'].status_code}, body {result['resp'].text!r}"
    if "error" in result:
        return f"exception {result['error']!r}"
    return "no response yet"


@contextmanager
def run_in_progress(w, gate, today=RUN_DAY, user="M1"):
    """Start POST /payment-runs in a thread and yield while that run is blocked inside the
    processor, i.e. while it holds the run lock (S-6 D32). On exit the run is released and
    joined; the first response is in result["resp"].

    FINAL-07 review: if the first request ends before it reaches the processor (for example a
    404 because the route is not built yet), the test fails at once with that response's status
    and body, instead of waiting GATE_TIMEOUT_S. The thread is always released and joined, and
    a run that has not ended GATE_TIMEOUT_S after release fails the test."""
    result = {}
    done = threading.Event()

    def target():
        try:
            result["resp"] = run(w, today, user)
        except BaseException as exc:  # reported by the test, never swallowed silently
            result["error"] = exc
        finally:
            done.set()

    t = threading.Thread(target=target, daemon=True)
    t.start()
    failing = False
    try:
        deadline = time.monotonic() + GATE_TIMEOUT_S
        while not gate.entered.wait(GATE_POLL_S):
            if done.is_set() and not gate.entered.is_set():
                pytest.fail("the first run ended before it reached the processor: "
                            + _first_run_outcome(result), pytrace=False)
            if time.monotonic() >= deadline:
                pytest.fail("the first run neither reached the processor nor ended within "
                            f"{GATE_TIMEOUT_S} s: " + _first_run_outcome(result), pytrace=False)
        yield result
    except BaseException:
        failing = True  # keep the first failure; do not replace it with the join check below
        raise
    finally:
        gate.release.set()
        t.join(GATE_TIMEOUT_S)
        if t.is_alive() and not failing:
            pytest.fail(f"the first run did not end within {GATE_TIMEOUT_S} s after it was "
                        "released", pytrace=False)
