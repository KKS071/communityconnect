"""S-6 API acceptance tests, AC-18 to AC-22 (FINAL-07, handout 4b).

AC-19, AC-20 and AC-22 trigger runs with POST /payment-runs and a `today` body (S-6 D36);
AC-21 records the check payment with the manual-payment endpoint (S-6 D37). Results are read
from GET /communities/{id}/payments?month= ("payment history", S-6 D10). The charge tests use
debit schedules (S-6 D34). RETRY_DELAY_DAYS and MAX_PAYMENT_ATTEMPTS are read from
app.settings (S-6 D15), never hard-coded.

CD-001 pending: CD-1. Every test that calls POST /payment-runs depends on CD-1 (who may start a
run, its scope, and `today`), because options B and C of CD-1 change or remove that route.
"""

from tests.api.conftest import (
    CREATED_AT, DECLINED_TOKEN, DUE_DAY, DUES_CENTS, GOOD_TOKEN, MONTH, RUN_DAY,
    SCHEDULE_OUT_FIELDS, CrashAfterCharge, day, expected_payment, history,
    install_processor, lenient_client, manual, run_ok, schedule, schedules_path, assert_error,
    without_id,
)


# ---------------------------------------------------------------- AC-18

# AC-18; S-6 D10 (verified on GET .../payment-schedules/mine), D22, section 5 (no token)
def test_ac18_ach_schedule_shown_by_mine_api(api_world):
    w = api_world
    resp = w.post(schedules_path(w), "R1",
                  json={"method": "ach", "day_of_month": 5, "token": GOOD_TOKEN})
    assert resp.status_code == 201
    created = resp.json()
    assert set(created) == SCHEDULE_OUT_FIELDS

    mine = w.get(f"{schedules_path(w)}/mine", "R1")
    assert mine.status_code == 200
    assert mine.json() == {"id": created["id"], "unit_id": w.units["MR-12"], "method": "ach",
                           "day_of_month": 5, "active": True}
    assert created == mine.json()
    assert GOOD_TOKEN not in mine.text and GOOD_TOKEN not in resp.text  # INV-8


# AC-18 boundary (backlog "Step 1 scope clarification"); S-6 D34, OQ2: an ACH schedule is
# shown but never charged by the run.
# CD-001 pending: CD-1
def test_ac18_ach_schedule_not_charged_by_run_api(api_world):
    w = api_world
    schedule(w, method="ach")
    assert run_ok(w, RUN_DAY) == {"charged": 0, "failed": 0, "skipped": 0}  # D34: not counted
    assert history(w) == []
    assert w.fake.calls == []


# ---------------------------------------------------------------- AC-19

# AC-19; S-6 D2, D25, D30, OQ1 (no fee: exactly DUES_AMOUNT_CENTS), D16 (RunResult counts)
# CD-001 pending: CD-1
def test_ac19_due_day_charges_exactly_once_api(api_world):
    w = api_world
    schedule(w)  # debit, day 5, created 2026-11-20, so first due 2026-12-05 (D18)

    assert run_ok(w, RUN_DAY) == {"charged": 1, "failed": 0, "skipped": 0}

    payments = history(w)
    assert without_id(payments) == [expected_payment(w, status="Paid", attempt=1)]
    assert payments[0]["amount_cents"] == DUES_CENTS

    # AC-19 verification boundary: a repeated run on the same day does not duplicate (R1-R3).
    # D16: the due schedule whose month is Paid is counted in `skipped`.
    assert run_ok(w, RUN_DAY) == {"charged": 0, "failed": 0, "skipped": 1}
    assert history(w) == payments
    assert len(w.fake.calls) == 1


# AC-19; S-6 D18, D25 (not due before day_of_month)
# CD-001 pending: CD-1
def test_ac19_not_charged_before_due_day_api(api_world):
    w = api_world
    schedule(w)
    assert run_ok(w, day(DUE_DAY - 1)) == {"charged": 0, "failed": 0, "skipped": 0}
    assert history(w) == []
    assert w.fake.calls == []


# AC-19; S-6 D36 step 3: without `today` the run uses the UTC date of clock.now(), here
# 2026-11-20; the day-5 schedule created that day is not due in November (D25).
# CD-001 pending: CD-1
def test_ac19_run_without_today_uses_clock_date_api(api_world):
    w = api_world
    schedule(w)
    assert run_ok(w, None) == {"charged": 0, "failed": 0, "skipped": 0}
    assert history(w, month="2026-11") == []
    assert history(w) == []
    assert w.fake.calls == []


# ---------------------------------------------------------------- AC-20

