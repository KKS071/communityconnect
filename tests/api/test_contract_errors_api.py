"""Contract error tests (FINAL-07, handout 4b): one test per (status, message) pair of every
route in docs/backend-design.md section 4, with the section 3 shape: body exactly
{"detail": <message>}, JSON, and no Location header (S-1 D21). Check order is section 5.

CD-001 pending markers: CD-1 (who may run / scope / today) on every POST /payment-runs test;
CD-3 on 409 "Dues are not set"; CD-4 on the seven new messages ("Payment run already in
progress", "Invalid date", "Internal server error", "Invalid billing month", "Payment already
recorded", "Scheduled payment is pending", "Dues are not set").
"""

import pytest

from tests.api.conftest import (
    DECLINED_TOKEN, MONTH, RUN_DAY, CrashAfterCharge, GatedProcessor, assert_error, history,
    install_processor, lenient_client, manual, manual_path, missing_id, payments_path, raw_post,
    requests_path, run, run_in_progress, run_ok, schedule, schedules_path, unknown_user_headers,
    without_id, expected_payment,
)

MAX_ID = 9223372036854775807  # S-1 D14

# S-1 D14: path ids must match ^[1-9][0-9]*$ and be at most MAX_ID.
BAD_PATH_IDS = ["abc", "0", "01", "-1", "1.5", str(MAX_ID + 1)]

# S-1 D15: the body must be a JSON object; empty, invalid JSON, an array or null get
# "Invalid request body". Sent raw so the test controls the exact bytes.
NON_OBJECT_BODIES = ["", "{not json", "[]", "null", "\"text\"", "5"]


def _caller_headers(w, kind):
    """Headers for each S-1 D1 / D14 caller failure."""
    real = str(w.users["R1"])
    return {
        "missing": {},
        "non_numeric": {"X-User-Id": "abc"},
        "zero": {"X-User-Id": "0"},
        "leading_zero": {"X-User-Id": "0" + real},
        "unknown": unknown_user_headers(w),
    }[kind]


CALLER_FAILURES = ["missing", "non_numeric", "zero", "leading_zero", "unknown"]


def _routes(w):
    """(method, path, json body) for each of the eight routes, valid apart from the caller."""
    mr = w.communities["MR"]
    return [
        ("POST", requests_path(w), {"category": "Plumbing", "description": "Leak"}),
        ("GET", requests_path(w), None),
        ("GET", f"/requests/{missing_id(w)}", None),
        ("POST", schedules_path(w), {"method": "debit", "day_of_month": 5, "token": "pm_card_visa"}),
        ("GET", f"{schedules_path(w)}/mine", None),
        ("GET", payments_path(w), None),
        ("POST", "/payment-runs", {"today": RUN_DAY}),
        ("POST", f"/communities/{mr}/units/{w.units['MR-12']}/manual-payments",
         {"billing_month": MONTH}),
    ]


# ================================================================ 401 "Unknown user" (all routes)

# backend-design section 4 (401 on every route), S-1 D1, D14; section 5 step 1.
# CD-001 pending: CD-1 (the /payment-runs row)
@pytest.mark.parametrize("kind", CALLER_FAILURES)
def test_401_unknown_user_on_every_route_api(api_world, kind):
    w = api_world
    headers = _caller_headers(w, kind)
    for method, path, body in _routes(w):
        resp = w.client.request(method, path, headers=headers, json=body)
        assert_error(resp, 401, "Unknown user")


# S-1 D14: a repeated X-User-Id header gets 401, even when both name R1.
def test_401_repeated_user_header_api(api_world):
    w = api_world
    headers = [("X-User-Id", str(w.users["R1"])), ("X-User-Id", str(w.users["R1"]))]
    resp = w.client.get(requests_path(w), headers=headers)
    assert_error(resp, 401, "Unknown user")


# Section 5: the caller (401) is checked before the path ids (404).
def test_401_before_bad_path_id_api(api_world):
    w = api_world
    resp = w.client.get("/communities/abc/requests", headers=unknown_user_headers(w))
    assert_error(resp, 401, "Unknown user")
    resp = w.client.post("/communities/abc/units/0/manual-payments",
                         headers=unknown_user_headers(w), json={"billing_month": MONTH})
    assert_error(resp, 401, "Unknown user")


