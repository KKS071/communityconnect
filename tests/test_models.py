"""Unit tests for the typed request and response models in app/models.py (backend-plan task 2).

Written before the code. Expected values come only from:
- docs/backend-design.md section 4 (messages, response models) and section 7 (spec layer);
- docs/design/S-1.md D4, D6, D7 (FA-3), D8, D9;
- docs/design/S-6.md D1, D9, D12 (FA-3), D21, D36 step 3, D37 step 5, section 5 (token never
  returned).
Values the interviews did not settle (REQUEST_CATEGORIES, MAX_DESCRIPTION_CHARS) are read from
app.settings at test time, never hard-coded (S-1 D8). No database is needed.
"""

import json

import pytest
from pydantic import ValidationError

from app import models, settings

INVALID_BODY = "Invalid request body"  # backend-design section 4; S-1 D7; S-6 D12, D36, D37


def body(**fields):
    return json.dumps(fields)


def message(model, raw):
    """The 422 message for a body that fails validation (backend-design section 7)."""
    with pytest.raises(ValidationError) as e:
        model.model_validate_json(raw)
    return models.to_invalid(e.value)


def category():
    return settings.REQUEST_CATEGORIES[0]


REQUEST_MODELS = ["RequestIn", "ScheduleIn", "ManualPaymentIn", "PaymentRunIn"]
NON_OBJECT_BODIES = ["[]", '"x"', "1", "null", "true", "{", "", "{\"a\": 1", "not json"]


# ------------------------------------------------------------------- shape of every request body


@pytest.mark.parametrize("raw", NON_OBJECT_BODIES)
@pytest.mark.parametrize("name", REQUEST_MODELS)
def test_non_object_or_malformed_body_is_invalid_request_body(name, raw):
    # S-1 D7 (malformed JSON); S-6 D12, D36 step 3 and D37 step 5 (body must be a JSON object);
    # backend-design section 5 step 4.
    assert message(getattr(models, name), raw) == INVALID_BODY


@pytest.mark.parametrize("name", REQUEST_MODELS)
def test_non_object_bytes_body_is_invalid_request_body(name):
    # S-1 D7: the raw request bytes are validated; a JSON array is not an object.
    assert message(getattr(models, name), b"[]") == INVALID_BODY


def test_request_model_field_order():
    # Field order drives the first value-rule message (backend-design section 5 step 5):
    # S-1 D6 (description before category), S-6 D12/D21 (method, day_of_month, token).
    assert list(models.RequestIn.model_fields) == ["description", "category"]
    assert list(models.ScheduleIn.model_fields) == ["method", "day_of_month", "token"]
    assert list(models.ManualPaymentIn.model_fields) == ["billing_month"]
    assert list(models.PaymentRunIn.model_fields) == ["today"]


# ------------------------------------------------------------------------- RequestIn (INV-4)


def test_inv4_valid_request_body_is_accepted():
    # INV-4; S-1 D4: an exact category and a non-blank description are accepted.
    parsed = models.RequestIn.model_validate_json(
        body(category=category(), description="Kitchen sink leaks"))
    assert parsed.category == category()
    assert parsed.description == "Kitchen sink leaks"


@pytest.mark.parametrize("raw_description, stored", [
    ("  Kitchen sink leaks  ", "Kitchen sink leaks"),
    ("\t\nKitchen sink leaks\r\n", "Kitchen sink leaks"),
    (" Kitchen sink leaks ", "Kitchen sink leaks"),  # str.strip() strips NBSP
    ("a  b", "a  b"),  # inner whitespace is kept
])
def test_inv4_s1_d9_description_is_stored_trimmed(raw_description, stored):
    # INV-4; S-1 D9: trimming is Python's str.strip().
    parsed = models.RequestIn.model_validate_json(
        body(category=category(), description=raw_description))
    assert parsed.description == stored
    assert parsed.description == raw_description.strip()


