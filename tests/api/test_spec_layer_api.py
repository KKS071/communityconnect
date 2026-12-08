"""Spec-layer and invariant tests (FINAL-07, handout 2c and 4b).

- OpenAPI: backend-design section 7 (typed models published; ScheduleOut has no token), S-1 D7
  (FA-3).
- Content-Type is not checked (S-1 D15, backend-design section 5).
- Check order with malformed JSON (backend-design section 5: 401, then 404, then 422).
- One test_inv<N>_... per INV-1 to INV-17 (backend-design section 2), each trying to break the
  invariant through the API.

CD-001 pending markers: CD-1 on every test that calls POST /payment-runs; CD-4 where a new
message is asserted; CD-3 where "Dues are not set" is asserted.
"""

import json
import re

import pytest

from tests.api.conftest import (
    CREATED_AT, DECLINED_TOKEN, DUE_DAY, DUES_CENTS, GOOD_TOKEN, MONTH, PAYMENT_OUT_FIELDS,
    REQUEST_OUT_FIELDS, RUN_DAY, RUN_RESULT_FIELDS, SCHEDULE_OUT_FIELDS, CrashAfterCharge,
    GatedProcessor, assert_error, day, expected_payment, history, install_processor,
    lenient_client, manual, manual_path, missing_id, payments_path, raw_post, requests_path,
    run, run_in_progress, run_ok, schedule, schedules_path, unknown_user_headers, without_id,
)
from tests.helpers import count_requests

# ================================================================ OpenAPI (section 7)

RUNS = "/payment-runs"
REQUESTS = "/communities/{community_id}/requests"
SCHEDULES = "/communities/{community_id}/payment-schedules"
MINE = "/communities/{community_id}/payment-schedules/mine"
PAYMENTS = "/communities/{community_id}/payments"
MANUAL = "/communities/{community_id}/units/{unit_id}/manual-payments"
REQUEST_DETAIL = "/requests/{request_id}"


def _openapi(w):
    resp = w.client.get("/openapi.json")
    assert resp.status_code == 200
    return resp.json()


def _resolve(spec, schema):
    """Follow a local $ref (or a single-item allOf) to the schema object."""
    while True:
        if "$ref" in schema:
            name = schema["$ref"].split("/")[-1]
            schema = spec["components"]["schemas"][name]
        elif "allOf" in schema and len(schema["allOf"]) == 1:
            schema = schema["allOf"][0]
        else:
            return schema


def _request_schema(spec, path, method="post"):
    body = spec["paths"][path][method]["requestBody"]
    return _resolve(spec, body["content"]["application/json"]["schema"])


def _response_schema(spec, path, method, status):
    content = spec["paths"][path][method]["responses"][status]["content"]
    return _resolve(spec, content["application/json"]["schema"])


# Section 7, section 4 request bodies: RequestIn, ScheduleIn, ManualPaymentIn, PaymentRunIn.
# CD-001 pending: CD-1 (the PaymentRunIn row: route and `today`)
@pytest.mark.parametrize("path, fields, required", [
    (REQUESTS, {"category", "description"}, {"category", "description"}),
    (SCHEDULES, {"method", "day_of_month", "token"}, {"method", "day_of_month", "token"}),
    (MANUAL, {"billing_month"}, {"billing_month"}),
    (RUNS, {"today"}, set()),  # S-6 D36: `today` optional
])
def test_openapi_publishes_request_body_schemas_api(api_world, path, fields, required):
    spec = _openapi(api_world)
    schema = _request_schema(spec, path)
    assert set(schema["properties"]) == fields
    assert set(schema.get("required", [])) == required


# Section 7: the model names RequestIn, ScheduleIn, ManualPaymentIn, PaymentRunIn and the four
# response models are published as components. (Contract gap: section 7 names the Python
# models, not the OpenAPI component names; see the FINAL-07 report.)
# CD-001 pending: CD-1 (PaymentRunIn, RunResultOut)
def test_openapi_publishes_named_models_api(api_world):
    names = set(_openapi(api_world)["components"]["schemas"])
    assert {"RequestIn", "ScheduleIn", "ManualPaymentIn", "PaymentRunIn",
            "RequestOut", "ScheduleOut", "PaymentOut", "RunResultOut"} <= names