# ================================================================ POST /communities/{id}/requests

# S-1 D14, R3, D10: bad, missing or hidden community -> 404 (AC-1, AC-2 route)
@pytest.mark.parametrize("community", BAD_PATH_IDS + ["missing"])
def test_post_requests_404_bad_community_id_api(api_world, community):
    w = api_world
    cid = missing_id(w) if community == "missing" else community
    resp = w.post(f"/communities/{cid}/requests", "R1",
                  json={"category": "Plumbing", "description": "Leak"})
    assert_error(resp, 404, "Not found")


# S-1 R3, D10, D19: only a resident of the community may POST
@pytest.mark.parametrize("user", ["M1", "B1", "ADMIN", "NOBODY", "R2"])
def test_post_requests_404_not_a_resident_api(api_world, user):
    w = api_world
    resp = w.post(requests_path(w, "MR"), user,
                  json={"category": "Plumbing", "description": "Leak"})
    assert_error(resp, 404, "Not found")


# S-1 D7, D15: not a JSON object -> "Invalid request body"
@pytest.mark.parametrize("content", NON_OBJECT_BODIES)
def test_post_requests_422_invalid_body_not_object_api(api_world, content):
    w = api_world
    resp = raw_post(w, requests_path(w), w.h("R1"), content)
    assert_error(resp, 422, "Invalid request body")


# S-1 D7: a missing or non-string field -> "Invalid request body"
@pytest.mark.parametrize("body", [
    {"description": "Leak"},
    {"category": "Plumbing"},
    {},
    {"category": 5, "description": "Leak"},
    {"category": "Plumbing", "description": 5},
    {"category": "Plumbing", "description": None},
    {"category": ["Plumbing"], "description": "Leak"},
])
def test_post_requests_422_invalid_body_fields_api(api_world, body):
    w = api_world
    assert_error(w.post(requests_path(w), "R1", json=body), 422, "Invalid request body")


# S-1 D9, D15 (AC-2)
def test_post_requests_422_description_required_api(api_world):
    w = api_world
    resp = w.post(requests_path(w), "R1", json={"category": "Plumbing", "description": "  "})
    assert_error(resp, 422, "Description is required")


# S-1 D8, D9, D15: over MAX_DESCRIPTION_CHARS after trimming
def test_post_requests_422_description_too_long_api(api_world):
    from app import settings

    w = api_world
    resp = w.post(requests_path(w), "R1", json={
        "category": "Plumbing", "description": "x" * (settings.MAX_DESCRIPTION_CHARS + 1)})
    assert_error(resp, 422, "Description is too long")


# S-1 D4 (exact, case-sensitive), section 7 edge case "plumbing"
@pytest.mark.parametrize("category", ["plumbing", "PLUMBING", "Plumbing ", "", "Roof"])
def test_post_requests_422_unknown_category_api(api_world, category):
    w = api_world
    resp = w.post(requests_path(w), "R1", json={"category": category, "description": "Leak"})
    assert_error(resp, 422, "Unknown category")


# S-1 D6: description is checked before category
def test_post_requests_422_description_checked_before_category_api(api_world):
    w = api_world
    resp = w.post(requests_path(w), "R1", json={"category": "Roof", "description": "   "})
    assert_error(resp, 422, "Description is required")


# ================================================================ GET /communities/{id}/requests

@pytest.mark.parametrize("community", BAD_PATH_IDS + ["missing"])
def test_get_requests_404_bad_community_id_api(api_world, community):
    w = api_world
    cid = missing_id(w) if community == "missing" else community
    assert_error(w.get(f"/communities/{cid}/requests", "R1"), 404, "Not found")


# S-1 D10 (AC-3 route)
@pytest.mark.parametrize("user", ["M1", "B1", "ADMIN", "NOBODY", "R2"])
def test_get_requests_404_not_a_resident_api(api_world, user):
    w = api_world
    assert_error(w.get(requests_path(w, "MR"), user), 404, "Not found")


# ================================================================ GET /requests/{id}

@pytest.mark.parametrize("request_id", BAD_PATH_IDS + ["missing", str(MAX_ID)])
def test_get_request_404_bad_or_missing_id_api(api_world, request_id):
    w = api_world
    rid = missing_id(w) if request_id == "missing" else request_id
    assert_error(w.get(f"/requests/{rid}", "R1"), 404, "Not found")