@pytest.mark.parametrize("raw_description", ["", " ", "   ", "\t", "\n", " \t\r\n ", " "])
def test_inv4_blank_description_is_required(raw_description):
    # INV-4; S-1 D9: blank after str.strip() -> "Description is required" (backend-design section 4).
    raw = body(category=category(), description=raw_description)
    assert message(models.RequestIn, raw) == "Description is required"


def test_inv4_description_exactly_max_chars_after_trim_is_accepted():
    # INV-4 boundary; S-1 D8, D9: len() of the trimmed string may equal MAX_DESCRIPTION_CHARS.
    text = "y" * settings.MAX_DESCRIPTION_CHARS
    parsed = models.RequestIn.model_validate_json(
        body(category=category(), description="  " + text + "\n"))
    assert parsed.description == text


def test_inv4_description_max_plus_one_is_too_long():
    # INV-4 boundary; S-1 D8, D9: one character over MAX_DESCRIPTION_CHARS.
    raw = body(category=category(), description="y" * (settings.MAX_DESCRIPTION_CHARS + 1))
    assert message(models.RequestIn, raw) == "Description is too long"


def test_inv4_length_is_counted_in_characters_not_bytes():
    # INV-4; S-1 D9: length is len() of the trimmed string, so a two-byte character counts once.
    text = "é" * settings.MAX_DESCRIPTION_CHARS
    parsed = models.RequestIn.model_validate_json(body(category=category(), description=text))
    assert parsed.description == text


def test_inv4_s1_d8_max_description_chars_is_read_at_validation_time(monkeypatch):
    # INV-4; S-1 D8: settings are read when a body is checked, so an override is seen.
    monkeypatch.setattr(settings, "MAX_DESCRIPTION_CHARS", 5)
    parsed = models.RequestIn.model_validate_json(body(category=category(), description=" abcde "))
    assert parsed.description == "abcde"
    raw = body(category=category(), description="abcdef")
    assert message(models.RequestIn, raw) == "Description is too long"


def test_inv4_s1_d8_request_categories_are_read_at_validation_time(monkeypatch):
    # INV-4; S-1 D8: an override of REQUEST_CATEGORIES is seen at validation time.
    original = category()
    monkeypatch.setattr(settings, "REQUEST_CATEGORIES", ["Zz-test-category"])
    parsed = models.RequestIn.model_validate_json(
        body(category="Zz-test-category", description="x"))
    assert parsed.category == "Zz-test-category"
    raw = body(category=original, description="x")
    assert message(models.RequestIn, raw) == "Unknown category"


@pytest.mark.parametrize("variant", [
    lambda c: c.lower() if c.lower() != c else c.upper(),  # case changed
    lambda c: c.upper() if c.upper() != c else c.lower(),
    lambda c: " " + c,  # category is not trimmed: exact match only
    lambda c: c + " ",
    lambda c: "",
    lambda c: c + "x",
])
def test_inv4_s1_d4_category_match_is_exact_and_case_sensitive(variant):
    # INV-4; S-1 D4: exact, case-sensitive match against REQUEST_CATEGORIES.
    value = variant(category())
    assert value not in settings.REQUEST_CATEGORIES
    raw = body(category=value, description="x")
    assert message(models.RequestIn, raw) == "Unknown category"


@pytest.mark.parametrize("fields", [
    {"category": "PLACEHOLDER"},                       # description missing
    {"description": "x"},                              # category missing
    {},                                                # both missing
    {"category": "PLACEHOLDER", "description": None},
    {"category": "PLACEHOLDER", "description": 5},
    {"category": "PLACEHOLDER", "description": ["x"]},
    {"category": "PLACEHOLDER", "description": {"a": "x"}},
    {"category": "PLACEHOLDER", "description": True},
    {"category": None, "description": "x"},
    {"category": 5, "description": "x"},
    {"category": ["PLACEHOLDER"], "description": "x"},
    {"category": False, "description": "x"},
])
def test_inv4_s1_d7_missing_or_non_string_field_is_invalid_request_body(fields):
    # INV-4; S-1 D7: a missing or non-string category or description -> "Invalid request body".
    fields = {k: (category() if v == "PLACEHOLDER" else
                  [category()] if v == ["PLACEHOLDER"] else v) for k, v in fields.items()}
    assert message(models.RequestIn, json.dumps(fields)) == INVALID_BODY