# Section 4 response models, section 7.
# CD-001 pending: CD-1 (the RunResultOut row)
@pytest.mark.parametrize("path, method, status, fields", [
    (REQUESTS, "post", "201", REQUEST_OUT_FIELDS),
    (REQUEST_DETAIL, "get", "200", REQUEST_OUT_FIELDS),
    (SCHEDULES, "post", "201", SCHEDULE_OUT_FIELDS),
    (MINE, "get", "200", SCHEDULE_OUT_FIELDS),
    (MANUAL, "post", "201", PAYMENT_OUT_FIELDS),
    (RUNS, "post", "200", RUN_RESULT_FIELDS),
])
def test_openapi_publishes_response_models_api(api_world, path, method, status, fields):
    spec = _openapi(api_world)
    assert set(_response_schema(spec, path, method, status)["properties"]) == fields


# Section 4: list responses are arrays of RequestOut and PaymentOut.
def test_openapi_publishes_list_response_models_api(api_world):
    spec = _openapi(api_world)
    for path, fields in [(REQUESTS, REQUEST_OUT_FIELDS), (PAYMENTS, PAYMENT_OUT_FIELDS)]:
        schema = _response_schema(spec, path, "get", "200")
        assert schema["type"] == "array"
        assert set(_resolve(spec, schema["items"])["properties"]) == fields


# Section 7 and INV-8: ScheduleOut has no `token` field, so a token cannot be returned.
def test_openapi_schedule_out_has_no_token_api(api_world):
    spec = _openapi(api_world)
    for path, method, status in [(SCHEDULES, "post", "201"), (MINE, "get", "200")]:
        props = _response_schema(spec, path, method, status)["properties"]
        assert "token" not in props
        assert set(props) == SCHEDULE_OUT_FIELDS
    assert "token" not in spec["components"]["schemas"]["ScheduleOut"]["properties"]


# ================================================================ Content-Type (S-1 D15)

# S-1 D15, backend-design section 5: Content-Type is not checked; a JSON object sent as
# text/plain is accepted.
def test_text_plain_json_body_accepted_for_request_api(api_world):
    w = api_world
    body = json.dumps({"category": "Plumbing", "description": "Kitchen sink leaks"})
    resp = raw_post(w, requests_path(w), w.h("R1"), body, content_type="text/plain")
    assert resp.status_code == 201
    assert resp.json()["description"] == "Kitchen sink leaks"
    assert resp.json()["status"] == "Open"


def test_text_plain_json_body_accepted_for_schedule_api(api_world):
    w = api_world
    body = json.dumps({"method": "ach", "day_of_month": 5, "token": GOOD_TOKEN})
    resp = raw_post(w, schedules_path(w), w.h("R1"), body, content_type="text/plain")
    assert resp.status_code == 201
    assert resp.json() == {"id": resp.json()["id"], "unit_id": w.units["MR-12"],
                           "method": "ach", "day_of_month": 5, "active": True}


def test_text_plain_json_body_accepted_for_manual_payment_api(api_world):
    w = api_world
    body = json.dumps({"billing_month": MONTH})
    resp = raw_post(w, manual_path(w), w.h("M1"), body, content_type="text/plain")
    assert resp.status_code == 201
    assert without_id([resp.json()]) == [expected_payment(w, method="manual")]


# ================================================================ check order (section 5)

def _malformed_targets(w):
    return [requests_path(w), schedules_path(w), manual_path(w), "/payment-runs"]


# Section 5 steps 1 and 4: an unknown user with malformed JSON gets 401, not 422.
# CD-001 pending: CD-1 (the /payment-runs target)
def test_malformed_json_from_unknown_user_is_401_api(api_world):
    w = api_world
    for path in _malformed_targets(w):
        assert_error(raw_post(w, path, unknown_user_headers(w), "{not json"), 401, "Unknown user")