# S-1 R2, D2, D3 (AC-4, AC-6 route): another community's resident, a neighbor, a manager
@pytest.mark.parametrize("user", ["R2", "R3", "M1", "B1", "ADMIN", "NOBODY"])
def test_get_request_404_hidden_record_api(api_world, user):
    w = api_world
    created = w.submit("R1", "MR", category="Plumbing", description="Leak")
    assert created.status_code == 201
    assert_error(w.get(f"/requests/{created.json()['id']}", user), 404, "Not found")


# ================================================================ POST .../payment-schedules

@pytest.mark.parametrize("community", BAD_PATH_IDS + ["missing"])
def test_post_schedule_404_bad_community_id_api(api_world, community):
    w = api_world
    cid = missing_id(w) if community == "missing" else community
    resp = w.post(f"/communities/{cid}/payment-schedules", "R1",
                  json={"method": "debit", "day_of_month": 5, "token": "pm_card_visa"})
    assert_error(resp, 404, "Not found")


# S-6 D7: only a resident of the community
@pytest.mark.parametrize("user", ["M1", "B1", "ADMIN", "NOBODY", "R2"])
def test_post_schedule_404_not_a_resident_api(api_world, user):
    w = api_world
    resp = w.post(schedules_path(w, "MR"), user,
                  json={"method": "debit", "day_of_month": 5, "token": "pm_card_visa"})
    assert_error(resp, 404, "Not found")


@pytest.mark.parametrize("content", NON_OBJECT_BODIES)
def test_post_schedule_422_invalid_body_not_object_api(api_world, content):
    w = api_world
    assert_error(raw_post(w, schedules_path(w), w.h("R1"), content), 422, "Invalid request body")


# S-6 D12, D21: missing field or wrong type (day_of_month not an int or a bool)
@pytest.mark.parametrize("body", [
    {"day_of_month": 5, "token": "pm_card_visa"},
    {"method": "debit", "token": "pm_card_visa"},
    {"method": "debit", "day_of_month": 5},
    {"method": 1, "day_of_month": 5, "token": "pm_card_visa"},
    {"method": "debit", "day_of_month": "5", "token": "pm_card_visa"},
    {"method": "debit", "day_of_month": 5.0, "token": "pm_card_visa"},
    {"method": "debit", "day_of_month": True, "token": "pm_card_visa"},
    {"method": "debit", "day_of_month": None, "token": "pm_card_visa"},
    {"method": "debit", "day_of_month": 5, "token": 123},
    {"method": "debit", "day_of_month": 5, "token": None},
])
def test_post_schedule_422_invalid_body_fields_api(api_world, body):
    w = api_world
    assert_error(w.post(schedules_path(w), "R1", json=body), 422, "Invalid request body")


# S-6 D21: case-sensitive; "manual" is not a schedule method
@pytest.mark.parametrize("method", ["ACH", "Debit", "manual", "card", ""])
def test_post_schedule_422_unknown_method_api(api_world, method):
    w = api_world
    resp = w.post(schedules_path(w), "R1",
                  json={"method": method, "day_of_month": 5, "token": "pm_card_visa"})
    assert_error(resp, 422, "Unknown method")


# S-6 D1, D21; section 7 edge case "a day_of_month of 29 to 31"
@pytest.mark.parametrize("day_of_month", [0, -1, 29, 30, 31])
def test_post_schedule_422_day_out_of_range_api(api_world, day_of_month):
    w = api_world
    resp = w.post(schedules_path(w), "R1",
                  json={"method": "debit", "day_of_month": day_of_month, "token": "pm_card_visa"})
    assert_error(resp, 422, "Day must be 1 to 28")


# S-6 D21: the token is not trimmed; empty or whitespace-only is "Token is required"
@pytest.mark.parametrize("token", ["", "   ", "\t"])
def test_post_schedule_422_token_required_api(api_world, token):
    w = api_world
    resp = w.post(schedules_path(w), "R1",
                  json={"method": "debit", "day_of_month": 5, "token": token})
    assert_error(resp, 422, "Token is required")