@pytest.mark.parametrize("fields", [
    {"description": " ", "category": 5},              # blank description, wrong-type category
    {"description": 5, "category": "no-such-category"},
    {"description": "", "category": None},
    {"description": " "},                              # blank description, category missing
])
def test_inv4_s1_d6_shape_beats_value_rules(fields):
    # S-1 D6 and backend-design section 5: body shape and types (step 4) before value rules (step 5).
    assert message(models.RequestIn, json.dumps(fields)) == INVALID_BODY


def test_inv4_s1_d6_description_too_long_with_wrong_type_category_is_invalid_body():
    # S-1 D6: shape first, even when the description is over the limit.
    raw = body(description="y" * (settings.MAX_DESCRIPTION_CHARS + 1), category=5)
    assert message(models.RequestIn, raw) == INVALID_BODY


@pytest.mark.parametrize("make_description, expected", [
    (lambda: " ", "Description is required"),
    (lambda: "y" * (settings.MAX_DESCRIPTION_CHARS + 1), "Description is too long"),
])
def test_inv4_s1_d6_description_checked_before_category(make_description, expected):
    # S-1 D6: description is checked before category; the first failure is returned.
    raw = body(description=make_description(), category="no-such-category")
    assert "no-such-category" not in settings.REQUEST_CATEGORIES
    assert message(models.RequestIn, raw) == expected


def test_inv4_s1_d7_extra_fields_are_ignored():
    # S-1 D7 and backend-design section 7: extra fields are ignored.
    parsed = models.RequestIn.model_validate_json(
        body(category=category(), description="x", status="Closed", id=99))
    assert parsed.model_dump() == {"description": "x", "category": category()}


# ------------------------------------------------------------------------ ScheduleIn (INV-7)


@pytest.mark.parametrize("method", ["ach", "debit", "credit"])
def test_inv7_s6_d21_valid_methods_are_accepted(method):
    # INV-7; S-6 D21 and section 5: method is ach, debit or credit.
    parsed = models.ScheduleIn.model_validate_json(
        body(method=method, day_of_month=5, token="pm_card_visa"))
    assert parsed.method == method
    assert parsed.day_of_month == 5
    assert parsed.token == "pm_card_visa"


@pytest.mark.parametrize("method", ["manual", "ACH", "Debit", "CREDIT", "", " ach", "ach ", "card"])
def test_inv7_s6_d21_unknown_method(method):
    # INV-7; S-6 D21: exact and case-sensitive; "manual" is "Unknown method".
    raw = body(method=method, day_of_month=5, token="pm_card_visa")
    assert message(models.ScheduleIn, raw) == "Unknown method"


@pytest.mark.parametrize("day", [1, 28])
def test_inv7_s6_d1_day_bounds_are_accepted(day):
    # INV-7 boundary; S-6 D1, D21: day_of_month 1 to 28.
    parsed = models.ScheduleIn.model_validate_json(
        body(method="debit", day_of_month=day, token="pm_card_visa"))
    assert parsed.day_of_month == day


@pytest.mark.parametrize("day", [0, 29, -1, 31, 100])
def test_inv7_s6_d21_day_out_of_range(day):
    # INV-7 boundary; S-6 D21: an integer outside 1 to 28 is "Day must be 1 to 28".
    raw = body(method="debit", day_of_month=day, token="pm_card_visa")
    assert message(models.ScheduleIn, raw) == "Day must be 1 to 28"