# Section 5 steps 3 and 4: a non-member with malformed JSON gets 404, not 422 (S-1 D6, S-6
# D22, D36, D37).
# CD-001 pending: CD-1 (the /payment-runs target)
def test_malformed_json_from_non_member_is_404_api(api_world):
    w = api_world
    for path in _malformed_targets(w):
        assert_error(raw_post(w, path, w.h("NOBODY"), "{not json"), 404, "Not found")

    # Positive control for the two new routes (FINAL-07 review), after the 404 checks: the same
    # malformed body from M1, a manager, reaches step 4 and gets 422 (section 5 step 4; S-6 D36
    # step 3, D37 step 5; S-1 D15).
    for path in (manual_path(w), "/payment-runs"):
        assert_error(raw_post(w, path, w.h("M1"), "{not json"), 422, "Invalid request body")


# Section 5 step 3: a member without the needed role also gets 404 before the body is read.
# CD-001 pending: CD-1 (R1 is not a manager, so /payment-runs is 404)
def test_malformed_json_from_wrong_role_is_404_api(api_world):
    w = api_world
    assert_error(raw_post(w, requests_path(w), w.h("M1"), "{not json"), 404, "Not found")
    assert_error(raw_post(w, schedules_path(w), w.h("B1"), "{not json"), 404, "Not found")
    assert_error(raw_post(w, manual_path(w), w.h("R1"), "{not json"), 404, "Not found")
    assert_error(raw_post(w, "/payment-runs", w.h("R1"), "{not json"), 404, "Not found")

    # Positive control for the two new routes (FINAL-07 review), after the 404 checks: with the
    # needed role (M1, a manager of Mountain Ridge) the same malformed body gets 422 (section 5
    # step 4; S-6 D36 step 3, D37 step 5; S-1 D15).
    assert_error(raw_post(w, manual_path(w), w.h("M1"), "{not json"), 422, "Invalid request body")
    assert_error(raw_post(w, "/payment-runs", w.h("M1"), "{not json"), 422, "Invalid request body")


# ================================================================ invariants (section 2)

# INV-1; S-1 R1, D2: lists and details hold only the caller's own requests in a community
# where they are a resident.
def test_inv1_resident_sees_only_own_requests_api(api_world):
    w = api_world
    mine = w.submit("R1", "MR", category="Plumbing", description="Mine").json()
    neighbor = w.submit("R3", "MR", category="Plumbing", description="Neighbor").json()
    other = w.submit("R2", "PH", category="Plumbing", description="Other HOA").json()

    assert w.list_requests("R1", "MR").json() == [mine]
    assert_error(w.get(f"/requests/{neighbor['id']}", "R1"), 404, "Not found")
    assert_error(w.get(f"/requests/{other['id']}", "R1"), 404, "Not found")
    assert_error(w.list_requests("R1", "PH"), 404, "Not found")  # not a resident there


# INV-2; S-1 R2, D3, D21; S-6 D7, D8: a hidden record and a missing one get the same response.
def test_inv2_hidden_record_same_as_missing_api(api_world):
    w = api_world
    hidden = w.submit("R1", "MR", category="Plumbing", description="Hidden").json()
    schedule(w)
    pairs = [
        (f"/requests/{hidden['id']}", f"/requests/{missing_id(w)}", "R2"),
        (requests_path(w, "MR"), f"/communities/{missing_id(w)}/requests", "R2"),
        (f"{schedules_path(w, 'MR')}/mine", f"/communities/{missing_id(w)}/payment-schedules/mine",
         "M1"),
        (payments_path(w, "MR"), f"/communities/{missing_id(w)}/payments?month={MONTH}", "B1"),
    ]
    for hidden_path, missing_path, user in pairs:
        a, b = w.get(hidden_path, user), w.get(missing_path, user)
        assert_error(a, 404, "Not found")
        assert (a.status_code, a.content, a.headers["content-type"]) == \
               (b.status_code, b.content, b.headers["content-type"])