# S-6 D12: type checks for all fields first, then values in the order method, day, token
@pytest.mark.parametrize("body, detail", [
    ({"method": "x", "day_of_month": "5", "token": "t"}, "Invalid request body"),
    ({"method": "x", "day_of_month": 0, "token": ""}, "Unknown method"),
    ({"method": "ach", "day_of_month": 0, "token": ""}, "Day must be 1 to 28"),
])
def test_post_schedule_422_check_order_api(api_world, body, detail):
    w = api_world
    assert_error(w.post(schedules_path(w), "R1", json=body), 422, detail)


# S-6 D11, D22 (409 after the body checks)
def test_post_schedule_409_schedule_already_exists_api(api_world):
    w = api_world
    first = schedule(w, method="ach")
    resp = w.post(schedules_path(w), "R1",
                  json={"method": "debit", "day_of_month": 7, "token": "pm_card_visa"})
    assert_error(resp, 409, "Schedule already exists")
    assert w.get(f"{schedules_path(w)}/mine", "R1").json() == first


# S-6 D22: body checks (422) come before the 409
def test_post_schedule_422_before_409_api(api_world):
    w = api_world
    schedule(w)
    resp = w.post(schedules_path(w), "R1",
                  json={"method": "debit", "day_of_month": 29, "token": "pm_card_visa"})
    assert_error(resp, 422, "Day must be 1 to 28")


# ================================================================ GET .../payment-schedules/mine

# S-6 D22: no schedule -> 404
def test_get_mine_404_no_schedule_api(api_world):
    w = api_world
    assert_error(w.get(f"{schedules_path(w)}/mine", "R1"), 404, "Not found")


@pytest.mark.parametrize("user", ["M1", "B1", "ADMIN", "NOBODY", "R2"])
def test_get_mine_404_not_a_resident_api(api_world, user):
    w = api_world
    schedule(w)  # R1's schedule exists; others still get 404 (S-6 D7)
    assert_error(w.get(f"{schedules_path(w, 'MR')}/mine", user), 404, "Not found")


@pytest.mark.parametrize("community", BAD_PATH_IDS + ["missing"])
def test_get_mine_404_bad_community_id_api(api_world, community):
    w = api_world
    cid = missing_id(w) if community == "missing" else community
    assert_error(w.get(f"/communities/{cid}/payment-schedules/mine", "R1"), 404, "Not found")


# ================================================================ GET .../payments?month=

# S-6 D8, D23, OQ4 (board members, admins, non-members, other communities' callers)
@pytest.mark.parametrize("user", ["B1", "ADMIN", "NOBODY", "R2", "M2", "R4"])
def test_get_payments_404_not_a_viewer_api(api_world, user):
    w = api_world
    assert_error(w.get(payments_path(w, "MR"), user), 404, "Not found")


@pytest.mark.parametrize("community", BAD_PATH_IDS + ["missing"])
def test_get_payments_404_bad_community_id_api(api_world, community):
    w = api_world
    cid = missing_id(w) if community == "missing" else community
    assert_error(w.get(f"/communities/{cid}/payments?month={MONTH}", "R1"), 404, "Not found")


# S-6 D9: month required, YYYY-MM with month 01 to 12
@pytest.mark.parametrize("query", ["", "?month=", "?month=2026-13", "?month=2026-00",
                                   "?month=2026-1", "?month=202612", "?month=2026-12-01",
                                   "?month=26-12", "?month=abcd-ef", "?other=2026-12"])
def test_get_payments_422_invalid_month_api(api_world, query):
    w = api_world
    path = f"/communities/{w.communities['MR']}/payments{query}"
    assert_error(w.get(path, "R1"), 422, "Invalid month")


# Section 5: role (404) before value rules (422)
def test_get_payments_404_before_invalid_month_api(api_world):
    w = api_world
    assert_error(w.get(payments_path(w, "MR", "2026-13"), "B1"), 404, "Not found")


# ================================================================ POST /payment-runs