@pytest.mark.parametrize("day", [True, False, 1.0, 5.0, 5.5, "5", "05", None, [5], {"d": 5}])
def test_inv7_s6_d21_day_not_a_json_integer_is_invalid_request_body(day):
    # INV-7; S-6 D12, D21: day_of_month must be a JSON integer, not a bool, float or string.
    raw = body(method="debit", day_of_month=day, token="pm_card_visa")
    assert message(models.ScheduleIn, raw) == INVALID_BODY


@pytest.mark.parametrize("token", ["", " ", "   ", "\t", "\n", " \t\r\n "])
def test_inv7_s6_d21_blank_token_is_required(token):
    # INV-7; S-6 D21: an empty or whitespace-only token is "Token is required".
    raw = body(method="debit", day_of_month=5, token=token)
    assert message(models.ScheduleIn, raw) == "Token is required"


@pytest.mark.parametrize("token", [" pm_card_visa ", "\tpm_card_visa", "pm card visa"])
def test_inv7_s6_d21_token_is_not_trimmed(token):
    # INV-7; S-6 D21: the token is not trimmed, so a valid token keeps its whitespace.
    parsed = models.ScheduleIn.model_validate_json(
        body(method="debit", day_of_month=5, token=token))
    assert parsed.token == token


@pytest.mark.parametrize("fields", [
    {"day_of_month": 5, "token": "pm_card_visa"},                     # method missing
    {"method": "debit", "token": "pm_card_visa"},                     # day missing
    {"method": "debit", "day_of_month": 5},                           # token missing
    {},
    {"method": None, "day_of_month": 5, "token": "pm_card_visa"},
    {"method": 1, "day_of_month": 5, "token": "pm_card_visa"},
    {"method": ["debit"], "day_of_month": 5, "token": "pm_card_visa"},
    {"method": "debit", "day_of_month": 5, "token": None},
    {"method": "debit", "day_of_month": 5, "token": 42},
    {"method": "debit", "day_of_month": 5, "token": True},
    {"method": "debit", "day_of_month": 5, "token": ["pm_card_visa"]},
])
def test_inv7_s6_d12_missing_or_wrong_type_field_is_invalid_request_body(fields):
    # INV-7; S-6 D12: a missing field or a wrong type in any field -> "Invalid request body".
    assert message(models.ScheduleIn, json.dumps(fields)) == INVALID_BODY


@pytest.mark.parametrize("fields", [
    {"method": "x", "day_of_month": "5", "token": "pm_card_visa"},     # unknown method, string day
    {"method": "x", "day_of_month": 5},                                # unknown method, no token
    {"method": 5, "day_of_month": 0, "token": ""},                     # every value bad, method type
    {"method": "manual", "day_of_month": 0, "token": 7},               # token type last
    {"method": "debit", "day_of_month": 29, "token": None},
    {"method": "debit", "day_of_month": True, "token": ""},
])
def test_inv7_s6_d12_type_checks_run_for_all_fields_before_values(fields):
    # S-6 D12: type checks run for all three fields first, then values (backend-design section 5).
    assert message(models.ScheduleIn, json.dumps(fields)) == INVALID_BODY


@pytest.mark.parametrize("fields, expected", [
    ({"method": "x", "day_of_month": 0, "token": "pm_card_visa"}, "Unknown method"),
    ({"method": "x", "day_of_month": 0, "token": " "}, "Unknown method"),
    ({"method": "manual", "day_of_month": 5, "token": ""}, "Unknown method"),
    ({"method": "debit", "day_of_month": 0, "token": " "}, "Day must be 1 to 28"),
    ({"method": "credit", "day_of_month": 29, "token": ""}, "Day must be 1 to 28"),
    ({"method": "ach", "day_of_month": 28, "token": " "}, "Token is required"),
])
def test_inv7_s6_d12_values_checked_in_order_method_day_token(fields, expected):
    # INV-7; S-6 D12, D21: values are checked in the order method, day_of_month, token.
    assert message(models.ScheduleIn, json.dumps(fields)) == expected