# INV-3; S-1 R3, D10; S-6 D7: only a resident creates or reads a request or a schedule.
@pytest.mark.parametrize("user", ["M1", "B1", "ADMIN", "NOBODY"])
def test_inv3_only_residents_create_or_read_requests_and_schedules_api(api_world, user):
    w = api_world
    before = count_requests()
    assert_error(w.submit(user, "MR", category="Plumbing", description="x"), 404, "Not found")
    assert count_requests() == before
    assert_error(w.list_requests(user, "MR"), 404, "Not found")
    resp = w.post(schedules_path(w), user,
                  json={"method": "debit", "day_of_month": 5, "token": GOOD_TOKEN})
    assert_error(resp, 404, "Not found")
    assert_error(w.get(f"{schedules_path(w)}/mine", user), 404, "Not found")
    assert_error(w.get(f"{schedules_path(w)}/mine", "R1"), 404, "Not found")  # none created


# INV-4; S-1 section 5, D4, D8, D9: exact category; trimmed description 1..MAX, stored trimmed.
def test_inv4_category_and_trimmed_description_rules_api(api_world):
    from app import settings

    w = api_world
    limit = settings.MAX_DESCRIPTION_CHARS
    before = count_requests()
    for category in settings.REQUEST_CATEGORIES:
        assert_error(w.submit("R1", "MR", category=category.lower() + "x", description="d"),
                     422, "Unknown category")
    assert_error(w.submit("R1", "MR", description="y" * (limit + 1)), 422,
                 "Description is too long")
    assert count_requests() == before

    # Fits only after trimming (S-1 section 7): accepted and stored trimmed (D9).
    padded = "  " + "z" * limit + "  "
    resp = w.submit("R1", "MR", category=settings.REQUEST_CATEGORIES[0], description=padded)
    assert resp.status_code == 201
    assert resp.json()["description"] == "z" * limit
    assert resp.json()["category"] == settings.REQUEST_CATEGORIES[0]


# INV-5; S-1 R4, R5, D7 (extra fields ignored), D20: a new request is Open whatever the body
# says, and every rejected POST adds nothing.
def test_inv5_new_request_open_and_rejected_post_adds_nothing_api(api_world):
    w = api_world
    before = count_requests()
    resp = w.post(requests_path(w), "R1", json={
        "category": "Plumbing", "description": "Leak", "status": "Resolved",
        "unit_id": w.units["MR-20"], "id": 1, "created_at": "2000-01-01T00:00:00Z"})
    assert resp.status_code == 201
    created = resp.json()
    assert created["status"] == "Open"
    assert created["unit_id"] == w.units["MR-12"]
    assert created["created_at"] != "2000-01-01T00:00:00Z"
    assert count_requests() == before + 1

    for body in [{"category": "Plumbing", "description": ""},
                 {"category": "bad", "description": "x"}, {"category": "Plumbing"}]:
        assert w.post(requests_path(w), "R1", json=body).status_code == 422
    assert raw_post(w, requests_path(w), w.h("R1"), "{not json").status_code == 422
    assert count_requests() == before + 1
    assert w.list_requests("R1", "MR").json() == [created]


# INV-6; S-6 section 5, D11, D22: at most one schedule per unit, whichever resident creates it.
def test_inv6_one_schedule_per_unit_api(api_world):
    from app import seed

    w = api_world
    co_resident = seed.create_user()  # a second resident of unit 12 (S-1 D17)
    seed.add_membership(co_resident, w.communities["MR"], "resident", w.units["MR-12"])
    first = schedule(w, method="debit")

    resp = w.client.post(schedules_path(w), headers={"X-User-Id": str(co_resident)},
                         json={"method": "credit", "day_of_month": 9, "token": GOOD_TOKEN})
    assert_error(resp, 409, "Schedule already exists")
    resp = w.post(schedules_path(w), "R1",
                  json={"method": "credit", "day_of_month": 9, "token": GOOD_TOKEN})
    assert_error(resp, 409, "Schedule already exists")

    mine = w.client.get(f"{schedules_path(w)}/mine", headers={"X-User-Id": str(co_resident)})
    assert mine.json() == first
    assert w.get(f"{schedules_path(w)}/mine", "R1").json() == first