# S-6 D36 "Demo only": with DEMO_MODE off the path is an unknown path (S-1 D21)
# CD-001 pending: CD-1
# FINAL-07 review: this test passes before the build, and that is correct, not an accident: with
# DEMO_MODE off the route must not exist (D36), so a 404 from an unknown path is the contract.
# The positive control for the route is in the api_world tests below (demo mode on).
@pytest.mark.parametrize("method", ["POST", "GET"])
def test_payment_runs_404_demo_mode_off_api(api_world_demo_off, method):
    w = api_world_demo_off
    schedule(w)
    resp = w.client.request(method, "/payment-runs", headers=w.h("M1"), json={"today": RUN_DAY})
    assert_error(resp, 404, "Not found")
    assert history(w) == []
    assert w.fake.calls == []


# S-6 D36 step 2: the caller must be a manager in at least one community
# CD-001 pending: CD-1 (who may run)
@pytest.mark.parametrize("user", ["R1", "B1", "ADMIN", "NOBODY"])
def test_payment_runs_404_not_a_manager_api(api_world, user):
    w = api_world
    schedule(w)
    assert_error(run(w, RUN_DAY, user), 404, "Not found")
    assert history(w) == []
    assert w.fake.calls == []

    # Positive control (FINAL-07 review), after the 404 checks: the route exists and the same
    # request from a manager runs. R1's day-5 debit schedule, created 2026-11-20, is due on
    # 2026-12-05 (S-6 D18, D25) and is charged once (D36 step 5, D16; backend-design section 4).
    assert run_ok(w, RUN_DAY, "M1") == {"charged": 1, "failed": 0, "skipped": 0}
    assert without_id(history(w)) == [expected_payment(w, status="Paid")]


# S-6 D36 step 3, S-1 D15: the body must be a JSON object
# CD-001 pending: CD-1
@pytest.mark.parametrize("content", NON_OBJECT_BODIES)
def test_payment_runs_422_invalid_body_not_object_api(api_world, content):
    w = api_world
    assert_error(raw_post(w, "/payment-runs", w.h("M1"), content), 422, "Invalid request body")


# S-6 D36 step 3: `today`, if present, must be a string
# CD-001 pending: CD-1
@pytest.mark.parametrize("today", [20261205, 5.5, True, ["2026-12-05"], {"d": "2026-12-05"}])
def test_payment_runs_422_today_not_a_string_api(api_world, today):
    w = api_world
    resp = w.client.post("/payment-runs", headers=w.h("M1"), json={"today": today})
    assert_error(resp, 422, "Invalid request body")


# S-6 D36 step 3: `today` must be a valid YYYY-MM-DD date
# CD-001 pending: CD-1, CD-4 ("Invalid date")
@pytest.mark.parametrize("today", ["2026-13-01", "2026-02-30", "2026-12-32", "20261205",
                                   "2026-12-5", "", "tomorrow", "2026-12-05T00:00:00"])
def test_payment_runs_422_invalid_date_api(api_world, today):
    w = api_world
    schedule(w)
    assert_error(run(w, today, "M1"), 422, "Invalid date")
    assert w.fake.calls == []


# S-6 D32, D36 step 4. The first run is held inside the processor by GatedProcessor, so it
# holds the run lock; the second request must get 409 and run nothing. This does not use the
# advisory-lock key, which the contract does not publish (see the FINAL-07 report).
# CD-001 pending: CD-1, CD-4 ("Payment run already in progress")
def test_payment_runs_409_run_already_in_progress_api(api_world):
    w = api_world
    gate = install_processor(w, GatedProcessor(declined_tokens=frozenset({DECLINED_TOKEN})))
    schedule(w)

    with run_in_progress(w, gate, RUN_DAY, "M1") as first:
        second = run(w, RUN_DAY, "M1")
        assert_error(second, 409, "Payment run already in progress")

    assert "error" not in first, first
    assert first["resp"].status_code == 200
    assert first["resp"].json() == {"charged": 1, "failed": 0, "skipped": 0}
    assert len(gate.calls) == 1  # "nothing runs" for the refused request (D32)
    assert without_id(history(w)) == [expected_payment(w, status="Paid")]


# S-6 D31, D36 step 6: an exception other than ProcessorUnavailable stops the run -> 500;
# payments already committed are kept.
# CD-001 pending: CD-1, CD-4 ("Internal server error")
def test_payment_runs_500_run_stopped_api(api_world):
    w = api_world
    install_processor(w, CrashAfterCharge(declined_tokens=frozenset({DECLINED_TOKEN})))
    schedule(w)
    resp = lenient_client().post("/payment-runs", headers=w.h("M1"), json={"today": RUN_DAY})
    assert_error(resp, 500, "Internal server error")
    assert "Traceback" not in resp.text and "simulated crash" not in resp.text
    assert without_id(history(w)) == [expected_payment(w, status="Pending")]