def test_inv7_s1_d7_schedule_extra_fields_are_ignored():
    # S-1 D7 via S-6 D6, backend-design section 7: extra fields are ignored.
    parsed = models.ScheduleIn.model_validate_json(
        body(method="debit", day_of_month=5, token="pm_card_visa", active=False, unit_id=99))
    assert parsed.model_dump() == {"method": "debit", "day_of_month": 5, "token": "pm_card_visa"}


# ----------------------------------------------------------------- ManualPaymentIn (INV-14)


@pytest.mark.parametrize("month", ["2026-01", "2026-12", "2026-09", "2026-10", "2099-12"])
def test_inv14_s6_d37_valid_billing_month(month):
    # INV-14; S-6 D9 format, D37 step 5: YYYY-MM with month 01 to 12; a future month is accepted.
    parsed = models.ManualPaymentIn.model_validate_json(body(billing_month=month))
    assert parsed.billing_month == month


@pytest.mark.parametrize("month", [
    "2026-00", "2026-13", "2026-1", "2026-001", "202612", "26-12", "2026-12-01", "2026/12",
    " 2026-12", "2026-12 ", "2026-12\n", "", "    ", "YYYY-MM", "abcd-12", "2026-ab", "12-2026",
])
def test_inv14_s6_d37_invalid_billing_month(month):
    # INV-14; S-6 D37 step 5: not YYYY-MM with month 01 to 12 -> "Invalid billing month".
    assert message(models.ManualPaymentIn, body(billing_month=month)) == "Invalid billing month"


@pytest.mark.parametrize("fields", [
    {},
    {"billing_month": None},
    {"billing_month": 202612},
    {"billing_month": 13},
    {"billing_month": True},
    {"billing_month": ["2026-12"]},
    {"month": "2026-12"},
])
def test_inv14_s6_d37_missing_or_non_string_billing_month_is_invalid_request_body(fields):
    # INV-14; S-6 D37 step 5: a JSON object with a string billing_month, else "Invalid request body".
    assert message(models.ManualPaymentIn, json.dumps(fields)) == INVALID_BODY


def test_inv14_s1_d7_manual_payment_extra_fields_are_ignored():
    # S-1 D7, backend-design section 7: extra fields (for example an amount) are ignored.
    parsed = models.ManualPaymentIn.model_validate_json(
        body(billing_month="2026-12", amount_cents=1, method="debit"))
    assert parsed.model_dump() == {"billing_month": "2026-12"}


# ----------------------------------------------------------------------------- PaymentRunIn


def test_s6_d36_today_is_optional():
    # S-6 D36 step 3: today is optional; without it the model holds None.
    parsed = models.PaymentRunIn.model_validate_json("{}")
    assert parsed.today is None


@pytest.mark.parametrize("today", ["2026-12-05", "2026-01-01", "2026-12-31", "2024-02-29"])
def test_s6_d36_valid_today(today):
    # S-6 D36 step 3: a valid YYYY-MM-DD date (2024-02-29 is a real leap-year date).
    parsed = models.PaymentRunIn.model_validate_json(body(today=today))
    assert parsed.today == today


@pytest.mark.parametrize("today", [
    "2026-02-30",            # not a real date
    "2025-02-29",            # not a leap year
    "2026-13-01",
    "2026-00-10",
    "2026-12-00",
    "2026-12-32",
    "20261205",              # basic ISO format, not YYYY-MM-DD
    "2026-12-05T00:00:00",
    "2026-12-05 00:00",
    " 2026-12-05",
    "2026-12-05 ",
    "2026-12-05\n",
    "2026-12-5",
    "2026-1-05",
    "26-12-05",
    "2026/12/05",
    "05-12-2026",
    "2026-W49-6",            # ISO week date, not YYYY-MM-DD
    "2026-12",
    "",
    "today",
])
def test_s6_d36_invalid_today(today):
    # S-6 D36 step 3: today must be a valid YYYY-MM-DD date, otherwise "Invalid date".
    assert message(models.PaymentRunIn, body(today=today)) == "Invalid date"