# AC-20; S-6 D4, D26, D29, D31 (a crash after the charge stops the run: 500, D36 step 6),
# section 7 first edge case. Only `charged` and `failed` are asserted for the restarted run:
# D16 / AGENT-03 F-08 says `skipped` after a replay is a known counting limitation.
# CD-001 pending: CD-1, CD-4 ("Internal server error")
def test_ac20_restart_after_charge_keeps_one_payment_api(api_world):
    w = api_world
    crash = install_processor(w, CrashAfterCharge(declined_tokens=frozenset({DECLINED_TOKEN})))
    schedule(w)
    client = lenient_client()

    interrupted = client.post("/payment-runs", headers=w.h("M1"), json={"today": RUN_DAY})
    assert_error(interrupted, 500, "Internal server error")
    # D4: the attempt was saved Pending before the call; D36 step 6: committed payments kept.
    assert without_id(history(w)) == [expected_payment(w, status="Pending", attempt=1)]

    restarted = run_ok(w, RUN_DAY, client=client)
    assert restarted["charged"] == 1
    assert restarted["failed"] == 0

    assert without_id(history(w)) == [expected_payment(w, status="Paid", attempt=1)]
    # D4, D29: the replay used the same key, so the processor charged once.
    keys = {call[2] for call in crash.calls}
    assert keys == {f"{w.units['MR-12']}:{MONTH}:1"}


# ---------------------------------------------------------------- AC-21

# AC-21; S-6 R3, D13, D25 (month Paid: schedule skipped), D37 (manual payment endpoint)
# CD-001 pending: CD-1
def test_ac21_manual_payment_prevents_scheduled_charge_api(api_world):
    w = api_world
    schedule(w)
    recorded = manual(w, "MR-12", MONTH, user="M1")
    assert recorded.status_code == 201
    assert without_id([recorded.json()]) == [expected_payment(w, method="manual", status="Paid")]

    assert run_ok(w, RUN_DAY) == {"charged": 0, "failed": 0, "skipped": 1}  # D16

    assert w.fake.calls == []  # "no scheduled charge is made"
    assert history(w) == [recorded.json()]  # "the history shows one payment for the month"


# ---------------------------------------------------------------- AC-22

def _retry_settings():
    from app import settings

    delay, max_attempts = settings.RETRY_DELAY_DAYS, settings.MAX_PAYMENT_ATTEMPTS
    # Preconditions of AC-22 in one billing month (D25, OQ3): the retry date is in MONTH and
    # a retry is allowed. These read the settings; they do not fix their values (D15).
    assert delay >= 1 and DUE_DAY + delay <= 28
    assert max_attempts >= 2
    return delay


# AC-22; S-6 R5, D17, D29 (declined token), D35 (no retry before RETRY_DELAY_DAYS)
# CD-001 pending: CD-1
def test_ac22_declined_charge_retried_after_delay_api(api_world):
    w = api_world
    delay = _retry_settings()
    schedule(w, token=DECLINED_TOKEN)

    assert run_ok(w, RUN_DAY) == {"charged": 0, "failed": 1, "skipped": 0}
    assert without_id(history(w)) == [expected_payment(w, status="Failed", attempt=1)]

    # The day before the retry is due: nothing happens and nothing is counted (D35).
    assert run_ok(w, day(DUE_DAY + delay - 1)) == {"charged": 0, "failed": 0, "skipped": 0}
    assert without_id(history(w)) == [expected_payment(w, status="Failed", attempt=1)]

    # RETRY_DELAY_DAYS after the failed run: exactly one retry; the token is still declined.
    assert run_ok(w, day(DUE_DAY + delay)) == {"charged": 0, "failed": 1, "skipped": 0}
    assert without_id(history(w)) == [
        expected_payment(w, status="Failed", attempt=1),
        expected_payment(w, status="Failed", attempt=2),
    ]
    assert [call[2] for call in w.fake.calls] == [
        f"{w.units['MR-12']}:{MONTH}:1", f"{w.units['MR-12']}:{MONTH}:2"]


# AC-22; S-6 R5, D29 (declined_tokens is a plain attribute), D35: a retry that succeeds is
# the one retry attempt, Paid, and the first attempt stays Failed (INV-13).
# CD-001 pending: CD-1
def test_ac22_retry_after_delay_can_succeed_api(api_world):
    w = api_world
    delay = _retry_settings()
    schedule(w, token=DECLINED_TOKEN)
    assert run_ok(w, RUN_DAY) == {"charged": 0, "failed": 1, "skipped": 0}

    w.fake.declined_tokens = frozenset()
    assert run_ok(w, day(DUE_DAY + delay)) == {"charged": 1, "failed": 0, "skipped": 0}
    assert without_id(history(w)) == [
        expected_payment(w, status="Failed", attempt=1),
        expected_payment(w, status="Paid", attempt=2),
    ]
    assert history(w)[0]["created_at"] == CREATED_AT