# INV-7; S-6 D1, D21: method, day 1..28 and a non-blank token; a rejected schedule is not saved.
def test_inv7_schedule_value_rules_api(api_world):
    w = api_world
    for body, detail in [
        ({"method": "manual", "day_of_month": 5, "token": GOOD_TOKEN}, "Unknown method"),
        ({"method": "debit", "day_of_month": 29, "token": GOOD_TOKEN}, "Day must be 1 to 28"),
        ({"method": "debit", "day_of_month": 0, "token": GOOD_TOKEN}, "Day must be 1 to 28"),
        ({"method": "debit", "day_of_month": 5, "token": "  "}, "Token is required"),
    ]:
        assert_error(w.post(schedules_path(w), "R1", json=body), 422, detail)
    assert_error(w.get(f"{schedules_path(w)}/mine", "R1"), 404, "Not found")
    for day_of_month in (1, 28):  # both bounds are valid (D1)
        user = "R1" if day_of_month == 1 else "R3"
        created = schedule(w, user=user, day_of_month=day_of_month)
        assert created["day_of_month"] == day_of_month


# INV-8; S-6 section 5: the token never appears in an API response.
# CD-001 pending: CD-1
def test_inv8_token_never_returned_api(api_world):
    w = api_world
    secret = "pm_card_visa_secret_marker"
    created = w.post(schedules_path(w), "R1",
                     json={"method": "debit", "day_of_month": DUE_DAY, "token": secret})
    assert created.status_code == 201
    assert "token" not in created.json() and secret not in created.text
    mine = w.get(f"{schedules_path(w)}/mine", "R1")
    assert "token" not in mine.json() and secret not in mine.text
    dup = w.post(schedules_path(w), "R1",
                 json={"method": "debit", "day_of_month": DUE_DAY, "token": secret})
    assert_error(dup, 409, "Schedule already exists")

    ran = run(w, RUN_DAY, "M1")
    assert ran.status_code == 200 and secret not in ran.text
    for user in ("R1", "M1"):
        listed = w.get(payments_path(w), user)
        assert listed.status_code == 200 and secret not in listed.text
    assert secret not in w.client.get("/openapi.json").text


# INV-9; S-6 R1: at most one Paid payment per unit and month, whatever its method.
# CD-001 pending: CD-1, CD-4 ("Payment already recorded")
def test_inv9_one_paid_payment_per_unit_month_api(api_world):
    w = api_world
    schedule(w)
    assert run_ok(w, RUN_DAY) == {"charged": 1, "failed": 0, "skipped": 0}
    assert_error(manual(w), 409, "Payment already recorded")
    for n in (DUE_DAY, DUE_DAY + 1, 28):
        run_ok(w, day(n))
    paid = [p for p in history(w) if p["status"] == "Paid"]
    assert without_id(paid) == [expected_payment(w, status="Paid", method="debit")]


# INV-10; S-6 R2, D4, section 5 key format: each processor call uses its own payment's key,
# and no two payments share a key.
# CD-001 pending: CD-1
def test_inv10_each_attempt_uses_its_own_idempotency_key_api(api_world):
    from app import settings

    w = api_world
    delay = settings.RETRY_DELAY_DAYS
    assert delay >= 1 and DUE_DAY + delay <= 28 and settings.MAX_PAYMENT_ATTEMPTS >= 2
    schedule(w, token=DECLINED_TOKEN)                         # unit 12: attempt 1, then retry
    schedule(w, user="R3", token=GOOD_TOKEN)                  # unit 20: attempt 1 only
    run_ok(w, RUN_DAY)
    run_ok(w, day(DUE_DAY + delay))

    u12, u20 = w.units["MR-12"], w.units["MR-20"]
    keys = [call[2] for call in w.fake.calls]
    assert sorted(keys) == sorted([f"{u12}:{MONTH}:1", f"{u20}:{MONTH}:1", f"{u12}:{MONTH}:2"])
    assert len(set(keys)) == len(keys)