@pytest.mark.parametrize("raw", [
    '{"today": null}',
    '{"today": 5}',
    '{"today": 20261205}',
    '{"today": true}',
    '{"today": ["2026-12-05"]}',
    '{"today": {"d": "2026-12-05"}}',
])
def test_s6_d36_today_present_but_not_a_string_is_invalid_request_body(raw):
    # S-6 D36 step 3: if present, today must be a string, otherwise "Invalid request body".
    assert message(models.PaymentRunIn, raw) == INVALID_BODY


def test_s6_d36_run_extra_fields_are_ignored():
    # S-1 D7, backend-design section 7: extra fields are ignored.
    parsed = models.PaymentRunIn.model_validate_json(body(community_id=1))
    assert parsed.today is None


# ---------------------------------------------------------------------------- response models


def test_backend_design_s4_request_out_fields():
    # backend-design section 4: RequestOut fields.
    assert set(models.RequestOut.model_fields) == {
        "id", "community_id", "unit_id", "category", "description", "status", "created_at"}


def test_backend_design_s4_schedule_out_fields_have_no_token():
    # INV-8; backend-design section 4 and S-6 section 5: ScheduleOut has no token field.
    assert set(models.ScheduleOut.model_fields) == {
        "id", "unit_id", "method", "day_of_month", "active"}


def test_backend_design_s4_payment_out_fields():
    # backend-design section 4; S-6 section 5 (failed_on is not part of PaymentOut).
    assert set(models.PaymentOut.model_fields) == {
        "id", "unit_id", "billing_month", "amount_cents", "method", "status", "attempt",
        "created_at"}


def test_backend_design_s4_run_result_out_fields():
    # backend-design section 4; S-6 D36 step 5: RunResultOut = {charged, failed, skipped}.
    assert set(models.RunResultOut.model_fields) == {"charged", "failed", "skipped"}


def test_inv8_schedule_out_drops_token_from_a_stored_row():
    # INV-8; S-6 section 5: the token is never returned, even when the source row carries it.
    row = {"id": 1, "unit_id": 12, "method": "ach", "day_of_month": 5, "active": True,
           "token": "pm_card_visa_secret", "created_at": "2026-12-01T00:00:00Z"}
    out = models.ScheduleOut.model_validate(row)
    dumped = out.model_dump()
    assert dumped == {"id": 1, "unit_id": 12, "method": "ach", "day_of_month": 5, "active": True}
    assert "token" not in dumped
    assert "pm_card_visa_secret" not in out.model_dump_json()


def test_inv8_schedule_out_json_schema_has_no_token():
    # INV-8; backend-design section 7: the published schema has no token property.
    schema = models.ScheduleOut.model_json_schema()
    assert set(schema["properties"]) == {"id", "unit_id", "method", "day_of_month", "active"}


def test_backend_design_s4_payment_out_drops_internal_columns():
    # backend-design section 4 and S-6 section 5: idempotency_key, processor_id and failed_on are
    # not part of PaymentOut.
    row = {"id": 7, "unit_id": 12, "billing_month": "2026-12", "amount_cents": 25000,
           "method": "debit", "status": "Failed", "attempt": 1,
           "created_at": "2026-12-05T00:00:00Z", "idempotency_key": "12:2026-12:1",
           "processor_id": "fake_1", "failed_on": "2026-12-05"}
    dumped = models.PaymentOut.model_validate(row).model_dump()
    assert dumped == {"id": 7, "unit_id": 12, "billing_month": "2026-12", "amount_cents": 25000,
                      "method": "debit", "status": "Failed", "attempt": 1,
                      "created_at": "2026-12-05T00:00:00Z"}
