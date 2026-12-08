"""Unit tests for the manual-payment error types in app/payments.py (backend plan task 7).

Expected values come only from docs/design/S-6.md D13, D27 (with its FA-2 sentence), D28,
D30 and OQ5, and from docs/backend-design.md section 2, INV-9 and INV-12:
- D27/D28 (FA-2): the no-dues case raises DuesNotConfigured, a subclass of ValueError held
  in app/payments.py; an unknown unit or an invalid billing_month raises ValueError, and the
  three cases can be told apart.
- D13, INV-9, INV-12: record_manual_payment creates a Paid Payment, or raises AlreadyPaid if
  the month is already Paid.
- D27, D30: the amount is the community's dues_amount_cents at that moment.

PaymentPending (D27, OQ5, INV-12) is not tested here: creating a Pending Payment needs a run
with a failing processor. It is covered by tests/test_s6_payments.py and the locked tests/api.
"""

import pytest

from app import payments, seed

MONTH = "2026-12"


def _payments_for(world, community, month=MONTH):
    """Payments of a community and month, as the manager M1 sees them (D8, D9)."""
    resp = world.get(f"/communities/{world.communities[community]}/payments?month={month}", "M1")
    assert resp.status_code == 200
    return resp.json()


def test_dues_not_configured_is_value_error_subclass_d27_d28():  # S-6 D27, D28 (FA-2)
    assert issubclass(payments.DuesNotConfigured, ValueError) is True


def test_dues_not_configured_is_distinct_from_conflict_errors_d27():  # S-6 D27 (FA-2), D37
    assert payments.DuesNotConfigured is not payments.AlreadyPaid
    assert payments.DuesNotConfigured is not payments.PaymentPending
    assert issubclass(payments.DuesNotConfigured, payments.AlreadyPaid) is False
    assert issubclass(payments.DuesNotConfigured, payments.PaymentPending) is False
    assert issubclass(payments.AlreadyPaid, payments.DuesNotConfigured) is False
    assert issubclass(payments.PaymentPending, payments.DuesNotConfigured) is False


def test_no_dues_raises_dues_not_configured_and_records_nothing_d27_d30(world):  # S-6 D27, D30
    # Pine Hollow has no dues set (D30).
    with pytest.raises(payments.DuesNotConfigured):
        payments.record_manual_payment(world.units["PH-3"], MONTH)
    assert _payments_for(world, "PH") == []


def test_no_dues_is_caught_as_value_error_d27(world):  # S-6 D27 (FA-2): existing callers unaffected
    with pytest.raises(ValueError) as excinfo:
        payments.record_manual_payment(world.units["PH-3"], MONTH)
    assert isinstance(excinfo.value, payments.DuesNotConfigured) is True
    assert _payments_for(world, "PH") == []


def test_unknown_unit_raises_plain_value_error_d27(world):  # S-6 D27: unknown unit -> ValueError
    for community in ("MR", "PH", "EC"):
        seed.set_dues(world.communities[community], 18500)
    unknown_unit = max(world.units.values()) + 1000
    with pytest.raises(ValueError) as excinfo:
        payments.record_manual_payment(unknown_unit, MONTH)
    assert isinstance(excinfo.value, payments.DuesNotConfigured) is False
    assert isinstance(excinfo.value, payments.AlreadyPaid) is False
    assert isinstance(excinfo.value, payments.PaymentPending) is False


@pytest.mark.parametrize("bad_month", ["2026-13", "2026-00", "2026-1", "202612", "not-a-month"])
def test_invalid_billing_month_raises_plain_value_error_d27_d9(world, bad_month):  # S-6 D27, D9
    seed.set_dues(world.communities["MR"], 18500)
    with pytest.raises(ValueError) as excinfo:
        payments.record_manual_payment(world.units["MR-12"], bad_month)
    assert isinstance(excinfo.value, payments.DuesNotConfigured) is False
    assert isinstance(excinfo.value, payments.AlreadyPaid) is False
    assert isinstance(excinfo.value, payments.PaymentPending) is False
    assert _payments_for(world, "MR") == []


def test_first_manual_payment_is_paid_with_dues_amount_d13_d27_d30(world):  # S-6 D13, D27, D30
    seed.set_dues(world.communities["MR"], 18500)
    row = payments.record_manual_payment(world.units["MR-12"], MONTH)
    assert row["status"] == "Paid"
    assert row["method"] == "manual"
    assert row["amount_cents"] == 18500
    assert row["unit_id"] == world.units["MR-12"]
    assert row["billing_month"] == MONTH
    assert row["attempt"] == 1  # S-6 section 5: attempt is 1 for manual

    listed = _payments_for(world, "MR")
    assert len(listed) == 1
    assert listed[0]["id"] == row["id"]
    assert listed[0]["status"] == "Paid"
    assert listed[0]["method"] == "manual"
    assert listed[0]["amount_cents"] == 18500


def test_second_manual_payment_raises_already_paid_d13_inv9_inv12(world):  # S-6 D13; INV-9, INV-12
    seed.set_dues(world.communities["MR"], 18500)
    first = payments.record_manual_payment(world.units["MR-12"], MONTH)
    with pytest.raises(payments.AlreadyPaid):
        payments.record_manual_payment(world.units["MR-12"], MONTH)

    listed = _payments_for(world, "MR")
    assert len(listed) == 1  # INV-9: at most one Paid payment per unit and month
    assert listed[0]["id"] == first["id"]
    assert listed[0]["status"] == "Paid"


def test_already_paid_is_not_dues_not_configured_d27(world):  # S-6 D27 (FA-2): cases told apart
    seed.set_dues(world.communities["MR"], 18500)
    payments.record_manual_payment(world.units["MR-12"], MONTH)
    with pytest.raises(payments.AlreadyPaid) as excinfo:
        payments.record_manual_payment(world.units["MR-12"], MONTH)
    assert isinstance(excinfo.value, payments.DuesNotConfigured) is False


def test_manual_payment_amount_is_dues_at_that_moment_d27_d30(world):  # S-6 D27, D30
    seed.set_dues(world.communities["MR"], 18500)
    first = payments.record_manual_payment(world.units["MR-12"], MONTH)
    seed.set_dues(world.communities["MR"], 19000)
    second = payments.record_manual_payment(world.units["MR-20"], MONTH)
    assert first["amount_cents"] == 18500
    assert second["amount_cents"] == 19000


def test_other_unit_same_month_is_not_already_paid_inv9(world):  # INV-9 is per unit and month
    seed.set_dues(world.communities["MR"], 18500)
    payments.record_manual_payment(world.units["MR-12"], MONTH)
    row = payments.record_manual_payment(world.units["MR-20"], MONTH)
    assert row["status"] == "Paid"
    assert row["unit_id"] == world.units["MR-20"]
    assert len(_payments_for(world, "MR")) == 2