# ================================================================ POST .../manual-payments

# S-6 D37 step 2, S-1 D14: bad or missing community or unit id
# CD-001 pending: none (404 "Not found" is an existing message)
@pytest.mark.parametrize("which", ["community", "unit"])
@pytest.mark.parametrize("bad", BAD_PATH_IDS + ["missing"])
def test_manual_payment_404_bad_ids_api(api_world, which, bad):
    w = api_world
    bad_id = missing_id(w) if bad == "missing" else bad
    cid = bad_id if which == "community" else w.communities["MR"]
    uid = bad_id if which == "unit" else w.units["MR-12"]
    resp = w.post(f"/communities/{cid}/units/{uid}/manual-payments", "M1",
                  json={"billing_month": MONTH})
    assert_error(resp, 404, "Not found")
    assert history(w, user="M1") == []

    # Positive control (FINAL-07 review), after the 404 checks: the same caller and body with
    # valid ids get 201 PaymentOut (S-6 D37 success, D27; backend-design section 4).
    ok = manual(w, "MR-12", MONTH, user="M1")
    assert ok.status_code == 201, ok.text
    assert without_id([ok.json()]) == [expected_payment(w, method="manual")]


# S-6 D37 step 3: only a manager of community_id (residents, board, admins, non-members, a
# manager of another community all get 404, as in D8)
@pytest.mark.parametrize("user", ["R1", "B1", "ADMIN", "NOBODY", "M2"])
def test_manual_payment_404_not_a_manager_of_community_api(api_world, user):
    w = api_world
    assert_error(manual(w, "MR-12", MONTH, user=user), 404, "Not found")
    assert history(w, user="M1") == []

    # Positive control (FINAL-07 review), after the 404 checks: the same request from M1, a
    # manager of Mountain Ridge, gets 201 PaymentOut (S-6 D37 success; backend-design section 4).
    ok = manual(w, "MR-12", MONTH, user="M1")
    assert ok.status_code == 201, ok.text
    assert without_id([ok.json()]) == [expected_payment(w, method="manual")]


# S-6 D37 step 4: the unit must belong to community_id
@pytest.mark.parametrize("community, unit", [("MR", "PH-3"), ("PH", "MR-12"), ("MR", "EC-5")])
def test_manual_payment_404_unit_not_in_community_api(api_world, community, unit):
    w = api_world
    resp = w.post(manual_path(w, community, unit), "M1", json={"billing_month": MONTH})
    assert_error(resp, 404, "Not found")
    assert history(w, user="M1", community="MR") == []
    assert history(w, user="M1", community="PH") == []

    # Positive control (FINAL-07 review), after the 404 checks: the same caller and body on a
    # unit of Mountain Ridge get 201 PaymentOut (S-6 D37 success; backend-design section 4), and
    # nothing is recorded in Pine Hollow.
    ok = w.post(manual_path(w, "MR", "MR-12"), "M1", json={"billing_month": MONTH})
    assert ok.status_code == 201, ok.text
    assert without_id([ok.json()]) == [expected_payment(w, method="manual")]
    assert history(w, user="M1", community="PH") == []


# S-6 D37 step 5, S-1 D15
@pytest.mark.parametrize("content", NON_OBJECT_BODIES)
def test_manual_payment_422_invalid_body_not_object_api(api_world, content):
    w = api_world
    assert_error(raw_post(w, manual_path(w), w.h("M1"), content), 422, "Invalid request body")


# S-6 D37 step 5: a string billing_month is required
@pytest.mark.parametrize("body", [{}, {"billing_month": 202612}, {"billing_month": None},
                                  {"billing_month": ["2026-12"]}, {"month": "2026-12"}])
def test_manual_payment_422_invalid_body_fields_api(api_world, body):
    w = api_world
    assert_error(w.post(manual_path(w), "M1", json=body), 422, "Invalid request body")