# INV-11; S-6 R3, D25: a run creates nothing for a unit and month already Paid.
# CD-001 pending: CD-1
def test_inv11_run_creates_nothing_for_paid_month_api(api_world):
    w = api_world
    schedule(w)
    assert run_ok(w, RUN_DAY)["charged"] == 1
    paid = history(w)
    for n in (DUE_DAY, DUE_DAY + 1, 15, 28):
        assert run_ok(w, day(n)) == {"charged": 0, "failed": 0, "skipped": 1}
    assert history(w) == paid
    assert len(w.fake.calls) == 1


# INV-12; S-6 D27, OQ5: a manual payment is refused while the month has a Pending payment or
# is Paid, and is recorded when the month has only Failed attempts.
# CD-001 pending: CD-1, CD-4 ("Scheduled payment is pending", "Payment already recorded")
def test_inv12_manual_payment_refused_while_pending_or_paid_api(api_world):
    w = api_world
    schedule(w)                                    # R1, unit 12: Pending, then Paid
    schedule(w, user="R3", token=DECLINED_TOKEN)   # R3, unit 20: Failed only
    w.fake.unavailable = True
    assert run_ok(w, RUN_DAY) == {"charged": 0, "failed": 0, "skipped": 2}
    assert_error(manual(w, "MR-12"), 409, "Scheduled payment is pending")
    assert_error(manual(w, "MR-20"), 409, "Scheduled payment is pending")

    w.fake.unavailable = False
    result = run_ok(w, RUN_DAY)
    assert (result["charged"], result["failed"]) == (1, 1)   # D26 replay settles both
    assert_error(manual(w, "MR-12"), 409, "Payment already recorded")

    recorded = manual(w, "MR-20")                  # only a Failed attempt: recorded (D27)
    assert recorded.status_code == 201
    assert without_id(history(w, user="R3")) == [
        expected_payment(w, unit="MR-20", status="Failed", attempt=1),
        expected_payment(w, unit="MR-20", method="manual", status="Paid", attempt=1),
    ]


# INV-13; S-6 D35 (AGENT-03 F-11): a Paid or Failed payment is never overwritten by later
# runs, retries or manual payments.
# CD-001 pending: CD-1, CD-4
def test_inv13_completed_payment_never_overwritten_api(api_world):
    from app import settings

    w = api_world
    delay = settings.RETRY_DELAY_DAYS
    assert delay >= 1 and DUE_DAY + delay <= 28 and settings.MAX_PAYMENT_ATTEMPTS >= 2
    schedule(w, token=DECLINED_TOKEN)
    run_ok(w, RUN_DAY)
    failed = history(w)
    assert without_id(failed) == [expected_payment(w, status="Failed")]

    w.fake.declined_tokens = frozenset()             # the retry now succeeds
    run_ok(w, day(DUE_DAY + delay))
    after_retry = history(w)
    assert after_retry[0] == failed[0]               # the Failed attempt is unchanged
    assert without_id(after_retry[1:]) == [expected_payment(w, status="Paid", attempt=2)]

    w.fake.declined_tokens = frozenset({DECLINED_TOKEN})
    for n in (DUE_DAY + delay, 28):
        run_ok(w, day(n))
    assert_error(manual(w), 409, "Payment already recorded")
    assert history(w) == after_retry


# INV-14; S-6 section 5, D9: amount_cents > 0 and billing_month YYYY-MM with month 01..12.
# CD-001 pending: CD-4 ("Invalid billing month")
def test_inv14_amount_positive_and_billing_month_format_api(api_world):
    w = api_world
    for bad in ("2026-13", "2026-00", "2026-1", "202612"):
        assert_error(manual(w, "MR-12", bad), 422, "Invalid billing month")
        assert_error(w.get(payments_path(w, month=bad), "M1"), 422, "Invalid month")
    recorded = manual(w, "MR-12", "2027-01")  # a future month is accepted (D9, D37)
    assert recorded.status_code == 201
    body = recorded.json()
    assert body["amount_cents"] == DUES_CENTS and body["amount_cents"] > 0
    assert re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", body["billing_month"])
    assert body["billing_month"] == "2027-01"