# S-6 D37 step 5, D9, section 5 data (YYYY-MM with month 01 to 12)
# CD-001 pending: CD-4 ("Invalid billing month")
@pytest.mark.parametrize("month", ["2026-13", "2026-00", "2026-1", "202612", "26-12",
                                   "2026-12-01", "", "abcd-ef"])
def test_manual_payment_422_invalid_billing_month_api(api_world, month):
    w = api_world
    assert_error(manual(w, "MR-12", month), 422, "Invalid billing month")
    assert history(w, user="M1") == []


# S-6 D13, D27, D37 step 6: AlreadyPaid
# CD-001 pending: CD-4 ("Payment already recorded")
def test_manual_payment_409_already_recorded_api(api_world):
    w = api_world
    first = manual(w)
    assert first.status_code == 201
    assert_error(manual(w), 409, "Payment already recorded")
    assert history(w) == [first.json()]


# S-6 D27, D37 step 6, OQ5: a Pending scheduled charge stands. The processor is unavailable,
# so the run leaves attempt 1 Pending (D16).
# CD-001 pending: CD-1 (the run that makes the Pending payment), CD-4
def test_manual_payment_409_scheduled_payment_pending_api(api_world):
    w = api_world
    schedule(w)
    w.fake.unavailable = True
    assert run(w, RUN_DAY, "M1").json() == {"charged": 0, "failed": 0, "skipped": 1}
    pending = history(w)
    assert without_id(pending) == [expected_payment(w, status="Pending")]

    assert_error(manual(w), 409, "Scheduled payment is pending")
    assert history(w) == pending


# S-6 D27 (DuesNotConfigured), D30, D37 step 6. Elm Court has no dues set (api_world).
# CD-001 pending: CD-3 (409 vs 422), CD-4 ("Dues are not set")
def test_manual_payment_409_dues_not_set_api(api_world):
    w = api_world
    resp = manual(w, "EC-5", MONTH, user="M2", community="EC")
    assert_error(resp, 409, "Dues are not set")
    assert history(w, user="M2", community="EC") == []


# Section 5: value rules (422) before state (409)
# CD-001 pending: CD-4
def test_manual_payment_422_before_409_api(api_world):
    w = api_world
    assert manual(w).status_code == 201
    assert_error(manual(w, "MR-12", "2026-13"), 422, "Invalid billing month")
    assert_error(manual(w, "EC-5", "2026-13", user="M2", community="EC"),
                 422, "Invalid billing month")


# ================================================================ unknown path / method

# S-1 D21, backend-design section 4 last row
@pytest.mark.parametrize("path", ["/no-such-path", "/communities", "/requests",
                                  "/communities/1/requests/extra"])
def test_unknown_path_404_api(api_world, path):
    w = api_world
    assert_error(w.get(path, "R1"), 404, "Not found")


# S-1 D21: no trailing-slash redirect
def test_trailing_slash_404_no_redirect_api(api_world):
    w = api_world
    resp = w.client.get(f"{requests_path(w)}/", headers=w.h("R1"), follow_redirects=False)
    assert_error(resp, 404, "Not found")


# S-1 D21: unsupported method -> 405 "Method Not Allowed"
@pytest.mark.parametrize("method, path_kind", [
    ("DELETE", "request"), ("PUT", "request"), ("PATCH", "requests"), ("DELETE", "requests"),
    ("PUT", "schedules"), ("DELETE", "mine"), ("POST", "payments"), ("GET", "manual"),
])
def test_unsupported_method_405_api(api_world, method, path_kind):
    w = api_world
    created = w.submit("R1", "MR", category="Plumbing", description="Leak").json()
    path = {
        "request": f"/requests/{created['id']}",
        "requests": requests_path(w),
        "schedules": schedules_path(w),
        "mine": f"{schedules_path(w)}/mine",
        "payments": payments_path(w),
        "manual": manual_path(w),
    }[path_kind]
    resp = w.client.request(method, path, headers=w.h("R1"))
    assert_error(resp, 405, "Method Not Allowed")


# S-6 D36: in demo mode the route exists, so another method on it is 405, not 404.
# CD-001 pending: CD-1
def test_payment_runs_wrong_method_405_api(api_world):
    w = api_world
    assert_error(w.get("/payment-runs", "M1"), 405, "Method Not Allowed")