# INV-15; S-6 D32 (FA-2): at most one API-started run at a time, and the lock is released when
# a run ends, including when it stops with an error (D31).
# CD-001 pending: CD-1, CD-4 ("Payment run already in progress", "Internal server error")
def test_inv15_one_api_run_at_a_time_and_lock_released_api(api_world):
    w = api_world
    gate = install_processor(w, GatedProcessor(declined_tokens=frozenset({DECLINED_TOKEN})))
    schedule(w)
    with run_in_progress(w, gate, RUN_DAY, "M1") as first:
        # A second manager, in another community, is refused too (S-6 D36 scope).
        assert_error(run(w, RUN_DAY, "M2"), 409, "Payment run already in progress")
        assert_error(run(w, RUN_DAY, "M1"), 409, "Payment run already in progress")
    assert "error" not in first, first  # FINAL-07 review: report the exception, not a KeyError
    assert first["resp"].status_code == 200
    assert len(gate.calls) == 1

    # Released after success: the next run is not refused.
    assert run_ok(w, RUN_DAY) == {"charged": 0, "failed": 0, "skipped": 1}

    # Released after a stopped run (500): the next run is not refused.
    crash = install_processor(w, CrashAfterCharge(declined_tokens=frozenset({DECLINED_TOKEN})))
    schedule(w, user="R3")
    client = lenient_client()
    assert_error(run(w, RUN_DAY, "M1", client=client), 500, "Internal server error")
    after = run(w, RUN_DAY, "M1", client=client)
    assert after.status_code == 200
    assert after.json()["charged"] == 1  # the D26 replay settles unit 20's Pending attempt
    assert {call[2] for call in crash.calls} == {f"{w.units['MR-20']}:{MONTH}:1"}


# INV-16; S-6 D8, D23, OQ4: the unit's own resident, or a manager of that community (all its
# units, and only that community); everyone else gets 404.
# CD-001 pending: CD-1
def test_inv16_payments_listed_only_to_unit_resident_or_manager_api(api_world):
    w = api_world
    schedule(w, user="R1")
    schedule(w, user="R3")
    assert run_ok(w, RUN_DAY) == {"charged": 2, "failed": 0, "skipped": 0}

    r1 = history(w, user="R1")
    r3 = history(w, user="R3")
    assert [p["unit_id"] for p in r1] == [w.units["MR-12"]]
    assert [p["unit_id"] for p in r3] == [w.units["MR-20"]]
    managed = history(w, user="M1")
    assert managed == sorted(r1 + r3, key=lambda p: (p["unit_id"], p["attempt"], p["id"]))
    assert history(w, user="M1", community="PH") == []   # D23: only the path community
    for user in ("B1", "ADMIN", "NOBODY", "M2", "R2", "R4"):
        assert_error(w.get(payments_path(w, "MR"), user), 404, "Not found")


# INV-17; S-6 D37 (FA-2): only a manager of the community records a manual payment, and only
# for a unit of that community.
def test_inv17_manual_payment_only_by_manager_for_own_unit_api(api_world):
    w = api_world
    for user in ("R1", "R3", "B1", "ADMIN", "NOBODY", "M2", "R4"):
        assert_error(manual(w, "MR-12", MONTH, user=user), 404, "Not found")
    assert_error(manual(w, "EC-5", MONTH, user="M1", community="EC"), 404, "Not found")
    assert_error(manual(w, "PH-3", MONTH, user="M1", community="MR"), 404, "Not found")
    assert_error(manual(w, "MR-12", MONTH, user="M1", community="PH"), 404, "Not found")
    assert history(w, user="M1", community="MR") == []
    assert history(w, user="M1", community="PH") == []
    assert history(w, user="M2", community="EC") == []

    ok = manual(w, "MR-12", MONTH, user="M1")
    assert ok.status_code == 201
    assert ok.json()["created_at"] == CREATED_AT
    assert without_id([ok.json()]) == [expected_payment(w, method="manual")]
